# tools/: published copies of the Literature Deep Dive scripts

These copies are sanitised: personal addresses and names are replaced with placeholders such as `<BOT_INBOX_ALIAS>`, `<READER_EMAIL>` and `<SUPERVISOR_1>`, and no outputs or secrets are included. The working copies live on the bot's box under `/workspace/amy-digest/`.

**Start here:** [`../docs/REBUILD.md`](../docs/REBUILD.md) is the full zero-context rebuild and port guide. [`../docs/PROCESS.md`](../docs/PROCESS.md) is the operating procedure.

| Path | What |
|---|---|
| `buildtools/` | issue build and site tools: `config.py`, `house_style.py`, `section_icons.py`, `render.py`, `check_issue.py`, `catchup_check.py`, `archive_items.py`, `build_archive_site.py`, `publish.sh`, `meta.py`. Since 6 Dec 2026 also `content_template.py` (a renderable template that writes only to `/tmp`), `build_records.py` (per-issue bookkeeping: archive rows, provenance, catch-up log, sent-log), `email_body.py` and `email_body_template.txt` (the plain-text email body). On the box this is `<ROOT>/buildtools/`. **Never** name it `build/`, because the box wipes folders with that name. |
| `pipeline/` | B-sweep discovery: `fetch_candidates.py`, `sources.py`, `common.py`, `chatter.py`, `queries.json` and `README.md`. Outputs go to `pipeline/runs/<date>/`. |
| `examples/content-005.py`, `examples/content-006.py` | complete real issue sources (Issues 005 and 006); start a new `issue-NNN/content.py` from the newest one or from `buildtools/content_template.py` |
| `check_issue.py`, `catchup_check.py` | legacy top-level copies, identical to the versions in `buildtools/` |

Fill in the placeholders listed in `docs/REBUILD.md` §3 before running anything.
