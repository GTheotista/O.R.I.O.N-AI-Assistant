#!/usr/bin/env python3
"""Extract project documents (PDF, DOCX, PPTX, Markdown, TXT) to normalized Markdown.

Each source document becomes one ``<slug>.md`` file plus one entry in ``manifest.json``
that records provenance (path, SHA-256, size, modification time), the extraction
backend that actually ran, the structure counts, and an explicit status:

    OK          extracted cleanly with a primary backend
    PARTIAL     extracted, but a section could not be read
    NEEDS_OCR   no usable text layer (scanned document) — content was NOT read
    UNSUPPORTED legacy binary format (.doc/.ppt/.xls) — no converter available
    FAILED      the file could not be read (password, corruption, permission)

This script never installs packages and never modifies a source document.
It probes what is available and falls back to the standard library when it can.

Usage:
    python extract_documents.py <path> [<path> ...] --outdir <dir> [--recursive] [--strict]
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as _StdElementTree

try:
    from defusedxml import ElementTree as SafeElementTree  # type: ignore[import-untyped]
    _HAVE_DEFUSEDXML = True
except ImportError:
    SafeElementTree = _StdElementTree
    _HAVE_DEFUSEDXML = False

MAX_ZIP_UNCOMPRESSED_BYTES = 100 * 1024 * 1024  # 100 MiB zip-bomb guard

# --------------------------------------------------------------------- config --

SUPPORTED = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".pptx": "pptx",
    ".md": "markdown",
    ".markdown": "markdown",
    ".txt": "text",
}
UNSUPPORTED_LEGACY = {".doc", ".ppt", ".xls", ".xlsx", ".rtf", ".odt", ".odp"}

W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

MAX_CELL_WIDTH = 160


def _have(module: str) -> bool:
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        return False


def probe_backends() -> dict[str, bool]:
    """Report which extraction backends are actually importable on this machine."""
    return {
        "pypdf": _have("pypdf"),
        "fitz": _have("pymupdf") or _have("fitz"),
        "docx": _have("docx"),
        "pptx": _have("pptx"),
    }


# ------------------------------------------------------------------- helpers --

def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def slug_for(path: Path) -> str:
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", path.stem).strip("-.") or "document"
    return f"{stem}-{hashlib.sha256(path.name.encode('utf-8')).hexdigest()[:8]}"


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def pipe_table(rows: list[list[str]]) -> str:
    """Render rows as a pipe table; degrade to plain lines when rows are ragged."""
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    normalized = [(r + [""] * (width - len(r)))[:width] for r in rows]
    lines = ["| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in normalized[0]) + " |"]
    lines.append("| " + " | ".join(["---"] * width) + " |")
    for row in normalized[1:]:
        lines.append("| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in row) + " |")
    return "\n".join(lines)


# ---------------------------------------------------------------------- PDF --

def extract_pdf(path: Path) -> tuple[str, dict, list[str]]:
    """Return (markdown, structure_counts, notes). Raises Exception on failure."""
    backends = probe_backends()
    notes: list[str] = []

    if backends["pypdf"]:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        parts: list[str] = [f"# {path.name}", ""]
        total_chars = 0
        failed_pages = 0
        for index, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text() or ""
            except Exception as exc:  # a single unreadable page must not lose the file
                failed_pages += 1
                notes.append(f"page {index} not extracted: {type(exc).__name__}")
                text = ""
            parts.append(f"## Page {index}")
            parts.append("")
            parts.append(text.strip())
            parts.append("")
            total_chars += len(text.strip())
        method = "pypdf"
        pages = len(reader.pages)
        if failed_pages:
            notes.append(f"{failed_pages} page(s) could not be read")
        body = "\n".join(parts)
        if pages and total_chars < max(50, pages * 20):
            return body, {"pages": pages, "chars": total_chars}, notes + ["no usable text layer"]
        status_note = notes
        return body, {"pages": pages, "chars": total_chars}, status_note

    if backends["fitz"]:
        try:
            import pymupdf as fitz
        except ImportError:
            import fitz

        document = fitz.open(str(path))
        parts = [f"# {path.name}", ""]
        total_chars = 0
        for index, page in enumerate(document, start=1):
            text = page.get_text("text") or ""
            parts.append(f"## Page {index}")
            parts.append("")
            parts.append(text.strip())
            parts.append("")
            total_chars += len(text.strip())
        pages = document.page_count
        document.close()
        notes.append("PyMuPDF fallback used")
        body = "\n".join(parts)
        if pages and total_chars < max(50, pages * 20):
            return body, {"pages": pages, "chars": total_chars}, notes + ["no usable text layer"]
        return body, {"pages": pages, "chars": total_chars}, notes

    raise RuntimeError("no PDF backend available (install pypdf or PyMuPDF)")


# --------------------------------------------------------------------- DOCX --

def _docx_python(path: Path) -> tuple[str, dict]:
    import docx
    from docx.document import Document as _Document
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    document = docx.Document(str(path))

    def blocks(parent):
        element = parent.element.body if isinstance(parent, _Document) else parent._tc
        for child in element.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)

    parts = [f"# {path.name}", ""]
    headings = paragraphs = tables = 0
    for block in blocks(document):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            style = (block.style.name or "") if block.style is not None else ""
            match = re.match(r"Heading (\d+)", style)
            if match:
                level = min(int(match.group(1)), 6)
                parts.append(f"{'#' * (level + 1)} {text}")
                parts.append("")
                headings += 1
            elif style == "Title":
                parts.append(f"# {text}")
                parts.append("")
                headings += 1
            elif text:
                parts.append(text)
                parts.append("")
                paragraphs += 1
        else:
            rows = []
            for row in block.rows:
                rows.append([cell.text.strip() for cell in row.cells])
            parts.append(pipe_table(rows))
            parts.append("")
            tables += 1
    body = "\n".join(parts)
    return body, {"paragraphs": paragraphs, "tables": tables, "headings": headings}


def _docx_stdlib(path: Path) -> tuple[str, dict]:
    with zipfile.ZipFile(path) as archive:
        total_uncompressed = sum(info.file_size for info in archive.infolist())
        if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise RuntimeError(f"docx uncompressed payload exceeds {MAX_ZIP_UNCOMPRESSED_BYTES} bytes safety cap")
        try:
            xml = archive.read("word/document.xml")
        except KeyError as exc:
            raise RuntimeError("word/document.xml missing") from exc
    root = SafeElementTree.fromstring(xml)
    body = root.find(f"{W_NS}body")
    if body is None:
        raise RuntimeError("document body not found")

    parts = [f"# {path.name}", ""]
    headings = paragraphs = tables = 0
    for child in body:
        if child.tag == f"{W_NS}p":
            text = "".join(node.text or "" for node in child.iter(f"{W_NS}t")).strip()
            if not text:
                continue
            style = child.find(f"{W_NS}pPr/{W_NS}pStyle")
            style_val = style.get(f"{W_NS}val") if style is not None else ""
            match = re.match(r"Heading(\d)", style_val or "", re.I)
            if match:
                level = min(int(match.group(1)), 6)
                parts.append(f"{'#' * (level + 1)} {text}")
                parts.append("")
                headings += 1
            else:
                parts.append(text)
                parts.append("")
                paragraphs += 1
        elif child.tag == f"{W_NS}tbl":
            rows = []
            for row in child.findall(f"{W_NS}tr"):
                cells = []
                for cell in row.findall(f"{W_NS}tc"):
                    cells.append(" ".join(
                        "".join(node.text or "" for node in p.iter(f"{W_NS}t")).strip()
                        for p in cell.findall(f"{W_NS}p")
                    ).strip())
                rows.append(cells)
            parts.append(pipe_table(rows))
            parts.append("")
            tables += 1
    return "\n".join(parts), {"paragraphs": paragraphs, "tables": tables, "headings": headings}


def extract_docx(path: Path) -> tuple[str, dict, list[str]]:
    notes: list[str] = []
    if _have("docx"):
        try:
            body, counts = _docx_python(path)
            return body, counts, notes
        except Exception as exc:
            notes.append(f"python-docx failed ({type(exc).__name__}), stdlib fallback used")
    else:
        notes.append("python-docx not installed, stdlib fallback used")
    body, counts = _docx_stdlib(path)
    return body, counts, notes


# --------------------------------------------------------------------- PPTX --

def _pptx_python(path: Path) -> tuple[str, dict]:
    from pptx import Presentation

    presentation = Presentation(str(path))
    parts = [f"# {path.name}", ""]
    slides = 0
    notes_count = 0
    for index, slide in enumerate(presentation.slides, start=1):
        parts.append(f"## Slide {index}")
        parts.append("")
        for shape in slide.shapes:
            if getattr(shape, "has_text_frame", False):
                for paragraph in shape.text_frame.paragraphs:
                    text = "".join(run.text for run in paragraph.runs).strip()
                    if text:
                        parts.append(text)
                        parts.append("")
            if getattr(shape, "has_table", False):
                rows = [[cell.text.strip() for cell in row.cells] for row in shape.table.rows]
                parts.append(pipe_table(rows))
                parts.append("")
        try:
            if slide.has_notes_slide:
                notes_text = slide.notes_slide.notes_text_frame.text.strip()
                if notes_text:
                    parts.append(f"> Speaker notes (slide {index}): {notes_text}")
                    parts.append("")
                    notes_count += 1
        except Exception:
            pass
        slides += 1
    return "\n".join(parts), {"slides": slides, "notes": notes_count}


def _pptx_stdlib(path: Path) -> tuple[str, dict]:
    with zipfile.ZipFile(path) as archive:
        total_uncompressed = sum(info.file_size for info in archive.infolist())
        if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise RuntimeError(f"pptx uncompressed payload exceeds {MAX_ZIP_UNCOMPRESSED_BYTES} bytes safety cap")
        names = archive.namelist()
        slide_names = [
            n for n in names
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
        ]
        if not slide_names:
            raise RuntimeError("no slides found in pptx package")
        slide_names.sort(key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)))
        parts = [f"# {path.name}", ""]
        slides = 0
        for name in slide_names:
            root = SafeElementTree.fromstring(archive.read(name))
            texts = [(node.text or "") for node in root.iter(f"{A_NS}t")]
            index = int(re.search(r"(\d+)\.xml$", name).group(1))
            parts.append(f"## Slide {index}")
            parts.append("")
            for text in texts:
                cleaned = text.strip()
                if cleaned:
                    parts.append(cleaned)
                    parts.append("")
            slides += 1
    return "\n".join(parts), {"slides": slides, "notes": 0}


def extract_pptx(path: Path) -> tuple[str, dict, list[str]]:
    notes: list[str] = []
    if _have("pptx"):
        try:
            body, counts = _pptx_python(path)
            return body, counts, notes
        except Exception as exc:
            notes.append(f"python-pptx failed ({type(exc).__name__}), stdlib fallback used")
    else:
        notes.append("python-pptx not installed, stdlib fallback used")
    body, counts = _pptx_stdlib(path)
    return body, counts, notes


# ------------------------------------------------------------ plain text/md --

def extract_plain(path: Path, fmt: str) -> tuple[str, dict, list[str]]:
    text = read_text_file(path)
    body = f"# {path.name}\n\n{text}"
    lines = len(text.splitlines())
    notes = []
    if fmt == "text":
        notes.append("plain text: anchors refer to line numbers in the source file")
    return body, {"lines": lines}, notes


# ------------------------------------------------------------------ pipeline --

def discover(paths: list[str], recursive: bool, missing: list[str] | None = None) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        path = Path(raw).expanduser()
        if path.is_dir():
            pattern = "**/*" if recursive else "*"
            for candidate in sorted(path.glob(pattern)):
                if candidate.is_file():
                    found.append(candidate)
        elif path.is_file():
            found.append(path)
        else:
            if missing is not None:
                missing.append(raw)
            print(f"[warn] path not found: {raw}", file=sys.stderr)
    seen: set[Path] = set()
    unique: list[Path] = []
    for candidate in found:
        resolved = candidate.resolve()
        if resolved not in seen:
            seen.add(resolved)
            unique.append(candidate)
    return unique


def process(path: Path, outdir: Path) -> dict:
    suffix = path.suffix.lower()
    record: dict = {
        "source": str(path.resolve()),
        "name": path.name,
        "sha256": None,
        "bytes": path.stat().st_size,
        "modified": datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).isoformat(),
        "format": SUPPORTED.get(suffix, suffix.lstrip(".")),
        "method": None,
        "status": "FAILED",
        "confidence": "low",
        "structure": {},
        "chars": 0,
        "extracted": None,
        "notes": [],
    }

    try:
        record["sha256"] = sha256_of(path)
    except OSError as exc:
        record["notes"].append(f"hash failed: {type(exc).__name__}")
        return record

    if suffix in UNSUPPORTED_LEGACY:
        record["status"] = "UNSUPPORTED"
        record["notes"].append("legacy binary format — export to PDF or DOCX/PPTX first")
        return record

    fmt = SUPPORTED.get(suffix)
    if fmt is None:
        record["status"] = "UNSUPPORTED"
        record["notes"].append(f"format .{suffix.lstrip('.')} is not handled by this extractor")
        return record

    try:
        if fmt == "pdf":
            body, counts, notes = extract_pdf(path)
            record["method"] = "pypdf" if _have("pypdf") else "fitz"
        elif fmt == "docx":
            body, counts, notes = extract_docx(path)
            record["method"] = "python-docx" if _have("docx") else "stdlib-zip-xml"
        elif fmt == "pptx":
            body, counts, notes = extract_pptx(path)
            record["method"] = "python-pptx" if _have("pptx") else "stdlib-zip-xml"
        else:
            body, counts, notes = extract_plain(path, fmt)
            record["method"] = "plain-read"
    except Exception as exc:
        record["status"] = "FAILED"
        record["notes"].append(f"{type(exc).__name__}: {exc}")
        return record

    record["structure"] = counts
    record["chars"] = counts.get("chars", len(body))
    record["notes"].extend(notes)

    lowered = " ".join(record["notes"]).lower()
    if "no usable text layer" in lowered:
        record["status"] = "NEEDS_OCR"
        record["confidence"] = "low"
        record["notes"].append("content not read — OCR required before this document can contribute")
    else:
        record["status"] = "PARTIAL" if record["notes"] else "OK"
        record["confidence"] = "medium" if "fallback" in lowered else "high"

    target = outdir / f"{slug_for(path)}.md"
    target.write_text(body, encoding="utf-8")
    record["extracted"] = str(target.resolve())
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract project documents to normalized Markdown.")
    parser.add_argument("paths", nargs="+", help="files or directories")
    parser.add_argument("--outdir", required=True, help="output directory for extracted Markdown and manifest.json")
    parser.add_argument("--recursive", action="store_true", help="recurse into sub-directories")
    parser.add_argument("--strict", action="store_true", help="exit 1 when any document is not OK")
    args = parser.parse_args(argv)

    outdir = Path(args.outdir).expanduser()
    outdir.mkdir(parents=True, exist_ok=True)

    missing_paths: list[str] = []
    candidates = discover(args.paths, args.recursive, missing=missing_paths)
    documents: list[dict] = []
    for candidate in candidates:
        documents.append(process(candidate, outdir))

    manifest = {
        "generated": datetime.now(tz=timezone.utc).isoformat(),
        "backends": probe_backends(),
        "missing_paths": missing_paths,
        "documents": documents,
    }
    manifest_path = outdir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    counts: dict[str, int] = {}
    for document in documents:
        counts[document["status"]] = counts.get(document["status"], 0) + 1

    print(f"processed {len(documents)} document(s) -> {outdir.resolve()}")
    if missing_paths:
        print(f"missing: {len(missing_paths)} ({', '.join(missing_paths)})")
    print("status: " + ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    print(f"manifest: {manifest_path.resolve()}")
    for document in documents:
        if document["status"] != "OK":
            print(f"  - {document['name']}: {document['status']} ({'; '.join(document['notes']) or 'no detail'})")

    if args.strict and (missing_paths or any(d["status"] != "OK" for d in documents)):
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    sys.exit(main())
