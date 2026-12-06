# Literature Deep Dive

A weekly, email-first research digest on ML and computer vision for species interactions, bioacoustics and coral reef ecology, written by an AI agent (Nudibranchi) and published on GitHub Pages with a searchable archive, graph view, literature search, shortlist and cross-device sync of reading marks.

- **Site:** https://aimee-duluart.github.io/literature-deep-dive/ (issues) · [archive](https://aimee-duluart.github.io/literature-deep-dive/archive/)
- **[docs/REBUILD.md](docs/REBUILD.md):** complete zero-context rebuild and porting guide (every step, command, path, schema, rule, routine prompt, failure mode and troubleshooting).
- **[docs/PROCESS.md](docs/PROCESS.md):** the weekly operating procedure.
- **[tools/](tools/):** sanitised copies of the code: `buildtools/` (render, checks, bookkeeping, email body, archive build, publish), `pipeline/` (database sweep and chatter), `examples/` (real issue sources).

Branches: `main` serves the site. `user-state` holds synced reading marks and is written only by the browser sync; automation never touches it.

No credentials are stored in this repo. Personal email addresses and names in the docs and tools are placeholders. Pages are `noindex` and `robots.txt` disallows crawling.
