<img src="https://raw.githubusercontent.com/correaschneider/trilha-code/main/assets/icon.png" alt="" width="96">

# trilha-code

**A CodeBase map for AI coding agents, built by a script instead of by tokens.**

AI agents waste most of their budget re-reading a project to understand it. trilha-code splits that work in two:

1. **`trilha-code extract` (deterministic, no LLM).** It parses the source with [tree-sitter](https://tree-sitter.github.io/) and writes a reviewable Markdown skeleton to `docs/codebase/` (modules, symbols and imports), plus a machine index at `.codebase/index.json`. It is incremental by file hash and runs in seconds. It costs zero tokens.
2. **The `codebase` skill for Claude Code.** The agent reads only the skeleton and the files that changed, then writes what needs understanding (architecture, conventions, decisions and gotchas) into `docs/codebase/architecture.md`. trilha-code never overwrites that file.

The result is a plain-text CodeBase you can review in a PR, diff, and keep in git.

> Status: early skeleton (v0.0.1). Framework extractors for routes and entities, the graph view and the Obsidian export are on the roadmap.

## Install

You only need [uv](https://docs.astral.sh/uv/). It downloads Python for you on Linux, macOS and Windows.

```bash
# run without installing
uvx --from git+https://github.com/correaschneider/trilha-code trilha-code extract
# or install the command
uv tool install git+https://github.com/correaschneider/trilha-code
```

> trilha-code is not on PyPI yet, so a bare `uvx trilha-code` does not work for now.

## Usage

```bash
trilha-code extract [ROOT] [--out docs/codebase]   # build index + skeleton
trilha-code diff    [ROOT]                         # files changed since last extract
trilha-code check   [ROOT]                         # CI gate
```

| Exit code | Meaning |
|---|---|
| 0 | ok / up to date |
| 1 | `diff`: changes found · `check`: skeleton out of date |
| 2 | usage, I/O or grammar download error |

Every command prints one JSON line on stdout, so scripts and skills can parse it.

## Output

```
docs/codebase/
├── modules.md        # generated: module → files, lines, languages
├── symbols.md        # generated: classes/functions per file, with line numbers
├── imports.md        # generated: imports per file
└── architecture.md   # human/agent-written, never overwritten
.codebase/index.json  # machine index (gitignore it or commit it, your call)
```

Excerpt of `symbols.md`:

```markdown
## `src/tray/app.py`

- `TrayApp` (class_definition, L24)
  - `refresh` (function_definition, L51)
```

## Using it with Claude Code

- **Plugin or skill:** copy `plugin/skills/codebase/` into `.claude/skills/`, then run `/codebase`.
- **CLAUDE.md:** add one line: *"Before exploring the source, read `docs/codebase/`. Run `uvx --from git+https://github.com/correaschneider/trilha-code trilha-code diff` to see what changed."*
- **CI:** run `uvx --from git+https://github.com/correaschneider/trilha-code trilha-code check` so a PR fails when the map is stale.

## Privacy

trilha-code sends no telemetry and never uploads your code. Its only network access is through tree-sitter-language-pack, which downloads each language's grammar from its GitHub releases on first use and caches it; after that, it works offline. It installs no global hooks and never edits your CLAUDE.md.

## Supported languages

Python, TypeScript/TSX, JavaScript, PHP, Go, Rust, Java and Ruby. Extensionless Python, Node, PHP and Ruby scripts are detected by their shebang.

Known gaps: JS/TS functions assigned to variables (`const f = () => {}`) and Ruby `require` calls are not extracted yet.

## License

MIT
