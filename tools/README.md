# tools/: published copies of the Literature Deep Dive scripts

These copies are sanitised: personal addresses and names are replaced with placeholders such as `<BOT_INBOX_ALIAS>`, `<READER_EMAIL>` and `<SUPERVISOR_1>`, and no outputs or secrets are included. The working copies live on the bot's box under `/workspace/amy-digest/`.

**Start here:** [`../docs/REBUILD.md`](../docs/REBUILD.md) is the full zero-context rebuild and port guide. [`../docs/PROCESS.md`](../docs/PROCESS.md) is the operating procedure.

| Path | What |
|---|---|
| `buildtools/` | issue build and site tools: `config.py`, `house_style.py`, `section_icons.py`, `render.py`, `check_issue.py`, `catchup_check.py`, `archive_items.py`, `build_archive_site.py`, `publish.sh`, `meta.py`. On the box this is `<ROOT>/buildtools/`. **Never** name it `build/`, because the box wipes folders with that name. |
| `pipeline/` | B-sweep discovery: `fetch_candidates.py`, `sources.py`, `common.py`, `chatter.py`, `queries.json` and `README.md`. Outputs go to `pipeline/runs/<date>/`. |
| `examples/content-005.py` | a complete real issue source (Issue 005), to use as the template for `issue-NNN/content.py` |
| `check_issue.py`, `catchup_check.py` | legacy top-level copies, identical to the versions in `buildtools/` |

Fill in the placeholders listed in `docs/REBUILD.md` §3 before running anything.
