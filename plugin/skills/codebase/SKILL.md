---
name: codebase
description: Refresh and enrich the project's CodeBase (docs/codebase/). Use before working in an unfamiliar repo or after big changes, instead of reading the whole source tree.
---

1. Run `uvx --from git+https://github.com/correaschneider/trilha-code trilha-code extract`. Exit 2 = report the error and stop.
2. Read the JSON it prints. Read only `docs/codebase/modules.md`, `symbols.md`, `imports.md`, and the source of the files listed in `added`/`changed` (all files on a first run is NOT needed: start from the skeleton).
3. Edit `docs/codebase/architecture.md` surgically: Overview, Conventions, Decisions, Gotchas. Mark unknowns `[?]`; never invent. Never edit the generated files.
4. Report what changed in architecture.md in one short list.
