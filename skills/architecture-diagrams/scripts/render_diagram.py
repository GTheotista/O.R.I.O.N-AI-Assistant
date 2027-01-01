#!/usr/bin/env python3
"""Deterministic typed JSON IR -> self-contained interactive HTML/SVG diagram compiler.

Pure Python stdlib (zero network, zero CDN, zero external dependencies).
Supports: architecture, c4_context, c4_container, c4_component, deployment, integration, data_flow, trust_boundary, etl_flow, rag_agent_flow, erd, sequence, state.
All user-supplied text is HTML-escaped to prevent injection/XSS.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ALLOWED_TYPES = (
    "architecture",
    "c4_context",
    "c4_container",
    "c4_component",
    "deployment",
    "integration",
    "data_flow",
    "trust_boundary",
    "etl_flow",
    "rag_agent_flow",
    "erd",
    "sequence",
    "state",
)
ALLOWED_KINDS = ("source", "store", "service", "model", "agent", "gate", "client", "external", "entity", "state")

KIND_COLORS = {
    "source": ("#0ea5e9", "#e0f2fe", "#0c4a6e"),
    "store": ("#6366f1", "#e0e7ff", "#312e81"),
    "service": ("#2563eb", "#dbeafe", "#1e3a8a"),
    "model": ("#9333ea", "#f3e8ff", "#581c87"),
    "agent": ("#059669", "#d1fae5", "#064e3b"),
    "gate": ("#d97706", "#fef3c7", "#78350f"),
    "client": ("#475569", "#f1f5f9", "#0f172a"),
    "external": ("#64748b", "#f8fafc", "#1e293b"),
    "entity": ("#0891b2", "#cffafe", "#164e63"),
    "state": ("#7c3aed", "#ede9fe", "#4c1d95"),
}


def validate_ir(ir: object) -> list[str]:
    """Validate typed diagram JSON IR and return a list of errors (empty = valid)."""
    errors: list[str] = []
    if not isinstance(ir, dict):
        return ["IR root must be a JSON object"]

    title = ir.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("missing or empty string field: 'title'")

    dtype = ir.get("diagram_type")
    if dtype not in ALLOWED_TYPES:
        errors.append(f"invalid 'diagram_type': {dtype!r} (allowed: {', '.join(ALLOWED_TYPES)})")

    nodes = ir.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        errors.append("'nodes' must be a non-empty array")
        return errors

    node_ids: set[str] = set()
    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            errors.append(f"nodes[{i}] must be an object")
            continue
        nid = node.get("id")
        label = node.get("label")
        if not isinstance(nid, str) or not nid.strip():
            errors.append(f"nodes[{i}].id must be a non-empty string")
            continue
        if nid in node_ids:
            errors.append(f"duplicate node id: {nid!r}")
        node_ids.add(nid)
        if not isinstance(label, str) or not label.strip():
            errors.append(f"nodes[{i}].label must be a non-empty string")
        kind = node.get("kind", "service")
        if kind not in ALLOWED_KINDS:
            errors.append(f"nodes[{i}].kind {kind!r} not in {', '.join(ALLOWED_KINDS)}")

    edges = ir.get("edges", [])
    if not isinstance(edges, list):
        errors.append("'edges' must be an array")
    else:
        for i, edge in enumerate(edges):
            if not isinstance(edge, dict):
                errors.append(f"edges[{i}] must be an object")
                continue
            src = edge.get("from")
            dst = edge.get("to")
            if src not in node_ids:
                errors.append(f"edges[{i}].from references unknown node id: {src!r}")
            if dst not in node_ids:
                errors.append(f"edges[{i}].to references unknown node id: {dst!r}")

    layers = ir.get("layers")
    if layers is not None and (not isinstance(layers, list) or not all(isinstance(x, str) for x in layers)):
        errors.append("'layers' must be an array of strings")

    return errors


def _layout_nodes(ir: dict) -> tuple[dict[str, tuple[float, float]], list[str], float, float]:
    """Compute deterministic swimlane coordinates grouped by layer."""
    nodes = ir["nodes"]
    declared = list(ir.get("layers") or [])
    seen_layers: list[str] = []
    for layer in declared:
        if layer not in seen_layers:
            seen_layers.append(layer)
    for node in nodes:
        layer = str(node.get("layer") or "Default")
        if layer not in seen_layers:
            seen_layers.append(layer)

    grouped: dict[str, list[dict]] = {layer: [] for layer in seen_layers}
    for node in nodes:
        grouped[str(node.get("layer") or "Default")].append(node)

    col_w = 240.0
    row_h = 112.0
    pad_x = 40.0
    pad_y = 74.0
    max_rows = max((len(v) for v in grouped.values()), default=1)
    width = pad_x * 2 + col_w * max(len(seen_layers), 1)
    height = pad_y + 44.0 + row_h * max_rows

    positions: dict[str, tuple[float, float]] = {}
    for ci, layer in enumerate(seen_layers):
        cx = pad_x + ci * col_w + col_w / 2.0
        for ri, node in enumerate(grouped[layer]):
            cy = pad_y + ri * row_h + 38.0
            positions[node["id"]] = (cx, cy)

    return positions, seen_layers, width, height


def render_html(ir: dict) -> str:
    """Compile validated IR into a self-contained interactive HTML/SVG document."""
    positions, layers, width, height = _layout_nodes(ir)
    title = html.escape(str(ir["title"]))
    dtype = html.escape(str(ir["diagram_type"]))
    node_w, node_h = 188.0, 62.0
    col_w = 240.0
    pad_x = 40.0

    # Swimlane headers
    lane_parts: list[str] = []
    for ci, layer in enumerate(layers):
        lx = pad_x + ci * col_w + 10.0
        lw = col_w - 20.0
        lane_parts.append(
            f'<rect class="lane" x="{lx:.1f}" y="18" width="{lw:.1f}" height="{height - 32:.1f}" rx="12" />'
            f'<text class="lane-label" x="{lx + lw / 2:.1f}" y="42" text-anchor="middle">{html.escape(layer)}</text>'
        )

    # Edges
    edge_parts: list[str] = []
    for edge in ir.get("edges", []):
        src, dst = edge["from"], edge["to"]
        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        if abs(x1 - x2) < 1.0:
            sx, sy, ex, ey = x1, y1 + node_h / 2.0, x2, y2 - node_h / 2.0
            cx1, cy1, cx2, cy2 = sx, sy + 28.0, ex, ey - 28.0
            if y1 > y2:
                sy, ey = y1 - node_h / 2.0, y2 + node_h / 2.0
                cy1, cy2 = sy - 28.0, ey + 28.0
        elif x2 > x1:
            sx, sy, ex, ey = x1 + node_w / 2.0, y1, x2 - node_w / 2.0, y2
            mid = (sx + ex) / 2.0
            cx1, cy1, cx2, cy2 = mid, sy, mid, ey
        else:
            sx, sy, ex, ey = x1 - node_w / 2.0, y1, x2 + node_w / 2.0, y2
            mid = (sx + ex) / 2.0
            cx1, cy1, cx2, cy2 = mid, sy, mid, ey

        lx = (sx + ex) / 2.0
        ly = (sy + ey) / 2.0 - 6.0
        elabel = html.escape(str(edge.get("label") or ""))
        d = f"M {sx:.1f} {sy:.1f} C {cx1:.1f} {cy1:.1f}, {cx2:.1f} {cy2:.1f}, {ex:.1f} {ey:.1f}"
        label_svg = f'<text class="edge-label" x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle">{elabel}</text>' if elabel else ""
        edge_parts.append(
            f'<g class="edge-group" data-from="{html.escape(src)}" data-to="{html.escape(dst)}">'
            f'<path class="edge" d="{d}" fill="none" marker-end="url(#arrow)" />{label_svg}</g>'
        )

    # Nodes
    node_parts: list[str] = []
    node_meta_map: dict[str, dict[str, str]] = {}
    for node in ir["nodes"]:
        nid = node["id"]
        label = html.escape(str(node["label"]))
        kind = str(node.get("kind") or "service")
        stroke, fill, text_c = KIND_COLORS.get(kind, KIND_COLORS["service"])
        meta = str(node.get("meta") or "")
        layer = str(node.get("layer") or "Default")
        node_meta_map[nid] = {
            "id": nid,
            "label": str(node["label"]),
            "kind": kind,
            "layer": layer,
            "meta": meta,
        }
        cx, cy = positions[nid]
        rx, ry = cx - node_w / 2.0, cy - node_h / 2.0
        sub = f'<text class="node-kind" x="{cx:.1f}" y="{cy + 16:.1f}" text-anchor="middle">{html.escape(kind.upper())}</text>'
        node_parts.append(
            f'<g class="node-group" data-id="{html.escape(nid)}" data-search="{html.escape((nid + " " + str(node["label"]) + " " + meta + " " + kind).lower())}" tabindex="0">'
            f'<rect class="node-box" x="{rx:.1f}" y="{ry:.1f}" width="{node_w:.1f}" height="{node_h:.1f}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2" />'
            f'<text class="node-label" x="{cx:.1f}" y="{cy - 2:.1f}" text-anchor="middle" fill="{text_c}">{label}</text>'
            f'{sub}</g>'
        )

    # Escape </script> inside embedded JSON safely.
    meta_json = json.dumps(node_meta_map, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")

    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title} — ORION Diagram</title>
<style>
  :root {{ --bg:#f8fafc; --fg:#0f172a; --card:#ffffff; --border:#cbd5e1; --lane:#f1f5f9; --muted:#475569; --edge:#64748b; --hi:#0ea5e9; }}
  [data-theme="dark"] {{ --bg:#0f172a; --fg:#f1f5f9; --card:#1e293b; --border:#334155; --lane:#1e293b; --muted:#94a3b8; --edge:#94a3b8; --hi:#38bdf8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--fg); }}
  header {{ display:flex; flex-wrap:wrap; align-items:center; gap:12px; padding:14px 20px; border-bottom:1px solid var(--border); background:var(--card); }}
  h1 {{ font-size:16px; margin:0; }}
  .badge {{ font-size:11px; padding:3px 8px; border-radius:999px; border:1px solid var(--border); color:var(--muted); }}
  .controls {{ margin-left:auto; display:flex; gap:8px; align-items:center; }}
  input, button {{ font:inherit; font-size:13px; padding:5px 10px; border-radius:6px; border:1px solid var(--border); background:var(--bg); color:var(--fg); }}
  button {{ cursor:pointer; }}
  main {{ padding:16px; overflow:auto; }}
  svg {{ display:block; max-width:100%; height:auto; background:var(--card); border:1px solid var(--border); border-radius:12px; }}
  .lane {{ fill:var(--lane); stroke:var(--border); stroke-dasharray:4 4; }}
  .lane-label {{ font-size:12px; font-weight:700; fill:var(--muted); letter-spacing:0.04em; text-transform:uppercase; }}
  .node-group {{ cursor:pointer; transition:opacity 0.15s; }}
  .node-label {{ font-size:13px; font-weight:600; }}
  .node-kind {{ font-size:10px; fill:#475569; letter-spacing:0.06em; }}
  .edge {{ stroke:var(--edge); stroke-width:1.6; }}
  .edge-label {{ font-size:11px; fill:var(--muted); }}
  .dim {{ opacity:0.2; }}
  .hi .edge {{ stroke:var(--hi); stroke-width:2.6; }}
  .hi .node-box {{ stroke-width:3.2; }}
  #panel {{ margin-top:12px; padding:10px 14px; border:1px solid var(--border); border-radius:8px; background:var(--card); font-size:13px; color:var(--muted); }}
</style>
</head>
<body>
<header>
  <h1>{title}</h1>
  <span class="badge">{dtype}</span>
  <div class="controls">
    <input id="search" type="search" placeholder="Search nodes..." aria-label="Search nodes" />
    <button id="reset" type="button">Reset</button>
    <button id="theme" type="button">Toggle Theme</button>
  </div>
</header>
<main>
  <svg viewBox="0 0 {width:.0f} {height:.0f}" role="img" aria-label="{title}">
    <defs>
      <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
        <path d="M 0 0 L 10 5 L 0 10 z" fill="var(--edge)" />
      </marker>
    </defs>
    {''.join(lane_parts)}
    {''.join(edge_parts)}
    {''.join(node_parts)}
  </svg>
  <div id="panel">Click any node to highlight connected upstream/downstream paths and inspect metadata.</div>
</main>
<script>
const META = {meta_json};
const nodes = Array.from(document.querySelectorAll('.node-group'));
const edges = Array.from(document.querySelectorAll('.edge-group'));
const panel = document.getElementById('panel');

function clearState() {{
  nodes.forEach(n => n.classList.remove('dim', 'hi'));
  edges.forEach(e => e.classList.remove('dim', 'hi'));
  panel.textContent = 'Click any node to highlight connected upstream/downstream paths and inspect metadata.';
}}

function selectNode(id) {{
  const connected = new Set([id]);
  edges.forEach(e => {{
    const f = e.dataset.from, t = e.dataset.to;
    if (f === id || t === id) {{ connected.add(f); connected.add(t); e.classList.add('hi'); e.classList.remove('dim'); }}
    else {{ e.classList.add('dim'); e.classList.remove('hi'); }}
  }});
  nodes.forEach(n => {{
    if (connected.has(n.dataset.id)) {{ n.classList.add('hi'); n.classList.remove('dim'); }}
    else {{ n.classList.add('dim'); n.classList.remove('hi'); }}
  }});
  const m = META[id];
  if (m) {{ panel.textContent = m.label + ' [' + m.kind + ' · ' + m.layer + ']' + (m.meta ? ' — ' + m.meta : ''); }}
}}

nodes.forEach(n => {{
  n.addEventListener('click', () => selectNode(n.dataset.id));
  n.addEventListener('keydown', e => {{ if (e.key === 'Enter' || e.key === ' ') selectNode(n.dataset.id); }});
}});
document.getElementById('search').addEventListener('input', e => {{
  const q = e.target.value.trim().toLowerCase();
  if (!q) return clearState();
  nodes.forEach(n => n.classList.toggle('dim', !n.dataset.search.includes(q)));
  edges.forEach(e => e.classList.add('dim'));
}});
document.getElementById('reset').addEventListener('click', () => {{ document.getElementById('search').value = ''; clearState(); }});
document.getElementById('theme').addEventListener('click', () => {{
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
}});
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate & compile typed JSON IR into interactive HTML/SVG.")
    parser.add_argument("input", type=Path, help="Path to typed JSON IR file")
    parser.add_argument("--out", type=Path, help="Output HTML file path")
    parser.add_argument("--validate-only", action="store_true", help="Validate schema/edges without writing HTML")
    args = parser.parse_args(argv)

    if not args.input.is_file():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 1
    try:
        ir = json.loads(args.input.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON ({exc})", file=sys.stderr)
        return 1

    errors = validate_ir(ir)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.validate_only:
        print(f"VALID: {args.input} ({len(ir['nodes'])} nodes, {len(ir.get('edges', []))} edges)")
        return 0

    if not args.out:
        print("ERROR: --out is required unless --validate-only is specified", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render_html(ir), encoding="utf-8")
    print(f"RENDERED: {args.out} ({len(ir['nodes'])} nodes, {len(ir.get('edges', []))} edges)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
