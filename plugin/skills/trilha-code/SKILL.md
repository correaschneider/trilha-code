---
name: trilha-code
description: Refresh and enrich the project's CodeBase (docs/codebase/). Use before working in an unfamiliar repo or after big changes, instead of reading the whole source tree.
---

1. Run `uvx trilha-code extract`. Exit 2 = report the error and stop.
2. Read the JSON it prints. If `added`, `changed` and `removed` are all empty and `docs/codebase/architecture.md` has no `[?]`, say it is up to date and stop.
3. Read `docs/codebase/modules.md`, `symbols.md` and `imports.md`, then the project's `CLAUDE.md`/`AGENTS.md` and `README.md` if they exist.
4. Read source:
   - First run (`architecture.md` still has only `[?]`): entry points and the files most imported by others. Not every file in `added`.
   - Later runs: only the files in `added`/`changed`.
5. Edit `docs/codebase/architecture.md` surgically: Overview, Conventions, Decisions, Gotchas.
   - Write only what the skeleton does not show, such as data flow, states, reasons and traps. Name the function or file that proves each point.
   - Do not repeat what `CLAUDE.md` or `README.md` already says: link to it.
   - Take decisions from comments, docs or `git log`. If the reason is not written anywhere, mark it `[?]`; never invent.
   - On later runs, fix or remove statements the changes made false.
   - Never edit the generated files.
6. Report what changed in `architecture.md` in one short list.
