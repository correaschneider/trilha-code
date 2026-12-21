"""trilha-code CLI.

Exit codes: 0 ok · 1 docs out of date (check) / changes found (diff) · 2 usage, I/O or grammar download error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from tree_sitter_language_pack import Error as GrammarError

from . import __version__
from .extract import build_index, diff_index
from .render import render, write

INDEX = Path(".codebase/index.json")


def _load(root: Path) -> dict:
    p = root / INDEX
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"files": []}


def _save(root: Path, index: dict) -> None:
    p = root / INDEX
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding="utf-8")


def cmd_extract(a) -> int:
    root = Path(a.root).resolve()
    old = _load(root)
    new = build_index(root, old)
    _save(root, new)
    changed = write(root / a.out, render(new))
    d = diff_index(old, new)
    print(json.dumps({"files": len(new["files"]), "docs_written": changed, **d}))
    return 0


def cmd_diff(a) -> int:
    root = Path(a.root).resolve()
    old = _load(root)
    d = diff_index(old, build_index(root, old))
    print(json.dumps(d))
    return 1 if any(d.values()) else 0


def cmd_check(a) -> int:
    root = Path(a.root).resolve()
    out = root / a.out
    docs = render(build_index(root, _load(root)))
    stale = [n for n, c in docs.items()
             if not (out / n).exists() or (out / n).read_text(encoding="utf-8") != c]
    print(json.dumps({"stale": stale}))
    return 1 if stale else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="trilha-code")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, hlp in [
        ("extract", cmd_extract, "build .codebase/index.json and the Markdown skeleton"),
        ("diff", cmd_diff, "list files changed since the last extract (exit 1 if any)"),
        ("check", cmd_check, "CI gate: exit 1 if the skeleton is out of date"),
    ]:
        p = sub.add_parser(name, help=hlp)
        p.add_argument("root", nargs="?", default=".")
        p.add_argument("--out", default="docs/codebase")
        p.set_defaults(fn=fn)
    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except (OSError, GrammarError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
