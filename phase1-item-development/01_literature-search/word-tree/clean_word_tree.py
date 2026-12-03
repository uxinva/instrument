"""Clean the recorded word tree of "experience" and draw it again (Figure of the search string).

The tree was built in May 2024 from the raw GROBID XML of the IEEE VIS 2021 papers (word_tree.py), so its
Graphviz source (experience.gv) contains residues of the XML, which are not words of the papers:
  - a branch "experience <ref type="bibr"": the citation marker that follows "experience" in the text;
  - the prefix of a heading tag glued to a word ('type="main">displayed');
  - an XML entity ("users&apos;").
It also has node names with a colon ("behavior:"), which Graphviz reads as a port: the branch
"and behavior: the case" was drawn as three loose words on the left and two labels made of node names
("the-fwd-and-behavior", "case-fwd-and-behavior").

This script reads experience.gv, without re-running the search (the corpus and the package versions of 2024
are not available), and:
  1. removes the citation-marker branch (nodes whose word starts with "<" or is a tag attribute);
  2. removes the tag prefixes and decodes the XML entities in the words;
  3. gives every node a safe name, so that every branch is drawn where it belongs.
The words, their font sizes (frequencies) and the branches are otherwise those of 2024.

Outputs, next to this script:
    experience-clean.gv              the cleaned Graphviz source
    word-tree-experience-clean.pdf   the figure (vector, for the paper)
    word-tree-experience-clean.png   the figure (raster)

Needs Graphviz (the "dot" program). Run from the repository root:
    python phase1-item-development/01_literature-search/word-tree/clean_word_tree.py
"""

from __future__ import annotations

import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "experience.gv"

NODE = re.compile(r'^\s*(".*?(?<!\\)"|[^\s"\[]+)\s*\[label=(".*?(?<!\\)"|[^\s\]]+)\s+fontsize=(\d+)\]\s*$')
EDGE = re.compile(r'^\s*(.+?)\s*->\s*(.+?)\s*$')
TAG_PREFIX = re.compile(r'^(?:[\w:-]+="[^"]*"\s*)*[\w:-]*="[^"]*">')  # 'type="main">' before a word


def norm_id(token: str) -> str:
    """Node name as written in a node or edge line (repairs the names split at a colon)."""
    t = token.strip().replace('":"', ":").replace(':"', ":")
    if t.startswith('"'):
        t = t[1:]
    if t.endswith('"') and not t.endswith('\\"'):
        t = t[:-1]
    return t.replace('\\"', '"')


def clean_word(label: str) -> str | None:
    """Word of a node without XML residues; None if the node is XML markup only."""
    w = html.unescape(norm_id(label))
    if w.startswith("<") or re.fullmatch(r'[\w:-]+="[^"]*"/?>?', w):
        return None
    w = TAG_PREFIX.sub("", w)
    return w or None


def main() -> None:
    nodes: dict[str, tuple[str | None, str]] = {}
    edges: list[tuple[str, str]] = []
    header: list[str] = []
    for line in SRC.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s == "}" or s.startswith("digraph"):
            continue
        if s.startswith(("graph ", "node ")):
            header.append(s)
            continue
        m = NODE.match(line)
        if m:
            nodes[norm_id(m.group(1))] = (clean_word(m.group(2)), m.group(3))
            continue
        m = EDGE.match(line)
        if m:
            edges.append((norm_id(m.group(1)), norm_id(m.group(2))))
            continue
        sys.exit(f"Unrecognised line in {SRC.name}: {line}")

    # the 2024 writer dropped the final colon of "behavior:" in the edge lines
    edges = [tuple(x if x in nodes or x + ":" not in nodes else x + ":" for x in e) for e in edges]
    root = "experience"
    removed = {n for n, (w, _) in nodes.items() if w is None}
    # a node is kept only if its path to the root has no removed node
    parent = {}
    for a, b in edges:
        child, par = (a, b) if b == root or "-bwd-" in a else (b, a)
        parent[child] = par

    def kept(n: str) -> bool:
        seen = set()
        while n != root and n not in seen:
            if n in removed or n not in nodes:
                return False
            seen.add(n)
            n = parent.get(n, root)
        return True

    keep = [n for n in nodes if kept(n)]
    ids = {n: f"n{i}" for i, n in enumerate(keep)}
    lines = ["digraph experience {"] + [f"\t{h}" for h in header]
    for n in keep:
        word, size = nodes[n]
        lines.append(f'\t{ids[n]} [label="{word.replace(chr(34), chr(92) + chr(34))}" fontsize={size}]')
    for a, b in edges:
        if a in ids and b in ids:
            lines.append(f"\t{ids[a]} -> {ids[b]}")
    lines.append("}")
    out = HERE / "experience-clean.gv"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")

    dropped = sorted(n for n in nodes if n not in ids)
    changed = sorted((nodes[n][0], n) for n in keep if nodes[n][0] != html.unescape(n.split("-bwd-")[0].split("-fwd-")[0]))
    print(f"{len(nodes)} nodes in {SRC.name}; {len(keep)} kept; removed: {', '.join(dropped) or 'none'}")
    for word, n in changed:
        if n != root:
            print(f"  word cleaned: {n.split('-bwd-')[0].split('-fwd-')[0]!r} -> {word!r}")

    dot = shutil.which("dot")
    if not dot:
        sys.exit("Graphviz 'dot' not found: install Graphviz and add it to the PATH to draw the figure.")
    for fmt in ("pdf", "png"):
        subprocess.run([dot, f"-T{fmt}", str(out), "-o", str(HERE / f"word-tree-experience-clean.{fmt}")]
                       + (["-Gdpi=150"] if fmt == "png" else []), check=True)
    print("Written experience-clean.gv, word-tree-experience-clean.pdf and .png")


if __name__ == "__main__":
    main()
