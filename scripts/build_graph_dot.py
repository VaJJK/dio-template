#!/usr/bin/env python3
"""Renders the vault's note-link graph as an actual Graphviz image
(_GRAPH.dot / _GRAPH.svg), complementary to _GRAPH.md's compact table.

Where _GRAPH.md is for a session to read (text, fast, always current via the
PostToolUse hook), this is for a human to look at (visual layout of which
notes cluster together). Deliberately NOT wired into the PostToolUse hook,
rendering a full-vault SVG on every single note edit is wasted work for
something nobody's looking at mid-edit. Run by hand when the shape of the
graph itself is what you want to see, see docs/adr/0005-generated-graph.md.

Reuses build_graph.py's frontmatter/link parsing rather than duplicating it.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_graph import ROOT, SKIP_DIRS, should_skip, parse_frontmatter, extract_links  # noqa: E402

OUT_DOT = ROOT / "_GRAPH.dot"
OUT_SVG = ROOT / "_GRAPH.svg"

# One fill color per frontmatter `type`, keep in sync with CLAUDE.md's list.
TYPE_COLORS = {
    "project": "#a8d5ba",
    "area": "#a8c8e8",
    "resource": "#e8dba8",
    "person": "#e8b8d8",
    "literature": "#c8b8e8",
    "concept": "#f0c8a0",
    "fleeting": "#d8d8d8",
    "goal": "#f0a8a8",
    "daily": "#e0e0e0",
    "moc": "#b8e0d8",
}
DEFAULT_COLOR = "#ffffff"


def dot_id(path: str) -> str:
    """A safe Graphviz node id, the human label is set separately."""
    return '"' + path.replace('"', r"\"") + '"'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--all", action="store_true",
        help="Include notes with zero links in either direction. Default skips "
             "them, mostly unprocessed 0-Inbox fleeting notes, a graph's value is "
             "in the connections, isolated dots just add clutter.",
    )
    args = ap.parse_args()

    entries = {}
    for path in sorted(ROOT.rglob("*.md")):
        if should_skip(path) or path.name == "_GRAPH.md":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)
        rel = path.relative_to(ROOT).with_suffix("").as_posix()
        entries[rel] = {
            "type": fm.get("type", "?"),
            "status": fm.get("status", ""),
            "links": extract_links(text),
        }

    # Resolve wikilink targets to actual notes the way Obsidian does for
    # short-form links: match on basename when the exact path doesn't hit.
    by_basename = {}
    for rel in entries:
        by_basename.setdefault(Path(rel).name.lower(), []).append(rel)

    def resolve(target: str):
        if target in entries:
            return target
        candidates = by_basename.get(Path(target).name.lower())
        if candidates and len(candidates) == 1:
            return candidates[0]
        return None  # ambiguous or dangling, skip rather than guess wrong

    edges = []
    seen_edges = set()
    degree = {rel: 0 for rel in entries}
    for rel, e in entries.items():
        for target in e["links"]:
            resolved = resolve(target)
            if resolved is None or resolved == rel:
                continue
            edge = (rel, resolved)
            if edge in seen_edges:
                continue
            seen_edges.add(edge)
            edges.append(edge)
            degree[rel] += 1
            degree[resolved] += 1

    kept = {rel for rel in entries if args.all or degree[rel] > 0}
    skipped = len(entries) - len(kept)

    lines = ["digraph vault {", '  rankdir="LR";', "  node [style=filled, fontname=\"sans-serif\", fontsize=10];"]
    for rel in kept:
        e = entries[rel]
        color = TYPE_COLORS.get(e["type"], DEFAULT_COLOR)
        label = Path(rel).name.replace('"', r"\"")
        lines.append(f'  {dot_id(rel)} [label="{label}", fillcolor="{color}"];')

    kept_edges = [(a, b) for a, b in edges if a in kept and b in kept]
    for a, b in kept_edges:
        lines.append(f"  {dot_id(a)} -> {dot_id(b)};")

    lines.append("}")
    OUT_DOT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    skip_note = f", {skipped} isolated note(s) skipped (--all to include)" if skipped and not args.all else ""
    print(f"Wrote {OUT_DOT} ({len(kept)} nodes, {len(kept_edges)} edges{skip_note})")

    try:
        subprocess.run(
            ["dot", "-Tsvg", str(OUT_DOT), "-o", str(OUT_SVG)],
            check=True, capture_output=True, text=True,
        )
        print(f"Wrote {OUT_SVG}")
    except FileNotFoundError:
        sys.exit(
            "`dot` not found. Install Graphviz first: sudo apt-get install -y graphviz "
            "(run this yourself, needs a password prompt this session can't answer), "
            f"then rerun this script. {OUT_DOT} was written and is ready to render."
        )
    except subprocess.CalledProcessError as e:
        sys.exit(f"dot failed: {e.stderr}")


if __name__ == "__main__":
    main()
