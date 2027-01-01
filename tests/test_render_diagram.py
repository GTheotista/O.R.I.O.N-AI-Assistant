#!/usr/bin/env python3
"""Unit tests for skills/architecture-diagrams/scripts/render_diagram.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import conftest_paths

SCRIPT = conftest_paths.REPO_ROOT / "skills" / "architecture-diagrams" / "scripts" / "render_diagram.py"


class TestRenderDiagram(unittest.TestCase):
    def _run(self, ir: object, extra: list[str] | None = None) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "diagram.json"
            inp.write_text(json.dumps(ir), encoding="utf-8")
            cmd = [sys.executable, "-B", str(SCRIPT), str(inp)] + (extra or [])
            return subprocess.run(cmd, capture_output=True, text=True)

    def test_valid_rag_diagram_renders_offline_html(self) -> None:
        ir = {
            "title": "RAG Pipeline",
            "diagram_type": "rag_agent_flow",
            "layers": ["Ingestion", "Storage", "Inference"],
            "nodes": [
                {"id": "src", "label": "GCS Bucket", "layer": "Ingestion", "kind": "source", "meta": "PDF/MD"},
                {"id": "idx", "label": "Vector DB", "layer": "Storage", "kind": "store", "meta": "pgvector"},
                {"id": "api", "label": "RAG API", "layer": "Inference", "kind": "service", "meta": "Cloud Run"},
            ],
            "edges": [
                {"from": "src", "to": "idx", "label": "embed"},
                {"from": "api", "to": "idx", "label": "retrieve"},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "rag.json"
            out = Path(tmp) / "rag.html"
            inp.write_text(json.dumps(ir), encoding="utf-8")
            proc = subprocess.run([sys.executable, "-B", str(SCRIPT), str(inp), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            body = out.read_text(encoding="utf-8")
            self.assertIn("<svg", body)
            self.assertIn("GCS Bucket", body)
            self.assertNotIn("http://", body)
            self.assertNotIn("https://", body)

    def test_rejects_dangling_edge_and_duplicate_id(self) -> None:
        ir = {
            "title": "Broken",
            "diagram_type": "etl_flow",
            "nodes": [
                {"id": "a", "label": "A"},
                {"id": "a", "label": "A dup"},
            ],
            "edges": [{"from": "a", "to": "missing"}],
        }
        proc = self._run(ir, ["--validate-only"])
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("duplicate node id", proc.stderr)
        self.assertIn("unknown node id", proc.stderr)

    def test_escapes_html_and_script_injection(self) -> None:
        ir = {
            "title": "<script>alert(1)</script>",
            "diagram_type": "architecture",
            "nodes": [{"id": "n1", "label": "<b>Svc</b>", "meta": "</script><img src=x onerror=alert(1)>"}],
            "edges": [],
        }
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "xss.json"
            out = Path(tmp) / "xss.html"
            inp.write_text(json.dumps(ir), encoding="utf-8")
            proc = subprocess.run([sys.executable, "-B", str(SCRIPT), str(inp), "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            body = out.read_text(encoding="utf-8")
            self.assertNotIn("<script>alert(1)</script>", body)
            self.assertNotIn("<img src=x", body)
            self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", body)
            self.assertIn("\\u003c/script\\u003e", body)

    def test_supports_c4_and_architecture_boundary_diagram_types(self) -> None:
        new_types = (
            "c4_context",
            "c4_container",
            "c4_component",
            "deployment",
            "integration",
            "data_flow",
            "trust_boundary",
        )
        for dtype in new_types:
            ir = {
                "title": f"Test {dtype}",
                "diagram_type": dtype,
                "layers": ["Boundary", "System"],
                "nodes": [
                    {"id": "ext", "label": "User", "layer": "Boundary", "kind": "client"},
                    {"id": "sys", "label": "Core API", "layer": "System", "kind": "service", "meta": "NOT PROVISIONED"},
                ],
                "edges": [{"from": "ext", "to": "sys", "label": "HTTPS"}],
            }
            proc = self._run(ir, ["--validate-only"])
            self.assertEqual(proc.returncode, 0, f"{dtype} failed validation: {proc.stderr}")


if __name__ == "__main__":
    unittest.main()
