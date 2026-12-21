"""Deterministic extraction: files, symbols and imports via tree-sitter. No LLM.

Network: tree-sitter-language-pack downloads each grammar once, on first use, then reads its cache.
"""
from __future__ import annotations

import hashlib
import os
import re
from functools import lru_cache
from pathlib import Path

from tree_sitter import Parser
from tree_sitter_language_pack import get_language

LANGS = {
    ".py": "python", ".ts": "typescript", ".tsx": "tsx", ".js": "javascript",
    ".jsx": "javascript", ".mjs": "javascript", ".php": "php", ".go": "go",
    ".rs": "rust", ".java": "java", ".rb": "ruby",
}
# Extensionless scripts are recognised by their shebang.
SHEBANG = re.compile(rb"^#!.*[/ ](python|node|php|ruby)[\d.]*(\s|$)")
SHEBANG_LANGS = {b"python": "python", b"node": "javascript", b"php": "php", b"ruby": "ruby"}
SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".venv", "__pycache__",
             ".next", ".codebase", "coverage", "target"}

SYMBOL_NODES = {
    "function_definition", "class_definition",                      # python
    "function_declaration", "class_declaration", "method_definition",
    "interface_declaration", "type_alias_declaration", "enum_declaration",  # js/ts
    "method_declaration", "trait_declaration",                       # php/java
    "function_item", "struct_item", "enum_item", "trait_item",       # rust
    "type_spec",                                                    # go
    "constructor_declaration", "record_declaration",                # java
    "class", "module", "method", "singleton_method",                # ruby
}
IMPORT_NODES = {"import_statement", "import_from_statement", "import_declaration",
                "namespace_use_declaration", "use_declaration"}


@lru_cache(maxsize=None)
def _parser(lang: str) -> Parser:
    return Parser(get_language(lang))


def detect_lang(path: Path) -> str | None:
    if path.suffix:
        return LANGS.get(path.suffix)
    if path.name.startswith(".") or not path.is_file():
        return None
    with path.open("rb") as fh:
        m = SHEBANG.match(fh.readline(200))
    return SHEBANG_LANGS[m.group(1)] if m else None


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if detect_lang(p):
                yield p


def _name(node) -> str | None:
    n = node.child_by_field_name("name")
    return n.text.decode(errors="replace") if n is not None else None


def _walk(node, out_symbols, out_imports, depth=0):
    if node.type in SYMBOL_NODES:
        name = _name(node)
        if name:
            out_symbols.append({"kind": node.type, "name": name,
                                "line": node.start_point[0] + 1, "depth": depth})
            depth += 1
    elif node.type in IMPORT_NODES:
        out_imports.append(" ".join(node.text.decode(errors="replace").split())[:200])
        return
    for child in node.children:
        _walk(child, out_symbols, out_imports, depth)


def extract_file(path: Path, root: Path) -> dict:
    data = path.read_bytes()
    lang = detect_lang(path)
    symbols: list[dict] = []
    imports: list[str] = []
    tree = _parser(lang).parse(data)
    _walk(tree.root_node, symbols, imports)
    return {
        "path": path.relative_to(root).as_posix(),
        "lang": lang,
        "sha1": hashlib.sha1(data).hexdigest(),
        "lines": data.count(b"\n") + 1,
        "symbols": symbols,
        "imports": imports,
    }


def build_index(root: Path, previous: dict | None = None) -> dict:
    """Incremental: reuse entries whose sha1 did not change."""
    prev = {f["path"]: f for f in (previous or {}).get("files", [])}
    files = []
    for p in iter_files(root):
        rel = p.relative_to(root).as_posix()
        sha = hashlib.sha1(p.read_bytes()).hexdigest()
        files.append(prev[rel] if rel in prev and prev[rel]["sha1"] == sha else extract_file(p, root))
    return {"version": 1, "files": files}


def diff_index(old: dict, new: dict) -> dict:
    o = {f["path"]: f["sha1"] for f in old.get("files", [])}
    n = {f["path"]: f["sha1"] for f in new.get("files", [])}
    return {
        "added": sorted(set(n) - set(o)),
        "removed": sorted(set(o) - set(n)),
        "changed": sorted(p for p in set(o) & set(n) if o[p] != n[p]),
    }
