# Literature Deep Dive: zero-context rebuild and port guide

**What this is.** This guide rebuilds, end to end, the weekly *Literature Deep Dive* newsletter and its searchable archive site. The newsletter is a light, ocean-themed science digest on ML/computer vision for species interactions, bioacoustics and coral reefs, written by a persona called **Nudibranchi** for a PhD reader addressed as **"Mermaid Queen"**. An agent or person with no prior context, on any platform, should be able to rebuild the pipeline from this file plus the scripts in [`tools/`](../tools/).

- **Written:** 29 Nov 2026, from the live files on the Grok Bot box (`/workspace/amy-digest`), after Issue 005 (23 Nov 2026). **Updated 6 Dec 2026** (after Issue 006, process sync to upstream `fbc7b7c`): Datasets, tools and code always included; `content_template.py` (writes to `/tmp`) and a render overwrite guard; `build_records.py` (one idempotent bookkeeping run); `email_body.py` + `email_body_template.txt`; a section-name drift check; new failure modes; proposed routine prompt edits (Appendix A.5).
- **Live site:** https://aimee-duluart.github.io/literature-deep-dive/ (repo `aimee-duluart/literature-deep-dive`, branch `main`).
- **Companion docs:** [`docs/PROCESS.md`](PROCESS.md) is the operating procedure. The private `brief.md` on the box is the editorial authority; this guide quotes every rule from it that matters.
- **Privacy:** the repo is public, so personal email addresses, supervisor names and box-specific ids are replaced with placeholders throughout this file and the published script copies, including inside the verbatim routine prompts. The placeholders are `<READER_EMAIL>`, `<BOT_INBOX_ALIAS>`, `<OTHER_DIGEST_INBOX>`, `<SUPERVISOR_1>`, `<SUPERVISOR_2>`, `<BOT_ATTACHMENTS_DIR>` and `<GITHUB_TOKEN>`. No tokens or secrets appear anywhere in the repo.

---

## Contents
1. Quick-start checklist
2. Architecture overview
3. Configuration points (fill these in)
4. Files and paths (and the path rule)
5. The weekly run, step by step, with exact commands
6. Script reference
7. Data schemas with real example records
8. Editorial rules: sections, order, tone, style, Catch-up
9. Discovery: B sweep, chatter, A web pass
10. Merge, dedupe and ranking (as the code implements it)
11. Verification rules and automated checks
12. Email delivery and the sent-log
13. Send-retry fallback (and why it exists)
14. Email-request handling (reader feedback loop)
15. Upstream process sync
16. Archive site: build, hosting, cross-device sync
17. Known failure modes
18. Mapping Grok Bot features to generic equivalents
19. Troubleshooting
20. Compatibility note: `build/` became `buildtools/`
- Appendix A: the four routine prompts, verbatim (placeholders substituted), plus A.5: pending prompt edits from the 6 Dec 2026 sync
- Appendix B: minimal generic scheduler and mailer sketch

---

## 1. Quick-start checklist

Use this to stand the system up from scratch on a new machine or platform.

- [ ] **Python 3.10+** with `requests` (`pip install requests`), plus `git`, `bash` and `curl`. Nothing else is needed: the pipeline uses only free, keyless scholarly APIs.
- [ ] **Working folder:** create a root such as `/workspace/amy-digest` (the scripts hard-code `ROOT = "/workspace/amy-digest"`; see §3 to change it). **Never** put anything you need to keep under a folder named `build/`, `out/`, `dist/`, `target/`, `coverage/` or a dot-cache (§4).
- [ ] **Copy the scripts** from this repo: `tools/buildtools/*` → `<ROOT>/buildtools/` and `tools/pipeline/*` → `<ROOT>/pipeline/`.
- [ ] **Fill in the configuration points** in §3: reader address, sender alias, site URL, root path and the lab-corner names in `queries.json`.
- [ ] **Create the data files:** empty `archive/items.jsonl` and `archive/shortlist.jsonl`, plus `catchup-log.jsonl`, `sent-log.md` (header in §7.6), `preferences.md` (template in §7.8) and `upstream-sync.json` (§7.9). To keep the existing history, rebuild `archive/items.jsonl` from the published `archive/items.json` (§19).
- [ ] **Clone the site repo** into `<ROOT>/site` (`git clone https://github.com/aimee-duluart/literature-deep-dive site`). The archive builder edits it in place, and `publish.sh` pushes `main`.
- [ ] **Publishing credential:** a fine-grained GitHub PAT that can write Contents on this one repo only, held in the environment as `AMY_GITHUB_TOKEN`. It is never printed, echoed or written to disk. Never use some other account's ambient `gh` login.
- [ ] **Mail:** a sending mailbox (`<BOT_INBOX_ALIAS>`) that can send HTML attachments to `<READER_EMAIL>`, and an inbound trigger on replies from `<READER_EMAIL>` (§12, §14, §18).
- [ ] **Scheduler:** weekly issue on Mondays at 07:00 Europe/London, send retries hourly 08:00–12:00 on Mondays, process sync on Sundays at 18:00, plus the email-triggered request handler (§13–§15, Appendix A).
- [ ] **Dry run:** re-render Issue 005 and confirm it is byte-identical to the published `issues/005.html` (§19, "Prove the toolchain"). Then run `check_issue.py` on it (it must print OK) and `build_archive_site.py` (it must report `0 new`). Also render the template, which writes only to `/tmp`: `python3 buildtools/render.py buildtools/content_template.py && python3 buildtools/check_issue.py /tmp/ldd-template-test/*` (all OK), and `python3 buildtools/build_records.py issue-006 2026-11-30 --note x` (a dry run that must report `0 new` everywhere).
- [ ] **Test-send** one email and ask the reader to check their junk folder, because institutional Outlook (QMUL) has junked bot mail before.

---

## 2. Architecture overview

```
              Monday 07:00 Europe/London (weekly routine)
                              │
   ┌──────────────────────────┼──────────────────────────────────────────┐
   │ B sweep (scripted, no LLM)│ A web pass (agent browsing)               │
   │ pipeline/fetch_candidates │ slow-indexing journals, CV workshops,     │
   │  PubMed, Europe PMC,      │ named researchers / lab, policy & ocean,  │
   │  OpenAlex, bioRxiv, arXiv,│ events, funding, ICYMI                    │
   │  EcoEvoRxiv, Crossref     │                                           │
   │  journals, Zenodo         │                                           │
   │ pipeline/chatter (Bluesky,│                                           │
   │  Hacker News buzz)        │                                           │
   └─────────────┬─────────────┴──────────────┬───────────────────────────┘
                 ▼                            ▼
        merge + dedupe (DOI, else normalised title) → verify every item at its source
                 │                     + 5 Catch-up picks (10-year look-back; catchup_check.py)
                 ▼
   issue-<nnn>/content.py ──render.py──► issue-<nnn>.html (full web) / -compact.html (email ≤80 KB) / .txt
                 │                                   │
                 │ check_issue.py (gate)
                 ▼
   build_records.py --write ──► archive/items.jsonl (deduped) + ab/<Sunday>/provenance.json
                 │                + catchup-log.jsonl + sent-log.md block ("email NOT yet sent")
                 │  email_body.py ──► issue-<nnn>/email-body.txt (subject + plain-text body, every week)
                 ▼
   site/issues/<nnn>.html + site/index.html line ──build_archive_site.py──► site/archive/items.json + item pages
                 ▼
   publish.sh (main only, token from env) ──► GitHub Pages (public, noindex)
                 ▼
   email: <BOT_INBOX_ALIAS> → <READER_EMAIL>, email-body.txt + full HTML attached ──► build_records.py --set-status (SENT)
                 │  (if no send tool: email-body.txt + hourly retries 08–12, then a human-approved draft)
                 ▼
   reader replies / archive mailto buttons ──email routine──► shortlist / archive / preferences / brief
   Sunday 18:00: process-sync routine diffs the upstream repo (Patrick's Neurodynamics Digest) and ports process changes
```

**Moving parts:**
- The **agent** does the judgement work: reading, choosing, writing, verifying.
- **Scripts** do discovery, rendering, checks, archive building and publishing.
- **Four scheduled or triggered jobs:** weekly issue, send retry, email requests and process sync.
- **One public static site** on GitHub Pages.
- **One mailbox alias.**

**State that must persist:** `brief.md`, `preferences.md`, `archive/*.jsonl`, `catchup-log.jsonl`, `sent-log.md`, `upstream-sync.json`, `ab/`, `issue-*/` and `site/` (a git clone, so the remote is the backup).

---

## 3. Configuration points (fill these in)

| What | Where | Live value on the box / placeholder here |
|---|---|---|
| Root folder | `buildtools/config.py` `ROOT`; `buildtools/catchup_check.py` `ROOT`; `buildtools/archive_items.py` `ROOT`; `buildtools/build_archive_site.py` `ROOT`; `buildtools/email_body.py` `ATTACH_DIR`; `buildtools/content_template.py` (`sys.path` line); `buildtools/publish.sh` (`cd <ROOT>/site`); the `sys.path.insert` line and `D = ...` in each `issue-<nnn>/content.py` | `/workspace/amy-digest` |
| Site URL | `buildtools/config.py` `SITE` | `https://aimee-duluart.github.io/literature-deep-dive` |
| Sender alias | `buildtools/config.py` `MAIL`; `buildtools/check_issue.py` `MAIL`; `buildtools/publish.sh` commit e-mail; `pipeline/common.py` `MAILTO` (or env `LDD_MAILTO`); `site/archive/index.html`, `search.html`, `shortlist.html` `const MAIL=` | `<BOT_INBOX_ALIAS>` (a `+deepdive` sub-address of the bot's single inbox) |
| Reader address | `buildtools/config.py` `RECIPIENT` (used in the sign-off "Replies from …"); `buildtools/check_issue.py` `OK_TEXT` | `<READER_EMAIL>` |
| Address that must never appear | `buildtools/check_issue.py` (unsuffixed-address check) | `<OTHER_DIGEST_INBOX>` (the operator's other digest inbox) |
| Lab-corner researchers | `pipeline/queries.json` → `named_researchers.people`, `lab_corner_names`, `own_lab` group | `<SUPERVISOR_1>`, `<SUPERVISOR_2>`, plus the reader's own name |
| Sync repo | `site/archive/sync.js` `REPO` | `aimee-duluart/literature-deep-dive` |
| Publishing token | environment only: `AMY_GITHUB_TOKEN` | `<GITHUB_TOKEN>` (never in files) |
| Optional API keys | env `NCBI_API_KEY`, `OPENALEX_API_KEY` | not set; the free tiers are enough |

On the box, the real values live in `buildtools/config.py`, `brief.md` and the routine prompts. The copies published under `tools/` carry the placeholders.

---

## 4. Files and paths

### 4.1 The path rule (read this first)
**A Grok Bot box refresh wipes any folder named `build/`, `dist/`, `out/`, `target/`, `coverage/` or a dot-cache (`.cache`, `.next`, …).** This happened twice: `build/` vanished before the 16 Nov run, and `build/` and `pipeline/out/` vanished again before the 23 Nov run. So:
- Scripts live in **`buildtools/`** (canonical). Older notes and routine text that say `build/…` mean `buildtools/…`.
- Pipeline outputs go to **`pipeline/runs/<Sunday>/`**. They are scratch, and the important facts are copied into `ab/<Sunday>/provenance.json`.
- A temporary compat copy `build/` = `buildtools/` was made on 29 Nov 2026 so that routine prompts still saying `build/` keep working until they are edited. Don't edit it: it disappears at the next refresh.
- On another platform, the same advice applies to any ephemeral directory: keep state in git or in named folders that get backed up.

### 4.2 Layout (box root `/workspace/amy-digest`)
```
brief.md                 editorial authority (interests, sections, tone, style, delivery, change log)   [private]
preferences.md           reader like/dislike signals + derived rules                                    [private]
sent-log.md              one block per edition, one line per item (dedupe source)                        [private]
catchup-log.jsonl        never-repeat log for Catch-up picks                                             [private]
upstream-sync.json       last upstream (Patrick's repo) commit reviewed/ported                            [private]
HANDOVER.md              history of the setup and of rebuilds                                            [private]
docs/PROCESS.md          operating procedure (published copy: site/docs/PROCESS.md)
docs/REBUILD.md          this guide (published copy: site/docs/REBUILD.md)
docs-src/routines-verbatim.md   the 4 routine prompts exactly as scheduled (real addresses)           [private]
docs-src/routines-proposed-2026-12-06.md   pending prompt edits from the 6 Dec sync (Appendix A.5)  [private]
pipeline/                common.py sources.py queries.json fetch_candidates.py chatter.py README.md
pipeline/runs/<Sunday>/  candidates.json|md reviews.json pool.jsonl dropped.tsv stats.json chatter.json|md  (scratch)
buildtools/              config.py house_style.py section_icons.py render.py check_issue.py catchup_check.py
                         archive_items.py build_archive_site.py publish.sh meta.py
                         content_template.py build_records.py email_body.py email_body_template.txt   (added 6 Dec 2026)
archive/items.jsonl      every published item (source of truth for the archive)
archive/shortlist.jsonl  reader's shortlist (verified, not yet in an issue)
ab/<Sunday>/provenance.json     A/B/AB provenance for that week's issue
issue-<nnn>/             content.py, research/{meta.py,meta.json,meta.out}, issue-<nnn>.html,
                         issue-<nnn>-compact.html, issue-<nnn>.txt, email-body.txt (every week since Issue 007; before that only when a send failed)
site/                    git clone of aimee-duluart/literature-deep-dive (GitHub Pages, main)
  index.html             landing page; issue list below <!-- ISSUES (newest first) -->
  issues/<nnn>.html      full web copy of each issue (= issue-<nnn>/issue-<nnn>.html)
  archive/index.html     archive UI     archive/graph.html  graph view    archive/search.html  literature search
  archive/shortlist.html shortlist UI   archive/sync.js     cross-device sync    archive/vendor/  d3 (ISC)
  archive/items.json     derived archive data   archive/shortlist.json   archive/item/<id>.html  item pages
  docs/ tools/           published docs and sanitised script copies (no outputs, no secrets)
  robots.txt (Disallow: /)  .nojekyll  favicon.svg favicon-16/32.png apple-touch-icon.png
<BOT_ATTACHMENTS_DIR>/literature-deep-dive-<nnn>.html   full issue HTML for the email attachment
                         (Grok Bot: /home/box/agent-data/agents/<bot-id>/attachments/; a mirror sits in /workspace/attachments/)
```

---

## 5. The weekly run, step by step

The weekly routine fires on **Monday at about 07:00 Europe/London** and covers the **previous Monday–Sunday**. In the commands below, `MON`/`SUN` are that window, `NNN` is the zero-padded issue number and `n` is the unpadded one. All commands run from `<ROOT>` unless a `cd` says otherwise.

**Step 0. Read the state.** Read `brief.md` (authority), `docs/PROCESS.md`, `preferences.md`, `sent-log.md` and `catchup-log.jsonl`, and skim `archive/items.jsonl`, so nothing already featured is repeated.

**Step 1. B sweep (about 1 min, plus 2–5 min for chatter).**
```bash
python3 pipeline/fetch_candidates.py --start MON --end SUN          # → pipeline/runs/SUN/
python3 pipeline/chatter.py --date SUN --top 10 --discover          # → pipeline/runs/SUN/chatter.json|md
```
Check `pipeline/runs/SUN/stats.json` → `failures` (it should be `{}`). Read `candidates.md` and `chatter.md`. The candidates are a lead list, not truth.

**Step 2. A web pass.** Search the same window by browsing for whatever B misses, in the brief's priority order (§8.2):
- slow-indexing big journals (Nature, Science, Nat Ecol Evol, Curr Biol, PNAS, MEE)
- CV4Animals-type workshop papers (CVPR/ICCV/ECCV/NeurIPS)
- the named lab and researchers
- policy and ocean news (IPBES, UN Ocean, ISA deep-sea mining, 30x30, UK marine policy)
- conferences and training
- funding calls
- notable slightly older **ICYMI** papers

**Step 3. Merge, dedupe and verify.** Take the union of A and B and dedupe by DOI, else by title. Open every item at its real source (DOI page, Crossref, publisher, preprint server, organiser page). **Never invent papers, authors, numbers, deadlines or links**, and say when only the abstract could be read. To collect metadata for the items you keep:
```bash
mkdir -p issue-NNN/research && cp buildtools/meta.py issue-NNN/research/ && cd issue-NNN/research
python3 meta.py 10.1111/1365-2656.70405 arXiv:2611.11644 ... > meta.out   # merges into meta.json (Crossref / arXiv)
cd ../..
```
Record `found_by` (`A`, `B` or `AB`) in every weekly item's `arch` dict in `content.py`; `build_records.py` (step 6) turns these into `ab/SUN/provenance.json` (schema §7.4) and the archive rows, so provenance is never hand-written any more.

**Step 3b. Catch-up picks.** Choose exactly 5 must-read papers from roughly the last 10 years (rules in §8.5). Check every candidate:
```bash
python3 buildtools/catchup_check.py 10.1038/nature21707 "Some paper title"     # every pick must print "ok"
```
Verify each pick, then write SINCE THEN / READING LEVEL / CODE/DATA for it. Catch-up picks are **not** counted in A/B/AB.

**Step 4. Write and render the issue.**
```bash
mkdir -p issue-NNN && cp issue-006/content.py issue-NNN/content.py      # newest issue; or buildtools/content_template.py
# edit FIRST: NUM, D = "<ROOT>/issue-NNN/", OUT_* names; then SUBJECT, KICKER, TOPRIGHT, PREHEADER, INTRO, SECTIONS,
#             EMAIL_HIGHLIGHTS (one paragraph for the email), DISCLAIMER date, IMPRINT
python3 buildtools/render.py issue-NNN/content.py
# → issue-NNN/issue-NNN.html (full web), issue-NNN-compact.html (email), issue-NNN.txt (plain text)
```
Fix `D`/`OUT_*` **before** rendering. Since 6 Dec 2026 `render.py` refuses to write into an `issue-XXX/` folder whose number differs from `NUM`, and `content_template.py` writes only to `/tmp/ldd-template-test/`, so a test can't overwrite a real issue. **Datasets, tools and code is always included** (from Issue 007; `check_issue.py` enforces it): on a quiet week give it one `short` item `Quiet week.` / `Nothing new verified this week.`, because a section with no items is not a section at all. Keep the weekly part lean so the compact copy stays under 80 KB (a ~20-minute read).

**Step 5. Gate.**
```bash
python3 buildtools/check_issue.py issue-NNN/issue-NNN-compact.html issue-NNN/issue-NNN.html issue-NNN/issue-NNN.txt
```
Every line must end in `OK` (exit code 0). Fix and re-render until it does.

**Step 6. Bookkeeping (archive rows, provenance, Catch-up log, sent-log) and the email body.**
```bash
python3 buildtools/build_records.py issue-NNN YYYY-MM-DD --note "B supplied …; A added …; excluded …; chatter …"           # dry run
python3 buildtools/build_records.py issue-NNN YYYY-MM-DD --note-file ab/SUN/note.txt --write                              # writes
python3 buildtools/email_body.py issue-NNN                                       # → issue-NNN/email-body.txt (exit 1 if EMAIL_HIGHLIGHTS missing)
```
`YYYY-MM-DD` is the issue date (the Monday). One `--write` run appends the archive rows (deduped by DOI, else title), writes `ab/SUN/provenance.json` in the canonical shape, appends the 5 Catch-up lines to `catchup-log.jsonl` and appends the sent-log block with STATUS `…; email NOT yet sent`. Every step skips what is already there, so a second run adds nothing. It refuses to write while there are warnings (weekly rows without `found_by`, not exactly 5 Catch-up rows, no note) unless you pass `--allow-warnings`. Don't also run `archive_items.py --write` or add catch-up lines by hand. (Before 6 Dec 2026 this step was `archive_items.py --write` plus a hand-written provenance and sent-log block; `archive_items.py --write` still works and now dedupes too.)

**Step 7. Publish.**
```bash
cp issue-NNN/issue-NNN.html site/issues/NNN.html
# site/index.html: insert ONE line directly below <!-- ISSUES (newest first) -->, e.g.
# <li><a href="issues/NNN.html">Issue NNN · 30 Nov 2026</a> · hook · <i>🐢 Catch-up: theme</i></li>
python3 buildtools/build_archive_site.py                             # "items.json: K kept + M new = ..."
buildtools/publish.sh "Issue NNN"                                    # needs AMY_GITHUB_TOKEN already in the environment
curl -s -o /dev/null -w '%{http_code}\n' https://aimee-duluart.github.io/literature-deep-dive/issues/NNN.html   # wait for 200
curl -s -o /dev/null -w '%{http_code}\n' https://aimee-duluart.github.io/literature-deep-dive/archive/
```
Pages usually rebuilds within 1–2 minutes. Don't email until both URLs return 200.

**Step 8. Email.**
- Copy the full HTML to the attachments folder: `cp issue-NNN/issue-NNN.html <BOT_ATTACHMENTS_DIR>/literature-deep-dive-NNN.html`.
- Check the sent mail and `sent-log.md` first, so the same issue never goes out twice.
- Send **exactly one** email from `<BOT_INBOX_ALIAS>` to `<READER_EMAIL>` only, with the subject and plain-text body exactly as in `issue-NNN/email-body.txt` (§12.2) and the HTML attached.
- Mark it sent: `python3 buildtools/build_records.py --set-status NNN "published to the web/archive <D Mon YYYY ~HH:MM> GMT, commit <hash> (live 200 verified); email SENT <D Mon YYYY ~HH:MM> GMT from <BOT_INBOX_ALIAS> to <READER_EMAIL>"`.
- If sending is impossible, follow §13: `email-body.txt` already exists, so set the STATUS to `published …; email NOT yet sent (<reason>; subject and body in issue-NNN/email-body.txt)` with `--set-status`, and let the retry routine take over. Never raise a draft card from the weekly run.

**Step 9. Brief change log.** Add a dated line only if the brief itself changed.

**Step 10. Chat note to the reader.** Include:
- the issue number and live link
- a one-line summary of the highlights
- the item count and the A-only / B-only / both counts
- sections left out this week and why (e.g. "no Lab corner: nothing new from the lab"), and any earlier issue still marked NOT yet sent
- whether the email went out (if not: "will retry hourly until noon") and a reminder to check junk

Mention usage only if the run used about twice the baseline or more. In the **first issue of each month**, ask for 2–3 essential papers for Catch-up and log them in `catchup-log.jsonl` with `"known": true`. If the build, check or publish fails, report what failed and send nothing partial.

---

## 6. Script reference

All scripts are Python 3 standard library except `pipeline/common.py`, which needs `requests`. Published copies are in [`tools/buildtools/`](../tools/buildtools/) and [`tools/pipeline/`](../tools/pipeline/).

### 6.1 `pipeline/fetch_candidates.py` (B sweep)
- **Purpose:** an LLM-free sweep of free scholarly APIs for the window, with cheap scoring and a ranked candidate list.
- **Flags:**
  - `--start YYYY-MM-DD --end YYYY-MM-DD` (required)
  - `--sources pubmed,europepmc,openalex,biorxiv,arxiv,ecoevorxiv,crossref_journals,zenodo` (default: all)
  - `--top N` (default `scoring.top_n` = 60)
  - `--out DIR` (default `pipeline/runs/<end>/`)
  - `--queries FILE` (default `pipeline/queries.json`)
- **Reads:** `queries.json`, `../archive/items.jsonl`, `../archive/shortlist.jsonl`, `../sent-log.md` (DOIs to exclude), `../preferences.md` (liked/disliked).
- **Writes:**
  - `candidates.json` (`window`, `generated`, `candidates`, `reviews`, `datasets`)
  - `candidates.md` (human-readable)
  - `reviews.json`
  - `pool.jsonl` (every scored record with `score_parts`)
  - `dropped.tsv` (reason, DOI, title)
  - `stats.json` (per-source hits and seconds, `failures`, `raw_hits_total`, `after_merge_dedupe`, `dropped`, pool sizes, runtime)
- **Behaviour:** sources run in parallel (8 threads), each wrapped in try/except. A failed source is logged in `stats.failures` and doesn't stop the run.
- **Env:** `LDD_MAILTO` (polite-pool contact; defaults to `<BOT_INBOX_ALIAS>`), optional `NCBI_API_KEY` and `OPENALEX_API_KEY`.
- **Typical run:** 3173 raw → 2780 merged → 2161 scored → 60 candidates + 15 reviews + 7 datasets in 48 s (window 26 Oct–1 Nov 2026).

### 6.2 `pipeline/sources.py`
One function per source, each returning `(records, info)`. Record keys: `title`, `abstract`, `authors`, `venue`, `date`, `doi`, `url`, `source`, `groups` (query groups that returned it), `pubtypes`, `affiliations`.

| Source | Endpoint |
|---|---|
| PubMed | `eutils.ncbi.nlm.nih.gov/entrez/eutils/` (esearch + efetch per query group) |
| Europe PMC | `www.ebi.ac.uk/europepmc/webservices/rest/search` |
| OpenAlex | `api.openalex.org/works` (groups with `openalex: true`) |
| bioRxiv | `api.biorxiv.org/details/biorxiv/<start>/<end>/<cursor>` (categories in `bulk_sources.biorxiv_categories`) |
| arXiv | `export.arxiv.org/api/query` (category strings in `bulk_sources.arxiv_categories`; `cat|abs:…` pre-filters) |
| Crossref journals | `api.crossref.org` (new DOIs in the window for ~40 ISSNs in `bulk_sources.crossref_journals`) |
| EcoEvoRxiv | via Crossref |
| Zenodo | `zenodo.org/api/records` (datasets/software; `zenodo_queries`) |

### 6.3 `pipeline/common.py`
HTTP with retries: exponential backoff on timeouts, 429 and 5xx; honours `Retry-After`; 4 retries. Also holds the User-Agent with `mailto:`, `norm_doi`, `norm_title`, `strip_accents`, `load_jsonl` and `daterange_ok`.

### 6.4 `pipeline/queries.json`
All tunables: query groups (name, weight, PubMed/EPMC/OpenAlex query strings, keyword regexes, `also_requires_re`, `all_of`, `reviews_only`), `ml_terms`/`eco_terms`/`interaction_terms`/`acoustic_terms`/`reef_terms`, `named_researchers`, `data_modality_bonus`, `venues` (tier1/tier2 lists and bonuses), `bulk_sources`, `zenodo_queries`, `scoring`, `special_res` (e.g. `@eco`), `keyword_negations` and `core_priorities`. See §10.

### 6.5 `pipeline/chatter.py`
- **Purpose:** "buzz this week" for the top candidates, plus discovery of talked-about papers.
- **Flags:**
  - `--date SUN` (the `runs/<date>/` folder)
  - `--top N` (default 40; top N primary plus all reviews)
  - `--start` (discover window start; default date−6)
  - `--discover`
- **Sources:**
  - Bluesky public AppView `api.bsky.app/xrpc/app.bsky.feed.searchPosts` (no auth): DOI and publisher-URL variants plus quoted titles, with bot accounts excluded
  - Hacker News Algolia `hn.algolia.com/api/v1/search`
- **Score:** `buzz = 3 × distinct human posters + 2 × √(likes + 2·reposts + 2·quotes + replies) + Σ_HN(√points + √comments)`. `buzz_in_window` counts only posts since the window start.
- **`--discover`:** searches Bluesky posts that link to biorxiv, ecoevorxiv, arxiv, nature, science, cell, pnas, Wiley, the Royal Society or ScienceDirect, matching `ecology`, `coral reef`, `bioacoustics`, `camera trap`, `biodiversity` and `species interactions`. Results are aggregated by link and filtered by an ecology regex and a no-neuro/clinical regex.
- **Writes:** `chatter.json` and `chatter.md`. If only a legacy `out/<date>/` exists, it reads that instead.

### 6.6 `buildtools/config.py`
`ROOT`, `SITE`, `MAIL`, `RECIPIENT`, and `view_url(num)` → `<SITE>/issues/<num>.html`.

### 6.7 `buildtools/house_style.py`
- **Palette:** ink `#15314a`, muted `#4f6676`, link `#0b6e7f`, page `#e3f4f6`, card border `#cfe8ec`, shell `#f4fbfb`, brand pink `#c43a67`.
- **Font:** Helvetica/Arial.
- **Emoji ribbon:** `🌊 🐠 🪸 🐚 🐢 🐙 🦀 🐬 🌸 🌊`.
- **Status pills:** PREPRINT, PEER REVIEWED, ICYMI.
- **`signoff_lines()`:** "Thanks for diving in … Replies from <READER_EMAIL>, and Grok Bot chat messages, update your brief." / "The next issue surfaces on Monday morning (UK time)." / "— Nudibranchi".

### 6.8 `buildtools/section_icons.py`
`SECTIONS` maps each **exact section title** to `(emoji, accent, tint)`, and `icon(title)` looks it up. **A section title that isn't in this dict raises KeyError when rendering.** Current keys:
- The headline act
- Behaviour classification
- Multimodal AI and interaction networks
- Bioacoustics and PAM
- Coral reef ecology and conservation
- Transferable CV/ML advances
- Emerging ecology and conservation tools
- Climate, human impacts and ecosystem services
- Restoration and nature-based solutions
- Wider field: big papers
- Weekly ML/CV explainer
- Datasets, tools and code
- Critiques and nulls
- Policy and ocean news
- Conferences, workshops, events and training
- Funding radar
- Lab corner
- Catch-up

### 6.9 `buildtools/render.py`
- **Usage:** `python3 buildtools/render.py issue-NNN/content.py`. There are no flags; one run writes all three outputs to `OUT_FULL`, `OUT_COMPACT` and `OUT_TXT` and prints their sizes.
- **Full web copy:**
  - masthead with gradient and solid fallback `#0d7383`
  - greeting card, status-pill key and "In this issue" table of contents with emoji links
  - sections with tinted rounded header bars (`id="sNN" data-section="<title>"`); the Catch-up section also gets the anchor `#catchup`
  - `main` items as white cards: pills, h3, byline, body, "🧂 Caveats:", a lilac "✨ Why it matters for you:" box, `extra` rows, "📎" refs
  - consecutive `short` items grouped into one bullet card; `explainer` on a sandy card
  - "↑ back to contents" after each section, then a blush sign-off, emoji ribbon, disclaimer and imprint
- **Compact email copy:** identical, except the explainer becomes a two-sentence teaser plus a link to `#sNN` in the web issue, and Catch-up becomes one linked line per paper (title, byline, reading level) plus a pointer to `#catchup`. This keeps it under 80 KB.
- **Plain text:** wrapped at 78 columns. Section headings are upper-case and numbered, the Catch-up heading reads `CATCH-UP`, `extra` rows render as `Label: text`, and links appear as `Links: text <url>`.
- **Markup in content strings:** `[[text|url]]` becomes a link. Strings go into the HTML raw, so write a literal `&` as `&amp;` (except in `TAGLINE`, `PREHEADER` and `DISCLAIMER`, which `render.py` escapes itself).
- **Verified:** it reproduces Issue 004 and Issue 005 byte for byte from their `content.py` (re-checked 29 Nov 2026 for 005, and 6 Dec 2026 for 006 after the guard was added).
- **Overwrite guard (6 Dec 2026):** before writing, it refuses (exit 1) if any `OUT_*` path contains `/issue-XXX/` with `XXX` ≠ `NUM`, and it creates missing output folders (so `/tmp/ldd-template-test/` just works).

### 6.10 `buildtools/check_issue.py`
The pre-send gate; full rules in §11.
- **Usage:** `python3 buildtools/check_issue.py <compact.html> [<full.html> <.txt>]`.
- **Output:** one line per file, `path: N KB OK` or the list of problems.
- **Exit code:** 1 if anything failed.

### 6.11 `buildtools/catchup_check.py`
- **Usage:** `python3 buildtools/catchup_check.py <doi-or-title> ...`. It prints `ok  <q>` or `USED in <source>  <q>`, and exits 1 if any candidate is used.
- **What it checks:** DOIs (exact, lower-cased) and titles (alphanumerics only, first 80 characters; prefix match for long queries). The sources are `catchup-log.jsonl` (including `known` rows), `archive/items.jsonl` and `archive/shortlist.jsonl`, plus a raw DOI substring search of `sent-log.md`.

### 6.12 `buildtools/meta.py` (per-issue research helper)
- **Usage:** copy it into `issue-NNN/research/` and run it from there: `python3 meta.py <doi> arXiv:<id> ...`.
- **What it does:** fetches Crossref (title, authors, venue, `online`/`print`/`posted`/`created` dates, type, abstract) or arXiv (title, authors, published, updated, abstract) in parallel. It prints JSON per id and merges the results into `meta.json` in the current folder.
- **Errors:** they are recorded per id (e.g. `HTTP Error 429`); re-run later for those ids.
- **Who reads `meta.json`:** `archive_items.py`, for dates, authors and venue.

### 6.13 `buildtools/archive_items.py`
- **Usage:** `python3 buildtools/archive_items.py issue-NNN YYYY-MM-DD [--write]` (the date is the issue date). Without `--write` it is a dry run that prints a table.
- **Inputs:** `issue-NNN/content.py` and `issue-NNN/research/meta.json` (optional).
- **Per item (explainers are skipped):**
  - `url` is the first `ref` URL, else the first `[[…|url]]` in `text`
  - `doi` is parsed from a doi.org URL
  - `item_type` comes from `arch.item_type`, else `preprint` if a PREPRINT tag is present, else `paper`
  - `pub_date` comes from `arch.pub_date`, else meta `online` > `posted` > `created` > `print`
  - `title` comes from `arch.title`, else the meta title, else the stripped head/label
  - `summary` is the first 2 sentences of `body[0]` or `text` (Catch-up keeps the whole of `body[0]`)
  - every remaining `arch` key is merged into the row (`realms`, `modalities`, `tasks`, `study_type`, `taxa`, `found_by`, `relevance`, …)
- **Catch-up rows** also get `catchup: true`, `since_then`, `reading_level`, `code_data` (only if present) and `interest_area`, plus a log line built from the 4-digit year tag.
- **`--write`:** appends to `archive/items.jsonl` **and** `catchup-log.jsonl`, skipping rows already present by DOI, else normalised title (since 6 Dec 2026). The weekly run uses `build_records.py` instead, which calls `main()` here with `write=False`.

### 6.14 `buildtools/build_archive_site.py`
- **Usage:** `python3 buildtools/build_archive_site.py`. It takes no flags and is incremental.
- **Loads:** `site/archive/items.json` and `archive/items.jsonl`.
- **Selects:** rows whose `(issue, title)` isn't already in items.json.
- **For each new row it adds:**
  - `issue_url` (`../issues/NNN.html#sNN`, looked up by section in the published issue HTML; falls back to `#contents`)
  - `relevance` (3 for core sections, 2 for mid, 1 otherwise, and 1 for news/event/funding; a 1–3 value already in the row wins)
  - `id` = `NNN-<running index:04d>`
  - `modality_groups`
  - `method_groups` (regex buckets over methods and topics)
  - `pub_status` ("Peer reviewed" / "Preprint" / "")
  - `zotero` (true for paper, preprint, tool, and datasets with a DOI)
  - `venue_clean` and `detail_url`
  - `similar`/`similar_w`: the top 6 by TF-IDF cosine over title, summary and tags (tags count double), computed against the whole archive
- **Writes:** `archive/item/<id>.html`, using `archive/item/004-0135.html` as the head and style template (Zotero `citation_*` meta, tags, summary, caveats, Catch-up notes, links). Existing entries and pages are never touched.
- **Prints:** `items.json: K kept + M new = T; item pages written: M`.
- **Doesn't do:** regenerate `archive/shortlist.json` (see §17).
- **Verified 29 Nov 2026:** deleting the last 24 entries and their pages from a scratch copy and rebuilding reproduced them byte for byte, and a no-op run reports `0 new`.

### 6.15 `buildtools/publish.sh`
- **Usage:** `buildtools/publish.sh "Issue NNN"`, with `AMY_GITHUB_TOKEN` already exported in the environment.
- **Steps:**
  - `cd <ROOT>/site` and require branch `main`
  - authenticate with an `http.extraheader` built from the token in memory; the token is never printed or stored in git config
  - `git fetch origin main`, and **stop if `origin/main` has commits that aren't local**
  - `git add -A`, then commit as `Literature Deep Dive <<BOT_INBOX_ALIAS>>`
  - `git push origin main:main`
  - print the new commit
- **Never** force-pushes and never touches any other branch (especially `user-state`).
- **Fails (set -e)** when there is nothing to commit.

### 6.16 `buildtools/build_records.py` (added 6 Dec 2026)
Ported from upstream's `build_records_template.py` (upstream fills in rows by hand; here they come from `content.py` via `archive_items.py`, and every step is idempotent).
- **Usage:** `python3 buildtools/build_records.py issue-NNN YYYY-MM-DD (--note "…" | --note-file f) [--write] [--force-provenance] [--allow-warnings]`, and `python3 buildtools/build_records.py --set-status NNN "<status text>"`.
- **Dates:** `YYYY-MM-DD` is the issue date (Monday); coverage = the Monday–Sunday before it; provenance goes to `ab/<that Sunday>/`.
- **Steps:** (1) archive rows appended to `archive/items.jsonl`, deduped by DOI, else normalised title; (2) `ab/<Sunday>/provenance.json` in the canonical shape (§7.4) from each weekly row's `found_by`, Catch-up counted only in `counts.catchup`; an existing file is kept unless `--force-provenance`; (3) Catch-up lines appended to `catchup-log.jsonl` (skips logged DOIs/titles); (4) a sent-log block `## Issue NNN · D Mon YYYY · STATUS: built …; web <url> (publish pending); email NOT yet sent` plus one `- [NNN|A/B/AB]` line per weekly item and `- [NNN|CU]` per Catch-up paper, skipped if a block for that issue exists.
- **Warnings** (block `--write` unless `--allow-warnings`): weekly rows without `found_by`, Catch-up ≠ 5 rows, empty note.
- **`--set-status`** rewrites the text after `STATUS: ` on the `## Issue NNN · … · STATUS:` header (first match only). Use it after the send (SENT), after a failed send (NOT yet sent, with reason) and after a retry succeeds.
- **Why no SEND PENDING:** upstream marks `SEND PENDING` because its email waits for a human to press a draft card. This digest sends automatically, so the block starts as `email NOT yet sent`, which is the phrase the retry routine already looks for.
- **Verified 6 Dec 2026:** a dry run on Issue 006 reports 0 new rows, 0 new catch-up lines, an existing block, and counts identical to the hand-written `ab/2026-11-29/provenance.json` (7 A / 12 B / 6 AB / 5 Catch-up).

### 6.17 `buildtools/email_body.py` and `email_body_template.txt` (added 6 Dec 2026)
- **Usage:** `python3 buildtools/email_body.py issue-NNN [--coverage "30 Nov–6 Dec 2026"] [--highlights-file f] [--stdout]`.
- **Writes** `issue-NNN/email-body.txt`: `From:`/`To:`/`Attachment:`/`Subject:` header lines, then the body in the fixed layout of §12.2 (the template file shows it with placeholders). Subject comes from `SUBJECT`, coverage from `TOPRIGHT` + the year in `KICKER`, the section list from `SECTIONS` (emoji + short name; "Wider field: big papers" → "Wider field", "Conferences, workshops, events and training" → "Conferences and training").
- **Hand-written part:** only the highlights paragraph, from `EMAIL_HIGHLIGHTS` in `content.py` or `--highlights-file`. Without it the file gets `<HIGHLIGHTS>` and the script exits 1.
- **Verified 6 Dec 2026:** with Issue 006's highlights paragraph it reproduces `issue-006/email-body.txt` exactly.

### 6.18 `buildtools/content_template.py` (added 6 Dec 2026)
A complete, renderable `content.py` with every section in canonical order, example `main`/`short`/`explainer`/Catch-up items, `QUIET` placeholder lines for Datasets, tools and code, Conferences and Funding, and `SECTIONS = [s for s in SECTIONS if s["items"]]` so unused sections drop out. `NUM = "NNN"` and `D = "/tmp/ldd-template-test/"` on purpose, so testing it can never overwrite a real issue (upstream's 29 Nov fix after an executor rebuilt a real issue over itself). Test: `python3 buildtools/render.py buildtools/content_template.py && python3 buildtools/check_issue.py /tmp/ldd-template-test/*`.

---

## 7. Data schemas (real examples)

### 7.1 `issue-NNN/content.py` (Python module)
Module constants:
- `NUM` ("005") and `SUBJECT` (the email subject)
- `TITLE` ("Literature Deep Dive")
- `KICKER` ("ISSUE 005 · 23 NOV 2026")
- `GREETING` ("Hi Mermaid Queen! 🐠")
- `TAGLINE` ("your weekly dip into reef science, interactions & AI 🐚💗")
- `VIEW_URL = view_url(NUM)`
- `TOPRIGHT` ("Issue 005 · 16–22 Nov")
- `PREHEADER` (the inbox preview line)
- `D` (absolute issue folder) and `OUT_COMPACT`, `OUT_FULL`, `OUT_TXT`
- `INTRO` (a list of HTML paragraphs)
- `KEY_PILLS`
- `SECTIONS`
- `SIGNOFF_TITLE` ("Back to the surface 🌊"), `SIGNOFF = signoff_lines()`, `DISCLAIMER` and `IMPRINT`

The first lines must put the build tools on the path: `import sys; sys.path.insert(1, '<ROOT>/buildtools')`, then `from config import view_url` and `from house_style import signoff_lines`. A full real example is [`tools/examples/content-005.py`](../tools/examples/content-005.py).

```python
SECTIONS = [
dict(title="The headline act", sub="who eats whom, and who cleans whom", items=[
 dict(kind="main", tags=[("PEER REVIEWED",1),("METHODS / TOOL",0)],          # (label, flag); the flag is not used by render.py
  head="An AI-assisted metaweb turns lake eDNA into food webs, and the webs aren't random",
  byline="Stewart, Shchapov, Cervantes-Loreto … Wood &amp; Pearman (9 authors) · Journal of Animal Ecology · 18 Nov 2026",
  body=["eDNA tells you who is in a lake, not who eats whom. ...", "They made two versions: ..."],
  caveats="The abstract doesn't say which kind of AI does the inferring ...",
  why="It's the mirror image of your thesis. ...",
  arch=dict(title="From eDNA to food webs: AI-enabled metaweb construction for lakes which captures non-random species assemblies",
            realms=["Freshwater"], modalities=["eDNA"], tasks=["Interaction inference","Network construction"],
            study_type="Methods / tool", taxa=["Fish","Invertebrates","Multiple taxa"],
            methods=["AI-assisted link inference","metaweb","null models","eDNA metabarcoding"],
            topics=["food webs","trophic interactions","community assembly","New Zealand lakes"], found_by="B"),
  ref=[("doi:10.1111/1365-2656.70405","https://doi.org/10.1111/1365-2656.70405"),("metaweb data (Zenodo)","https://zenodo.org/records/23787146")]),
 dict(kind="short", tags=[("PEER REVIEWED",1),("ICYMI",0)], arch=dict(realms=["Coral reef","Marine"], found_by="A"),
  label="ICYMI: entangled manta rays draw more cleaner wrasse (Behav Ecol, online 7 Oct).",
  text="Barr &amp; Abelson scored video of <b>278 cleaning events ...</b> [[doi:10.1093/beheco/arag125|https://doi.org/10.1093/beheco/arag125]]"),
]),
dict(title="Weekly ML/CV explainer", sub="...", items=[
 dict(kind="explainer", label="ML/CV 101 · FEW-SHOT CLASSIFICATION WITH FROZEN EMBEDDINGS", paras=["...", "..."])]),
dict(title="Catch-up", sub="...", items=[                                   # ALWAYS last; exactly 5 main items
 dict(kind="main", tags=[("PEER REVIEWED",1),("2017",0),("FIELD STUDY",0),("CORAL BLEACHING",0)],   # 4-digit year tag → catchup-log "year"
  head="Global warming and recurrent mass bleaching of corals", byline="Hughes et al. · Nature · 2017",
  body=["..."], caveats="...", why="...",
  extra=[("SINCE THEN","... [[doi:...|https://doi.org/...]]"), ("READING LEVEL","Worth a full read"), ("CODE/DATA","...")],  # omit CODE/DATA if none
  arch=dict(interest_area="Coral reef ecology and restoration", realms=["Coral reef"]),
  ref=[("doi:10.1038/nature21707","https://doi.org/10.1038/nature21707")]),                       # ref[0] must be the paper link
]),
]
```
Item kinds:
- **`main`:** a full card.
- **`short`:** a bullet with `label` (bold) and `text`.
- **`explainer`:** has `label` and `paras`.

News, event and funding items set `arch.item_type` to `news`, `event` or `funding`. Datasets use `dataset`, tools `tool`/`software`, and preprints `preprint`.

### 7.2 `archive/items.jsonl` (one JSON object per line; 165 rows as of Issue 005)
A weekly item (real row, Issue 005):
```json
{"issue": "005", "issue_date": "2026-11-23", "section": "The headline act",
 "title": "From eDNA to food webs: AI-enabled metaweb construction for lakes which captures non-random species assemblies",
 "digest_headline": "An AI-assisted metaweb turns lake eDNA into food webs, and the webs aren't random",
 "authors": ["Simon D. Stewart", "Kirill Shchapov", "Alba Cervantes‐Loreto", "Ana Zupančič", "Georgia Thomson‐Laing", "Lucy Thompson", "Marcus Vandergoes", "Susanna A. Wood", "John K. Pearman"],
 "venue": "Journal of Animal Ecology", "pub_date": "2026-11-18", "doi": "10.1111/1365-2656.70405",
 "url": "https://doi.org/10.1111/1365-2656.70405", "item_type": "paper", "modality": "none", "populations": [],
 "methods": ["AI-assisted link inference", "metaweb", "null models", "eDNA metabarcoding"],
 "topics": ["food webs", "trophic interactions", "community assembly", "New Zealand lakes"],
 "summary": "eDNA tells you who is in a lake, not who eats whom. A metaweb fills the gap: a regional list of every plausible trophic link, which you then filter down to the species found at each site.",
 "caveats": "The abstract doesn't say which kind of AI does the inferring ...", "verified": true, "source": "newsletter", "notes": "",
 "realms": ["Freshwater"], "modalities": ["eDNA"], "tasks": ["Interaction inference", "Network construction"],
 "study_type": "Methods / tool", "taxa": ["Fish", "Invertebrates", "Multiple taxa"], "relevance": 3, "found_by": "B"}
```
A Catch-up item (real row, Issue 005, shortened) adds `catchup`, `since_then`, `reading_level`, optional `code_data` and `interest_area`, and has no `found_by`:
```json
{"issue": "005", "issue_date": "2026-11-23", "section": "Catch-up",
 "title": "Understanding the value and limits of nature-based solutions to climate change and other global challenges",
 "authors": ["Nathalie Seddon", "Alexandre Chausson", "Pam Berry", "Cécile A. J. Girardin", "Alison Smith", "Beth Turner"],
 "venue": "Philosophical Transactions of the Royal Society B: Biological Sciences", "pub_date": "2020-01-27",
 "doi": "10.1098/rstb.2019.0120", "url": "https://doi.org/10.1098/rstb.2019.0120", "item_type": "paper", "catchup": true,
 "since_then": "Seddon et al. (2021) distilled it into four guiding principles, ... doi:10.1111/gcb.15513 (https://doi.org/10.1111/gcb.15513)",
 "reading_level": "Skim the abstract", "interest_area": "Restoration and nature-based solutions",
 "realms": ["Terrestrial", "Marine"], "study_type": "Review"}
```
Controlled vocabularies (used by the archive chips):
- `realms` ⊂ {Coral reef, Marine, Freshwater, Terrestrial, Deep sea, …}
- `modalities` ⊂ {Video / imagery, Acoustics, Multimodal, eDNA, Remote sensing, …}
- `tasks` ⊂ {Interaction classification, Interaction inference, Behaviour classification, Species detection, Monitoring, Detection, Network construction, …}
- `study_type` ⊂ {Empirical / field, Experimental, Methods / tool, Modelling, Review, Dataset / benchmark, Critique / evaluation, …}
- `found_by` ∈ {A, B, AB}

### 7.3 `site/archive/items.json` (derived; a JSON array)
Each row = the items.jsonl row plus the derived fields. Real example (Issue 005, last row, derived fields only):
```json
{"id": "005-0164", "issue_url": "../issues/005.html#s14", "relevance": 1, "modality_groups": [], "method_groups": [],
 "pub_status": "Peer reviewed", "similar": ["005-0163", "002-0058", "002-0062", "001-0024", "003-0090", "005-0149"],
 "similar_w": [0.1, 0.091, 0.076, 0.073, 0.072, 0.054], "zotero": true,
 "venue_clean": "Philosophical Transactions of the Royal Society B: Biological Sciences", "detail_url": "item/005-0164.html"}
```

### 7.4 `ab/<Sunday>/provenance.json`
**Canonical shape (from Issue 007, written by `build_records.py`):** `{"issue", "issue_date", "coverage", "counts": {"total_weekly", "A_only", "B_only", "both", "catchup"}, "note", "items": [{"section", "title", "doi", "url", "found_by"}]}`. When reading older weeks, compute counts from `items` (the key set drifted, as upstream's did). Real example (`ab/2026-11-22/provenance.json`, items and note truncated). The duplicate `A`/`B`/`AB`/`total` and `date`/`window` keys are legacy aliases written by hand until Issue 006 and no longer written:
```json
{"issue": "005", "issue_date": "2026-11-23", "coverage": "2026-11-16 to 2026-11-22", "date": "2026-11-22", "window": ["2026-11-16", "2026-11-22"],
 "counts": {"total_weekly": 24, "A_only": 8, "B_only": 15, "both": 1, "catchup": 5, "A": 8, "B": 15, "AB": 1, "total": 24},
 "note": "B (fetch_candidates 16-22 Nov: 60 candidates, 15 reviews, 9 Zenodo datasets, no source failures; chatter --discover: 4/25 with Bluesky posts, 0 HN) supplied most papers ... A (web pass) added the Behav Ecol manta cleaning ICYMI, ... Both found the Nature tropical land-use paper. Excluded: ... Catch-up (not counted in A/B/AB): Lauer 2022 maDLC, Ratnayake 2021, Hughes 2017, Pecl 2017, Seddon 2020; non-themed rotation; all catchup_check ok.",
 "items": [
  {"section": "The headline act", "title": "From eDNA to food webs: AI-enabled metaweb construction for lakes which captures non-random species assemblies", "doi": "10.1111/1365-2656.70405", "url": "https://doi.org/10.1111/1365-2656.70405", "found_by": "B"},
  {"section": "The headline act", "title": "Manta ray injury affects cleaner attraction, while cleaning behaviors reflect cleaner number", "doi": "10.1093/beheco/arag125", "url": "https://doi.org/10.1093/beheco/arag125", "found_by": "A"}
 ]}
```
`items` lists the weekly in-window items only, and Catch-up appears only in `counts.catchup`.

### 7.5 `catchup-log.jsonl`
Real lines:
```json
{"date": "2026-11-23", "doi": "10.1126/science.aai9214", "title": "Biodiversity redistribution under climate change: Impacts on ecosystems and human well-being", "year": 2017, "interest_area": "Climate change and human impacts, ecosystem services", "issue": "005"}
{"date": "2026-11-23", "doi": "10.1098/rstb.2019.0120", "title": "Understanding the value and limits of nature-based solutions to climate change and other global challenges", "year": 2020, "interest_area": "Restoration and nature-based solutions", "issue": "005"}
```
A paper the reader already knows (gap check) gets `"known": true` and no `issue`: `{"date": "YYYY-MM-DD", "doi": "10.x/…", "title": "…", "year": 2019, "known": true}`. None have been logged yet.

### 7.6 `sent-log.md`
```markdown
# Literature Deep Dive · sent-log

One header per edition, then one line per item: `- [NNN] Title — URL — date`. Read before choosing items; append after each send. The pipeline drops any DOI listed here.

## Issue 005 · 23 Nov 2026 · STATUS: published to the web/archive 23 Nov 2026 ~07:12 GMT, commit 1942be6 (live 200 verified); email NOT yet sent (no send tool available in this run; subject and body saved to issue-005/email-body.txt, attachment <BOT_ATTACHMENTS_DIR>/literature-deep-dive-005.html)
- [005|B] From eDNA to food webs: AI-enabled metaweb construction for lakes which captures non-random species assemblies — https://doi.org/10.1111/1365-2656.70405 — 2026-11-23
- [005|A] Manta ray injury affects cleaner attraction, while cleaning behaviors reflect cleaner number — https://doi.org/10.1093/beheco/arag125 — 2026-11-23
- [005|A] COP31 ends without a cover decision, and the ocean text goes with it (22 Nov). — https://news.un.org/en/story/2026/11/1168855 — 2026-11-23
- [005|CU] Global warming and recurrent mass bleaching of corals — https://doi.org/10.1038/nature21707 — 2026-11-23
```
- **Tags:** `[NNN|A]`, `[NNN|B]`, `[NNN|AB]` and `[NNN|CU]` (Catch-up). Issues 001–002 use plain `[NNN]`.
- **STATUS phrases in use:**
  - `published …; email SENT <date time> from <BOT_INBOX_ALIAS> to <READER_EMAIL> [via draft card (reader pressed Send)]`
  - `published; email NOT yet sent (…)`
- **When a send succeeds later** (retry or human-approved draft), edit the STATUS on that header to `email SENT <date ~time GMT> …`.

### 7.7 `issue-NNN/email-body.txt` (written every week by `email_body.py` from Issue 007; before that only when a send failed)
```text
From: <BOT_INBOX_ALIAS>
To: <READER_EMAIL>
Attachment: <BOT_ATTACHMENTS_DIR>/literature-deep-dive-005.html
Subject: Literature Deep Dive #5: AI-built food webs, few-shot reef photos and leaky birdsong

Hi Mermaid Queen! 🐠

Your Literature Deep Dive #5 is here, covering 16–22 Nov 2026. Every item was checked against its DOI, preprint server or organiser page, and the issue says where I could only read the abstract.

Read the full issue in your browser: https://aimee-duluart.github.io/literature-deep-dive/issues/005.html

The full styled issue is also attached (open the HTML file).

The headline act is an AI-assisted metaweb (J Anim Ecol) ... This week's 🐢 Catch-up is a mixed bag of classics: Lauer et al. 2022 (multi-animal DeepLabCut), ... Plus IBAC 2027 in Kruger (abstracts by 1 May 2027), ...

In this issue: 🐠 The headline act · 🕸️ Multimodal AI and interaction networks · 🐋 Bioacoustics and PAM · 🪸 Coral reef ecology and conservation · 🤖 Transferable CV/ML advances · 🌱 Restoration and nature-based solutions · 🌊 Wider field · 💡 Weekly ML/CV explainer · 💾 Datasets, tools and code · 🧐 Critiques and nulls · 🏛️ Policy and ocean news · 🎟️ Conferences and training · 💰 Funding radar · 🐢 Catch-up

Everything is also in your archive: https://aimee-duluart.github.io/literature-deep-dive/archive/

Reply to this email to change the mix.

— Nudibranchi 🐚
```

### 7.8 `preferences.md` (template; no signals logged yet)
```markdown
# Literature Deep Dive: reader preferences
Signals from the archive ("Send my preferences to Nudibranchi" emails to <BOT_INBOX_ALIAS>, subject "Digest preferences update", sent from <READER_EMAIL>), replies, and chat.
Line format in the emails: title | section | realm | methods | modality

## Liked signals (starred, More like this, read)
<!-- - YYYY-MM-DD · title | section | realm | methods | modality · signal (star / more xN / read) -->

## Disliked signals (Not interested)
<!-- - YYYY-MM-DD · title | section | realm | methods | modality -->

## Derived rules (apply when choosing and weighting items)
<!-- - e.g. more video-based interaction classification on reefs; fewer terrestrial camera-trap papers unless methodologically transferable -->
```
`fetch_candidates.py` parses both `- YYYY-MM-DD · title | … · SIGNAL` and `- YYYY-MM-DD | SIGNAL | rest` lines:
- **Liked** weight 1.0, or 0.4 for READ.
- **Disliked** = anything under "Disliked" or marked NOT INTERESTED.
- **Ignored:** UN-STAR and RESTORED.

### 7.9 `upstream-sync.json` (real, as of 29 Nov 2026; long fields shortened)
```json
{"upstream_repo": "https://github.com/Pattricksk/neurodynamics-digest", "branch": "main",
 "synced_commit": "606309c58b3757d6397e728c04087f47882cebef", "synced_commit_date": "2026-11-22T18:44:01Z",
 "synced_commit_subject": "Issue 005 (22 Nov 2026): publish issue, update index, rebuild archive",
 "previous_synced_commit": "3ad0f78e27bc009057fc36a4a6816044c1695bc5", "synced_on": "2026-11-29",
 "how_to_diff": "git clone https://github.com/Pattricksk/neurodynamics-digest /tmp/nd && cd /tmp/nd && git log --oneline <synced_commit>..HEAD && git diff <synced_commit> HEAD -- docs tools archive/index.html archive/graph.html archive/sync.js archive/search.html archive/shortlist.html",
 "ignore_paths": ["issues/", "archive/item/", "archive/items.json", "archive/shortlist.json", "index.html (issue list lines)"],
 "last_checked": "2026-11-29T18:20 Europe/London", "last_check_result": "No process changes: ... Hash advanced, nothing ported."}
```

### 7.10 `archive/shortlist.jsonl` and `site/archive/shortlist.json`
Both are currently empty (`[]`). A shortlist row uses the same fields as an items row (title, authors, venue, pub_date, doi, url, item_type, realms, modalities, tasks, study_type, taxa, methods, topics, summary, caveats, verified, notes), plus `id`, `added_date` and `status`. `shortlist.html` also reads `pub_status`, `zotero`, `venue_clean`, `detail_url` and `seed`.

### 7.11 Browser state (localStorage; never in the repo except via sync)
- `ldd-archive`: `{star:{id:1}, status:{id:"toread"|"read"}, ni:{id:1}, more:{id:n}, ts:{…}, sentAt}`
- `ldd-shortlist`
- `ldd-search-sent`
- `ldd-graph`: graph settings
- `ldd-sync-token`: the reader's PAT, stored in that browser only
- `ldd-sync-meta`
- `ldd-sync-api` (optional API base)

---

## 8. Editorial rules

### 8.1 Reader and goal (from the brief)
- **Reader:** a 2nd-year PhD student in marine conservation and AI at Queen Mary University of London. Her lab applies multimodal AI to decode and map species interactions. Her PhD automates the classification of species interactions with ML and computer vision, and the first chapter is on coral reefs.
- **Level:** she is not an ML expert. Explain methods accessibly without dumbing down the findings.
- **Goal:** keep her up to date on her research interests, plus the key big-impact papers in her wider fields.

### 8.2 Interest priority (drives ranking and section order)
1. CV/ML for automatically classifying **species interactions** (predation, symbiosis, cleaning, competition…), especially from underwater video and imagery on coral reefs. This always leads the issue.
2. Multimodal AI for decoding and mapping interactions, and the resulting interaction networks.
3. Bioacoustics and passive acoustic monitoring with ML.
4. Coral reef ecology and conservation (restoration, function, bleaching, recovery).
5. Behaviour classification (wanted, but weighted below interactions).
6. Transferable CV/ML (video understanding, multimodal and foundation models, few-shot and self-supervised learning, tracking).
7. All environments weighted equally (marine, terrestrial, freshwater, aerial).
8. Emerging tools (eDNA, remote sensing, biologging, biodiversity foundation models).
9. Climate and human impacts, and ecosystem services.
10. Restoration and nature-based solutions.
11. A few big papers from the wider field each week.

### 8.3 Sections and order
1. 🐠 **The headline act**: interactions CV/ML.
2. **Thematic sections driven by the week**, in priority order, using any of:
   - 🦀 Behaviour classification
   - 🕸️ Multimodal AI and interaction networks
   - 🐋 Bioacoustics and PAM
   - 🪸 Coral reef ecology and conservation
   - 🤖 Transferable CV/ML advances
   - 🧰 Emerging ecology and conservation tools
   - 🌍 Climate, human impacts and ecosystem services
   - 🌱 Restoration and nature-based solutions
   - 🌊 Wider field: big papers
3. 💡 **Weekly ML/CV explainer** (badge "ML/CV 101"): one technique per issue, ideally tied to a paper in that issue.
4. 💾 **Datasets, tools and code**: **always included** (from Issue 007, 6 Dec 2026, ported from upstream's 9 Nov rule). On a quiet week it is one line: "Quiet week. Nothing new verified this week." It is the **home section** for new dataset, benchmark, model/code and software-tool releases, with at most a one-line cross-reference elsewhere; 🧰 Emerging tools keeps studies that apply, evaluate or review tools. Exceptions: a tool may be the headline act if it is the week's biggest item, and Catch-up papers that are tools stay in Catch-up. Archive these rows with `item_type` `dataset` or `tool` where it fits.
5. 🧐 **Critiques and nulls**.
6. 🏛️ **Policy and ocean news**: short pointers.
7. 🎟️ **Conferences, workshops, events and training**, with verified dates and deadlines.
8. 💰 **Funding radar**: grants, travel and small research grants for a UK 2nd-year PhD, plus early-career fellowships to plan for. Mainly UK/EU, with notable US/Australia ones. Say when something is unverified.
9. **Lab corner** (only when something very key comes out of her lab, `<SUPERVISOR_1>` / `<SUPERVISOR_2>`, or her own work). Styled 🐚 `#ad3d66` on tint `#fde6ee`, as in the brief (`section_icons.py` aligned on 7 Dec 2026, when Issue 007 first used the section).
10. 🐢 **Catch-up: ALWAYS the last section** (from Issue 004 on).

**Section titles are fixed strings.** The archive tabs, relevance and `#sNN` links key on the exact `section` text, so use the titles above exactly (they are the keys of `section_icons.py` and the archive `SECTIONS` arrays; `check_issue.py` fails any section without an archive tab).

**Rule of thumb for length (from upstream):** about 6–8 full `main` write-ups for the week's best items and `short` items for the rest; reminders of deadlines listed in an earlier issue are labelled "Reminder (not new)."

**Item format:**
- **Tags:** PREPRINT / PEER REVIEWED, plus a study type and an optional ICYMI.
- **Content:** authors · venue · date; what they did, with numbers; "🧂 Caveats:"; "✨ Why it matters for you:"; the DOI.
- **Labels:** the issue never labels items by discovery method.

**Hard bans:**
- **No neuroscience or psychedelic content**, ever.
- No mixing with the operator's other digest (no "Neurodynamics", "Patrick", "Mochi" or "Pattricksk" text).
- Everything is in English: no Italian language or theming.

### 8.4 Tone and visual style
- **Name and persona:** "Literature Deep Dive", by **Nudibranchi**.
- **Greeting and address:** "Hi Mermaid Queen! 🐠", and body copy addresses her as Mermaid Queen. Metadata uses (the archive section "Amy's picks", the imprint) stay as they are.
- **Sign-off:** "— Nudibranchi" (and "— Nudibranchi 🐚" in emails).
- **Voice:** friendly, warm, a little girly and playful, but reasoned and rigorous, with no overclaiming. Add a touch of sass occasionally and at random, never at the expense of accuracy or fairness.
- **Length:** medium, about a 20-minute read. Keep the weekly part lean now that Catch-up adds about 5 minutes.
- **Look:** light ocean, soft and rounded. Email-safe rules: tables, inline styles, `bgcolor` plus `background-color`, no images or web fonts, readable in Outlook, Gmail and mobile. Rounded corners and the gradient sit on solid fallbacks.
- **Palette:**
  - page `#e3f4f6`, shell `#f4fbfb`, cards `#ffffff`, borders `#cfe8ec`
  - text `#15314a`, meta `#4f6676`, links `#0b6e7f`, brand `#c43a67`
  - explainer card `#fff7e6`, sign-off `#fdeef3`, "Why it matters" box `#f1ecff`
- **Contrast:** every text colour is at least 4.5:1 on its background.
- **Masthead:** a lagoon→blue→violet gradient (fallback `#0d7383`) with "ISSUE nnn · date", "Literature Deep Dive 🪸", the tagline and the emoji ribbon. The ribbon repeats in the footer.
- **Archive site:** the same light palette in a soft sans font, with rounded cards, pill chips, soft shadows, a pastel animated canvas header (a static frame under `prefers-reduced-motion`) and a pink coral favicon.

### 8.5 Catch-up rules
- **Count and age:** exactly **5** must-read papers, from roughly the **last 10 years** (2016 on). At most about one a week may be a truly foundational pre-2016 paper.
- **Rotation:** rotate across the reader's areas week to week and record each pick's `interest_area`. The areas are:
  - CV/ML for species interactions
  - multimodal AI and interaction networks
  - bioacoustics/PAM and soundscape ecology
  - coral reef ecology and restoration
  - behaviour classification, pose and tracking
  - transferable CV/ML (camera traps, detection/tracking, self-supervised and foundation models)
  - emerging tools
  - climate and human impacts, and ecosystem services
  - restoration and NbS
  - community ecology theory
- **Never repeat a paper:** run `catchup_check.py`. Skip the reader's own papers and anything she says she already knows.
- **Verify every paper** (Crossref/DOI page, Europe PMC, OpenAlex, arXiv). No neuroscience-journal papers.
- **Each pick** is a `main` item with:
  - tags (status, year, type, area), the title as the headline, and a byline (authors · venue · year)
  - what it found, why it mattered, caveats and "Why it matters for you"
  - `extra` rows: **SINCE THEN** (one verified line with a link), **READING LEVEL** (exactly one of "Skim the abstract", "Read the methods" or "Worth a full read") and **CODE/DATA** (omit the row if there is none)
- **Themed week**, about once a month: all 5 tell one connected story, with a one-line theme intro. Issue 004 was themed ("will your model work somewhere new?").
- **Gap check:** in the first issue of each month, ask the reader for 2–3 essential papers and log them as `known: true`.
- **Look:** 🐢, turtle copper `#8a4a1c` on `#fbeadb`. Catch-up has its own archive tab.

---

## 9. Discovery

### 9.1 B: database sweep (`fetch_candidates.py`)
| Source | Details |
|---|---|
| PubMed | E-utilities, per query group (optional `NCBI_API_KEY`) |
| Europe PMC | REST search, per query group |
| OpenAlex | groups with `openalex: true` (optional `OPENALEX_API_KEY`) |
| bioRxiv | bulk window pull, categories ecology, animal_behavior_and_cognition, zoology, evolutionary_biology, bioinformatics |
| arXiv | q-bio.PE, q-bio.QM; cs.CV+cs.LG+cs.AI pre-filtered by ecology abstract terms; eess.AS+cs.SD by bioacoustics terms; cs.CV transferable-method titles (human-object interaction, scene graph, visual relationship, video foundation, multi-object tracking, temporal action, open-vocabulary, interaction detection) |
| EcoEvoRxiv | via Crossref |
| Crossref journals | new DOIs in the window for 39 ecology/marine/acoustics/methods journals (Methods Ecol Evol, Ecol Inform, Remote Sens Ecol Conserv, Coral Reefs, Nat Ecol Evol, Global Change Biol, Ecol Evol, Ecol Lett, J Anim Ecol, Conserv Biol, Biol Conserv, MEPS, Front Mar Sci, Ecol Indic, JASA, Bioacoustics, Ecol Appl, People Nature, Mov Ecol, Anim Behav, Restor Ecol, ICES JMS, L&O Methods, Ecography, J Appl Ecol, Conserv Lett, Ecosphere, Ecol Solut Evid, Oikos, Aquat Conserv, npj Biodivers, Diversity Distrib, Ecol Monogr, TREE, Mar Pollut Bull, Ecol Model, Mar Environ Res, Behav Ecol, Funct Ecol) |
| Zenodo | new datasets and software, ranked by brief keyword groups (top 25 with score > 0) → "Datasets, tools and code" leads |

### 9.2 Chatter (`chatter.py`)
Bluesky (public AppView, no auth) and Hacker News (§6.5). Use it as a weekly attention signal and as a discovery source for papers the sweep missed. On Issue 005, the lynx Nat Ecol Evol paper came from `--discover` (buzz 49.6).

### 9.3 A: targeted web pass
This is agent browsing (§5, step 2). It covers slow-indexing journals, CV workshops, named researchers and the lab, policy and ocean news, events, funding and ICYMI. On Issue 005, A supplied 8 of 24 weekly items, B 15, and both found 1.

### 9.4 Not ported, not used
| Source | Why |
|---|---|
| **bioRxiv "top" tracker** | its data covers neuroscience only |
| **Altmetric** | needs a paid key since Nov 2025 |
| **Crossref Event Data** | API sunset in Apr 2026 |
| **Reddit** | blocks the box; needs OAuth |
| **Undermind / Edison** | no connector or plan for this reader |
| **ClinicalTrials.gov** | replaced by Zenodo |
| **medRxiv** | replaced by EcoEvoRxiv |

The upstream digest's "Best reviews of the week" section, its EEG-section rules and its psychedelic rules don't apply here.

---

## 10. Merge, dedupe and ranking (as implemented)

**Merge** (`merge()`):
- Records are walked in source order. A record matches an earlier one by **DOI** (normalised, lower-cased). Failing that, it matches by **normalised title**, but only for titles over 25 characters.
- On a match, the merged record takes the union of `sources`, `groups` and `pubtypes` and keeps the longer abstract.
- Metadata fields (title, authors, venue, date, url, source) come from the preferred source: **pubmed (0) > europepmc = crossref (1) > openalex (2) > biorxiv = medrxiv = ecoevorxiv = arxiv (3) > europepmc-preprint (4)**.

**Drops before scoring** (logged in `dropped.tsv` and `stats.dropped`):
1. Already featured: the DOI or normalised title is in `archive/items.jsonl` or `archive/shortlist.jsonl`, or the DOI appears in `sent-log.md`.
2. Errata, retractions, notices, conference abstract books and "Occurrence Download" records (title regex plus pubtypes).
3. Bulk preprints outside the window.
4. Bulk-only records (from bioRxiv, arXiv, EcoEvoRxiv or Crossref, and not also found by PubMed, EPMC or OpenAlex) whose `keywords + modality < bulk_sources.min_keyword_score` (3.0), or that match no group.

**Score** = the sum of `score_parts`:

| Part | How |
|---|---|
| `keywords` | Per group: `weight × hit`, with hit 1.0 in the title, 0.6 in the abstract only. `all_of` groups take the min over their requirements. `also_requires_re` must match or the group scores 0. API-matched groups without keywords score ≥ 1.0. PubMed records without an abstract score ≥ 0.4. Group scores are sorted, descending, and combined with decay **[1, 0.5, 0.3, 0.2]**. |
| group weights | interaction_cv 10; interaction_video 9; interaction_networks_ml 9; multimodal_eco 9; coral_reef_ml 9; bioacoustics_ml 8.5; interaction_networks 7; bioacoustics_pam 7; coral_reef 7; own_lab 6; behaviour_classification 5.5; eco_tools 5; transferable_cv_ml 4.5; datasets_benchmarks 4; restoration_nbs 4; climate_human_impacts 3.5; critiques_nulls 3; marine_conservation 3; wildcard_top_journals 0 (retrieval only); reviews_core and reviews_top_journals 0 (reviews only) |
| `modality` | Multimodal +4.0, video/imagery +3.5, acoustics +3.0. A title hit counts fully. An abstract-only hit needs ≥ 2 mentions and is multiplied by 0.6. Video plus acoustic, or explicit multimodal plus either, counts as Multimodal. (`other` = +1.0 is configured for eDNA, remote sensing and biologging.) |
| `core_priority` | +3.0 × the strongest normalised hit among interaction_cv, interaction_video, interaction_networks_ml and multimodal_eco |
| `named` | +5.0 if an author matches a named researcher (surname match plus first initial, or the full first name with `strict`). Lab-corner names set `lab_corner_candidate`. |
| `top_venue_bonus` | +1.5 for tier 1 and +0.75 for tier 2 (venue lists in `queries.json`); a tie-break only |
| `archive_sim` | 8.0 × the maximum TF-IDF cosine to any archive or shortlist row |
| `liked` / `disliked` | +10 × the max cosine to a liked signal × its weight; −6 × the max cosine to a disliked signal |
| `no_abstract` | −1.5 if the abstract is under 100 characters |
| `low_type` | −2 for editorials, comments, letters, news and similar |
| `off_domain` | −4 if the medical/driving/faces/etc. regex matches without ecological context |
| `neuro_excluded` | **−25** for neuroscience terms without ecological context, and always for psychedelic terms |
| `no_eco_context` | −5 if there is no `@eco` match (unless the record is in the transferable_cv_ml group) |
| `repository` | −8 for repository venues and types (Zenodo, figshare, OSF, Dryad, GBIF, Research Square…) |
| `stale_pubdate` | −1.5 if published more than 60 days before the window start |
| `off_topic` | −3 if the record matched no group and no named researcher |

**Keyword negations** strip false hits, e.g. the Google Coral TPU, "random forest", "bird's-eye view", "ecologically valid", PAM in the sense of pulse-amplitude modulation, and CorelDraw.

**Output:** records are sorted by score, then split into primary (non-review) records, of which the top 60 become `candidates`, and reviews, of which the top 15 become `reviews` (detected by pubtype, title regex or abstract regex). Datasets come from Zenodo.

**Agent-side ranking for the issue:** the agent ranks by the brief's priority order (§8.2) and study quality, with the venue as a tie-break only. Chatter is a weak signal. Lab corner appears only when an item is genuinely key.

---

## 11. Verification rules and automated checks

**Human/agent rules:**
- **Every item is verified against its real source.** No invented papers, authors, numbers, deadlines or links. Never cite an email alone as a source.
- Say when only the abstract could be read, or when a publisher's bot check blocked the full text.
- Funding and events need verified dates and deadlines, or an explicit "unverified".
- No overclaiming, and preprints are labelled PREPRINT.

**`check_issue.py` (exit 1 on any failure):**
1. **Size:** the compact HTML must be ≤ **80 KB** (hard limit; target < 60). Gmail clips at about 102 KB, and Grok Bot draft cards have a body size limit.
2. **No CJK characters.**
3. **No neuroscience or psychedelic terms:** `psychedel*`, psilocybin, ayahuasca, mescaline, LSD, DMT, ketamine, `neuroscien*`, fMRI, EEG, `hippocamp*`, cortical, `neurotransmit*`, `telencephal*`.
4. **Addresses:** the only address allowed anywhere is `<BOT_INBOX_ALIAS>`. `<READER_EMAIL>` may appear as text (in the sign-off) but never as a `mailto:`. Any other address fails, and `<OTHER_DIGEST_INBOX>` fails explicitly.
5. **No digest mix-ups:** the text must not match `Neurodynamics|Mochi|Patrick|Pattricksk`.
6. **No dark body background** (bgcolor/background `#0xxxxx`/`#1xxxxx`).
7. **"Nudibranchi"** must be present.
8. **From Issue 004 on** (`CATCHUP_FROM = 4`, detected from `issue-NNN` in the file name):
   - HTML: a `data-section="Catch-up"` must exist and be the **last** `data-section`
   - full copy: exactly 5 `SINCE THEN` after it
   - compact copy: exactly 5 `&bull; <a` lines in the Catch-up block
   - `.txt`: must contain `CATCH-UP`
9. **Section-name drift (6 Dec 2026):** every `data-section` title in an HTML copy must appear in `site/archive/index.html`'s `SECTIONS` array (skipped if that file isn't found, e.g. in the published `tools/` copy).
10. **From Issue 007 on** (`DATASETS_FROM = 7`): HTML must contain `data-section="Datasets, tools and code"` and the `.txt` must contain `DATASETS, TOOLS AND CODE`.

**`catchup_check.py`:** every Catch-up pick must print `ok` (§6.11).

**Before emailing:** the live issue URL and `/archive/` must return HTTP 200.

---

## 12. Email delivery and the sent-log

### 12.1 Addresses and transport
- **From:** `<BOT_INBOX_ALIAS>`, the `+deepdive` sub-address of the bot's single Grok Bot inbox. The account allows only one inbox, shared with the operator's other digest, and the tag keeps this digest's mail and reply routines separate.
- **To:** `<READER_EMAIL>` **only**. Never add other recipients, and don't mark the mail as unsolicited.
- **Subject:** `Literature Deep Dive #<n>: <hook>`, where n is unpadded.
- **Attachment:** the full web HTML, `literature-deep-dive-<nnn>.html`, taken from `<BOT_ATTACHMENTS_DIR>`. On Grok Bot, attachments must sit in the bot's own `attachments/` folder to be attachable.
- **Junk:** institutional Outlook may junk the mail, so ask the reader to check junk after every first send or address change.

### 12.2 Body format
The body is plain text, because Grok Bot draft cards take basic HTML or plain text only. Since 6 Dec 2026 it is generated by `buildtools/email_body.py` into `issue-<nnn>/email-body.txt` every week (skeleton: `buildtools/email_body_template.txt`), and the send and every retry use that file verbatim, so the layout never drifts. Real example in §7.7. In order:
1. `Hi Mermaid Queen! 🐠`
2. `Your Literature Deep Dive #<n> is here, covering <window>.` plus a verification sentence
3. `Read the full issue in your browser: <SITE>/issues/<nnn>.html`
4. `The full styled issue is also attached (open the HTML file).`
5. One paragraph of highlights, including the 5 Catch-up picks and key deadlines
6. `In this issue:` followed by the emoji section list joined with ` · `, ending `🐢 Catch-up`
7. `Everything is also in your archive: <SITE>/archive/`
8. `Reply to this email to change the mix.`
9. `— Nudibranchi 🐚`

**Longer variant:** the upstream 9 Nov format also allows a condensed body with numbered section headings and one bullet per item (headline, authors · venue · date, DOI link). The explainer then says "(in the web issue)", the Catch-up picks come last, and the body ends with the feedback line, next-issue time, sign-off and disclaimer. Issue 003's updated email used this format.

### 12.3 Sent-log
Append the block described in §7.6 after every send. The pipeline reads every DOI in this file and never proposes it again.

### 12.4 History
| Issue | What happened |
|---|---|
| 001–003 | Sent from draft cards the reader pressed |
| 003 (updated edition) | Published, but its email draft was not sent at the time of logging |
| 004 | Auto-send and every hourly retry failed (no send tool in scheduled runs). Sent at about 13:48 GMT from a draft card. |
| 005 | Auto-send failed; logged as "email NOT yet sent", and a draft card was raised at noon. Whether it was sent afterwards isn't in the log yet, so update the STATUS line once confirmed. |

---

## 13. Send-retry fallback (and why it exists)

**Why:**
- The reader asked (3 Nov 2026) for issues to be sent **automatically, with no draft card**.
- On Grok Bot, **scheduled routine runs have no email-send tool**. Even in chat, the bot has only `DraftExternalMessage`, which raises a draft card a human must press. So a fully unattended send is impossible on that platform.
- The reader also asked (9 Nov 2026) for hourly retries for five hours if the email doesn't go out.

**What happens:**
1. **Weekly run:** if sending fails, raise **no** card. Instead write the exact subject and body to `issue-<nnn>/email-body.txt` and log `published; email NOT yet sent` in `sent-log.md`.
2. **Retry routine:** runs on Mondays at 08:00–12:00, hourly. Each run:
   - finds today's issue and its sent-log line, and searches sent mail for `Literature Deep Dive #<n>` sent today
   - stays silent if the issue was already sent, none was published today, or a card is already waiting
   - otherwise sends exactly one email (same body and attachment), marks it SENT and tells the reader in one line
3. **The 12:00 run:** if it still can't send, it puts the email on a **draft card** for the reader (a human approval step) and says in one line that automatic sending failed all morning. Earlier failed runs stay quiet.

**Proposed improvement, not yet applied:** raise the card right after the 07:00 build (around 07:15) instead of at noon. This was offered to the reader on 16 Nov, with no answer recorded. **On a platform with SMTP or a mail API, none of this is needed:** send directly from the weekly job (Appendix B) and keep the retry loop for transient failures only.

---

## 14. Email-request handling (reader feedback loop)

**Trigger:** an email to `<BOT_INBOX_ALIAS>` from `<READER_EMAIL>`. The archive's buttons create these as `mailto:` links with fixed subjects:

| Subject | Sent by | Body | Action |
|---|---|---|---|
| `Shortlist add request` | search.html "Send to Nudibranchi" | `Title:` / `Authors:` / `Year:` / `Venue:` / `DOI/URL:` / … | Verify the paper from a real source (never the email alone), summarise, tag with the reader-domain fields and append to `archive/shortlist.jsonl`. Skip it if it is already in items or shortlist. |
| `Archive promote request` | shortlist.html "⇧ Add to archive" | `Title:` / `DOI/URL:` / `Shortlist id:` / `Why it earns a place:` | Move the row from shortlist.jsonl to items.jsonl as an "Amy's picks" item, with her notes and why line. |
| `Shortlist remove request` | shortlist.html | title and id | Drop that row from shortlist.jsonl. |
| `Digest preferences update` | archive "Send my preferences to Nudibranchi" | one line per signal, `title \| section \| realm \| methods \| modality` (star / more / read / not interested); if over 1800 characters the user copies it to the clipboard and pastes | Log only new or changed signals in `preferences.md` (append-only, dated). Add a derived rule only once a pattern repeats. |
| anything else | a reply to the issue | free text | Update `brief.md` and add a dated change-log line. |

After any data change, run `build_archive_site.py` and `publish.sh`. Never reply to the email or message anyone else, and tell the reader in one or two chat lines what changed. Stay silent if nothing was needed.

---

## 15. Upstream process sync

- **Why:** the reader asked (9 Nov 2026) that process improvements the operator uses for his *Neurodynamics Digest* (public repo `Pattricksk/neurodynamics-digest`) also be ported here.
- **Schedule:** Sundays at about 18:00 Europe/London. The upstream repo is **read-only**: never push, comment or edit.
- **Steps:**
  1. Read `upstream-sync.json`.
  2. Clone or fetch upstream into a temp folder.
  3. Run `git log <synced_commit>..HEAD` and `git diff <synced_commit> HEAD -- docs tools archive/index.html archive/graph.html archive/sync.js archive/search.html archive/shortlist.html`. Ignore issue content (`issues/`, `archive/item/`, `archive/items.json`, `archive/shortlist.json`, the issue lines in `index.html`).
  4. **If nothing relevant changed:** advance the hash and stay quiet.
  5. **If something changed:** port every relevant process improvement, retuned to this brief (interests, light ocean style, Mermaid Queen, only `<BOT_INBOX_ALIAS>`, no neuroscience or psychedelic content, never mixing data, site, mail or routines). Then update `docs/PROCESS.md` and the brief change log, run `check_issue.py` on the latest issue, rebuild and publish, confirm the site returns 200, update `upstream-sync.json`, and tell the reader in two or three sentences what was ported and what was skipped. Send no email.
- **History:**
  - 4 Nov: initial port of the search upgrade.
  - 9 Nov: port to `7b3af31` (Catch-up, extra rows, provenance schema, usage flag, gap check, plain-text email body, Catch-up checks).
  - 29 Nov: marker at `606309c`, with no process changes.
  - 6 Dec: port to `fbc7b7c` (upstream's 29 Nov porting-guide rewrite): Datasets, tools and code always included + home-section rule; `/tmp` content template + render overwrite guard; `build_records.py` (from upstream's `build_records_template.py`, adapted to auto-send and made idempotent); `email_body.py` + template; section-name drift check; failure modes and chat-note items. Skipped: upstream's draft-card/SEND PENDING hand-off, EEG/Best reviews/Buzz/biorxiv-top rules, `PROCESS_shared.md`, the upstream README (an Amy-specific `README.md` was added to the repo root instead). Routine prompt edits proposed, not applied (no routine tool in the sync run): Appendix A.5.

---

## 16. Archive site: build, hosting, cross-device sync

- **Hosting:** GitHub Pages from the `main` branch root of the public repo `aimee-duluart/literature-deep-dive`. The repo has `.nojekyll`, `robots.txt` with `Disallow: /`, and `noindex` on every page. URLs:
  - `https://aimee-duluart.github.io/literature-deep-dive/` (landing page)
  - `…/issues/<nnn>.html`
  - `…/archive/` (archive)
  - `…/archive/graph.html`, `search.html` and `shortlist.html`
  - `…/archive/item/<id>.html`
  - `…/docs/PROCESS.md` and `REBUILD.md`
- **Landing page:** gradient masthead plus white cards, with the issue list below `<!-- ISSUES (newest first) -->`, one `<li>` per issue.
- **Archive (`archive/index.html`):**
  - section tabs (the `SECTIONS` array, mirrored in `graph.html`; a tab appears once a section has items; Catch-up has its own tab)
  - chips for realm, data modality, task, study type and publication status
  - selects for method, taxon, month, venue, issue and relevance
  - views: All / ⭐ Starred / To read / Read / 🙈 Quarantined
  - "More like this" (uses `similar`)
  - "Send my preferences to Nudibranchi" (mailto)
  - Adding a new section means updating `buildtools/section_icons.py` **and** the `SECTIONS` arrays in `archive/index.html` and `archive/graph.html`.
- **Graph view (`archive/graph.html`):**
  - d3-force graph, vendored in `archive/vendor/` (ISC licence)
  - node colour = data modality
  - links by shared ecosystem, modality, task or method family, with optional taxon, topics, authors or text similarity
  - tag nodes, filters, the same marks as the archive, a side panel and shortlist/quarantine toggles
  - settings saved in `ldd-graph`
- **Literature search (`archive/search.html`):** free client-side search over Semantic Scholar, OpenAlex and Europe PMC, plus recommendations. "Send to Nudibranchi" creates a Shortlist add request.
- **Item pages:** Zotero `citation_*` meta tags (the Zotero connector can save them), tags, summary, caveats, Catch-up extras, and links to the paper and the issue.
- **Cross-device sync (`archive/sync.js`):**
  - syncs `ldd-archive`, `ldd-shortlist` and `ldd-search-sent` to `user-state.json` on the **`user-state`** branch through the GitHub contents API
  - merges per leaf with timestamps; deletions are tombstones, and the newest leaf wins
  - **needs the reader's own fine-grained PAT** (owner = the repo owner, only this repo, Contents read+write), pasted into the ⇅ dialog on **each** device and stored only in that browser's localStorage. It can't be set up on her behalf.
  - without a token, everything works locally
  - **Public-repo caveat:** the marked item ids in `user-state.json` are publicly readable, though nothing else is stored there
  - **Automation (publish.sh and every routine) must never touch `user-state`**
- **Build and publish:** see §5, step 7 and §6.14–6.15.

---

## 17. Known failure modes

| # | Failure | Symptom | Fix / prevention |
|---|---|---|---|
| 1 | **Box refresh wipes `build/`, `out/`, `dist/`, `target/`, `coverage/` and dot-caches** | scripts or pipeline outputs vanish (16 Nov and 23 Nov) | scripts in `buildtools/`, outputs in `pipeline/runs/`, durable facts in `ab/`; see §4.1 and §20 |
| 2 | **No send tool in scheduled runs** (Grok Bot) | auto-send and all retries fail; the card appears at noon | §13; on other platforms use SMTP or an API (Appendix B) |
| 3 | **Email too big** | Gmail clips at about 102 KB; the draft card rejects the body | compact copy ≤ 80 KB (explainer and Catch-up as pointers), full HTML as attachment, lean weekly items |
| 4 | **Junk folder** | the reader doesn't see the mail | ask her to check junk; whitelist the sender |
| 5 | **`&` escaping** | raw `&` in content strings is invalid HTML; Crossref venues can arrive pre-escaped (`Nature Ecology &amp; Evolution` in an Issue 001 row), which the item pages then double-escape to a visible `&amp;` | write `&amp;` in content.py HTML strings (not in TAGLINE/PREHEADER/DISCLAIMER); `html.unescape()` venues from APIs before writing archive rows |
| 6 | **Template overwrite** | rendering a copied content.py rewrites the previous issue | change `D`/`OUT_*` first; since 6 Dec `render.py` refuses a folder whose number ≠ `NUM`, and `content_template.py` writes to `/tmp` |
| 7 | **Unknown section title** | `KeyError` in render.py | add the title to `section_icons.py` (and the archive `SECTIONS` arrays) |
| 8 | **Issue HTML not yet in `site/issues/`** | `build_archive_site.py` crashes reading anchors | copy `issue-NNN.html` to `site/issues/NNN.html` first |
| 9 | **Template page missing** | `build_archive_site.py` crashes | it needs `site/archive/item/004-0135.html` as its head/style template; don't delete it |
| 10 | **Duplicate rows** | items.jsonl and catchup-log rows appear twice | fixed 6 Dec: `build_records.py` and `archive_items.py --write` skip rows already present (DOI, else title); the site still dedupes only by `(issue, title)` |
| 11 | **publish.sh stops** | "origin/main has commits not in local main", or a commit error when nothing changed | `git -C site pull --ff-only` (never force), or skip the publish when nothing changed |
| 12 | **Crossref 429 / publisher bot checks** | `meta.py` errors; full text unreadable | re-run later or use OpenAlex/Europe PMC; say "abstract only" in the issue |
| 13 | **API drift** | Bluesky, arXiv or Crossref change | each source is isolated; check `stats.json.failures` and `chatter.json.n_errors` |
| 14 | **Unported sources** | gaps in discovery | bioRxiv top (neuro-only), Altmetric (key), Crossref Event Data (sunset), Reddit (OAuth/blocked), Undermind (no connector); the A pass covers the gaps |
| 15 | **Shortlist JSON not rebuilt** | rebuilt `build_archive_site.py` doesn't regenerate `site/archive/shortlist.json` | currently both files are empty; when a row lands, write `shortlist.json` (a JSON array of rows with `id`, `added_date`, `status` and the derived fields) or extend the builder |
| 16 | **check_issue false positives** | e.g. "EEG", "cortical", "LSD" or the word "Patrick" in a legitimate item | rephrase; never weaken the rule for neuro/psychedelic content |
| 17 | **Usage limits** | runs are capped by credit | keep issues efficient; mention usage only if a run used about 2× the baseline |
| 18 | **Lab corner icon mismatch** (fixed 7 Dec 2026) | the brief said 🐚 `#ad3d66` while the code rendered 🔬 `#0f6b5a` | `section_icons.py` now matches the brief; the archive tab already did |
| 19 | **Sent-log out of date** | the 005 header still says "NOT yet sent" | after any human-approved send, edit the header STATUS |
| 20 | **Prompt path drift** | routine prompts still name `build/…`, `issue-003/content.py` as the template, and `archive/preferences.md` (the file is `preferences.md`); the 29 Nov compat `build/` copy is **gone** from the box (6 Dec), so `build/…` commands now fail | read as `buildtools/…`, the latest issue's `content.py` and `preferences.md`; paste the prompt edits in Appendix A.5 |
| 21 | **Section-name drift** (upstream 21.5) | an off-list section title gets no archive tab, relevance boost or anchor | fixed titles (§8.3); `render.py` raises `KeyError` for titles missing from `section_icons.py`; `check_issue.py` fails titles missing from the archive `SECTIONS` array |
| 22 | **Provenance schema drift** (upstream 21.6) | `counts` keys differ week to week (legacy `A`/`B`/`AB`/`total` aliases) | `build_records.py` writes the canonical shape; compute counts from `items` for old weeks |
| 23 | **Empty required section** | a section with no items is skipped by the template, so `check_issue.py` reports Datasets missing | give it one `QUIET` line ("Quiet week. Nothing new verified this week.") |
| 24 | **Publisher bot checks and API hosts** (upstream 21.8) | Springer/Elsevier/Cell pages time out or show a bot check; bioRxiv PDFs return 429; `public.api.bsky.app` search returns 403; EU Funding & Tenders pages are JS-only | headless Chrome (`--headless=new --dump-dom`) if available, else read the abstract via Crossref/OpenAlex/Europe PMC and say "abstract only"; use the bioRxiv full-text HTML page; try `api.bsky.app` searchPosts; EU F&T topic JSON at `ec.europa.eu/info/funding-tenders/opportunities/data/topicDetails/<topic>.json` |
| 25 | **Thin chatter** (upstream 21.9) | most weeks only a few candidates have Bluesky/HN posts (Issue 006: 4 of 25) | use chatter only as a tie-break and discovery aid; never inflate "buzz" in the issue |

---

## 18. Mapping Grok Bot features to generic equivalents

| Grok Bot feature | What it does here | Generic equivalent |
|---|---|---|
| **Routines** (scheduled: `CRON_TZ=Europe/London 0 7 * * 1`, `0 8-12 * * 1`, `0 18 * * 0`; flexible ±15 min) | weekly issue, send retry, process sync | cron/systemd timers, or GitHub Actions `schedule:` (UTC: adjust for BST), invoking an agent CLI or a script with the prompt from Appendix A |
| **Routines** (email trigger: inbox `<BOT_INBOX_ALIAS>`, from `<READER_EMAIL>`) | feedback loop (§14) | IMAP IDLE or polling worker, a mail-provider inbound webhook (SendGrid/Mailgun/Postmark inbound parse) or a Gmail push via Pub/Sub |
| **Agent inbox** (one `@mail.grokbot.com` inbox, `+tag` sub-addresses) | sender identity and reply target | a dedicated mailbox or alias on your domain; plus-addressing or a separate address per digest |
| **DraftExternalMessage / draft cards** | the only way to send on Grok Bot; a human presses Send | a human-approval step: a PR to approve, a Slack/Teams approval button, or "reply YES to send". Or skip approval and send via SMTP/API if the reader has opted into automatic sending (she has, 3 Nov 2026). |
| **Attachments folder** (`/home/box/agent-data/agents/<bot-id>/attachments/`) | files must be here to attach to a draft card | any path your mailer reads; attach `issue-NNN.html` directly |
| **Subagents / executors** | parallel research, the web pass, long builds | worker processes or job-queue tasks (one per source or section), or separate agent invocations with narrower prompts |
| **Memory** (bot memory notes, e.g. "reader asked for auto-send 3 Nov") | persistent preferences | `brief.md` + `preferences.md` (already the source of truth); keep everything in versioned files |
| **Chat with the reader** (status notes, monthly gap check) | human-in-the-loop channel | an email or Slack DM to the reader, or a status section on the site |
| **Auto-review** (safety check on tool calls; blocks risky actions until a human approves) | guards pushes, sends, secrets | CI checks + branch protection; a "dry-run then approve" mode; a secret scanner (gitleaks) on the repo |
| **The box** (persistent Linux VM, wiped folders on refresh) | runtime | any VM or container with a persistent volume; keep state in git |
| **Box `gh` login** (belongs to the operator, not the reader) | read-only use for the upstream repo | a read-only token or anonymous clone; publish only with the reader-repo token |

---

## 19. Troubleshooting

- **Prove the toolchain:**
  ```bash
  mkdir -p /tmp/rt && sed "s#^D = .*#D = '/tmp/rt/'#" issue-005/content.py > /tmp/rt/content.py && python3 buildtools/render.py /tmp/rt/content.py
  cmp /tmp/rt/issue-005.html site/issues/005.html && echo identical
  ```
  The two must be identical (verified 29 Nov 2026).
- **`check_issue.py` says compact > 80 KB:** shorten or remove weekly items, move detail into the web copy, and use `short` items instead of `main`.
- **"Catch-up has N items":** the issue needs exactly 5 `main` items in Catch-up, each with exactly one `SINCE THEN` extra, and no other section after Catch-up.
- **"unexpected email address(es)":** remove addresses from content. Only `<BOT_INBOX_ALIAS>` is allowed, and the reader's address only as text.
- **"possible digest mix-up":** some text says Neurodynamics, Mochi, Patrick or Pattricksk. Remove it.
- **The pipeline finds nothing or a source fails:** check `pipeline/runs/SUN/stats.json` → `failures`. Retry the one source with `--sources <name>` and a separate `--out`, then merge by hand. Check the network and User-Agent.
- **chatter.py: "No such file …candidates.json":** run `fetch_candidates.py` for the same `--end` first (it writes `runs/<end>/`).
- **The site build adds 0 rows after `--write`:** the rows' `(issue, title)` already exist in items.json, or `site/issues/NNN.html` is missing.
- **Recover `archive/items.jsonl` from the live site:** fetch `archive/items.json` and write each element as a line, dropping the derived keys `id`, `issue_url`, `modality_groups`, `method_groups`, `pub_status`, `similar`, `similar_w`, `zotero`, `venue_clean` and `detail_url` (keep `relevance`).
- **Publish refused:** never force-push. Inspect `git -C site log origin/main -3`, run `git -C site pull --ff-only`, re-run the build, then publish.
- **Pages still 404 after publishing:** wait 1–3 minutes, then check the repo's Actions/Pages status.
- **The email didn't arrive:** check `sent-log.md`, the bot's sent mail and the reader's junk folder. Re-send only if the sent mail shows nothing, never twice.
- **`render.py`: "refusing to write …":** `D`/`OUT_*` still point at another issue's folder. Set `NUM` and `D` to the new issue.
- **`check_issue.py`: "missing 'Datasets, tools and code' section":** add one `QUIET` short item to that section (from Issue 007 it must always be present).
- **`check_issue.py`: "section title(s) with no archive tab":** use the exact title from §8.3, or (for a genuinely new section) add it to `section_icons.py` and both archive `SECTIONS` arrays.
- **`build_records.py` refuses to write:** read the WARNING lines (missing `found_by`, Catch-up ≠ 5, no note), fix `content.py` and re-run; re-running is safe.
- **`email_body.py` exits 1:** add `EMAIL_HIGHLIGHTS = "…"` to `content.py` (or `--highlights-file`) and re-run.
- **Box refresh happened:** `buildtools/`, `pipeline/`, `issue-*/`, `ab/`, `archive/` and `site/` survive. `pipeline/runs/` should survive too (it is not a wiped name), but treat it as scratch. Re-run the B sweep if needed.

---

## 20. Compatibility note: `build/` became `buildtools/`

- **Until 23 Nov 2026,** the scripts lived in `build/` and pipeline outputs in `pipeline/out/`. Both names are wiped on a Grok Bot box refresh.
- **Now:** `buildtools/` is canonical, and every script docstring, `docs/PROCESS.md`, `HANDOVER.md`, the brief and every `issue-*/content.py` (`sys.path.insert(1, '<ROOT>/buildtools')`) point at it. `fetch_candidates.py` and `chatter.py` default to `pipeline/runs/<date>/`, and chatter falls back to a legacy `out/<date>/` if that is all there is.
- **Compat copy:** a temporary `build/` copy (identical to `buildtools/`, with a `README-COMPAT.txt`) was created on the box on 29 Nov 2026, so any routine prompt still saying `build/…` keeps working until it is edited. It disappears at the next refresh. Never edit it.
- **Rule of thumb:** wherever an older prompt or note says `build/X`, run `buildtools/X`.

---

## Appendix A: the four routine prompts (verbatim)

These are copied from `docs-src/routines-verbatim.md`, as exported on 29 Nov 2026. **Substitutions made for this public copy:**
- the reader's address → `<READER_EMAIL>`
- the bot's sender alias → `<BOT_INBOX_ALIAS>`
- the operator's unsuffixed inbox → `<OTHER_DIGEST_INBOX>`
- the lab's supervisor names → `<SUPERVISOR_1>/<SUPERVISOR_2>`

Paths such as `build/…` are left exactly as scheduled at export time. Read them as `buildtools/…` (§20), since the routine owner is updating them. **6 Dec 2026:** the process-sync run had no tool to read or edit routines, so A.1–A.4 are still the 29 Nov export (they could not be re-read live), and the edits needed to use the 6 Dec improvements are listed in **A.5** (proposed, not yet applied). Once applied, replace A.1–A.4 with the new live text.

### A.1 Literature Deep Dive weekly issue
- id: literature-deep-dive-weekly-issue
- schedule: CRON_TZ=Europe/London 0 7 * * 1 (flexible, ±15 min; server-picked start 06:49)
- prompt:

Produce this week's Literature Deep Dive issue for Amy (addressed as Mermaid Queen), covering the previous Mon–Sun. Work only in /workspace/amy-digest and keep it completely separate from Patrick's Neurodynamics Digest (/workspace/newsletter and Patrick's repo are read-only; never touch Patrick's repo, unsuffixed inbox address or routines). brief.md is the authority and docs/PROCESS.md is the procedure; also read archive/preferences.md and check archive/items.jsonl, sent-log.md and catchup-log.jsonl so nothing already featured is repeated. Keep usage efficient.
1. B sweep: `python3 pipeline/fetch_candidates.py --start <Mon> --end <Sun>`, then `python3 pipeline/chatter.py --date <Sun> --top 10 --discover`.
2. A pass: targeted web search for gaps, in Amy's priority order: CV/ML for species interactions; multimodal AI and interaction networks; bioacoustics/PAM; coral reefs; behaviour classification (lower weight); transferable CV/ML; all environments equally; emerging tools; climate/human impacts and ecosystem services; restoration/NbS; big papers from the wider field.
3. Merge and dedupe (DOI, else title), open and verify every item against its real source (never invent papers, numbers or links; say when something couldn't be verified), and write ab/<Sunday>/provenance.json with found_by A/B/AB per the PROCESS.md schema.
3b. Catch-up: pick exactly 5 must-read papers from roughly the last 10 years for the final Catch-up section per brief.md and docs/PROCESS.md §11. Rotate areas (a themed week about monthly), allow at most one pre-2016 paper, run `python3 build/catchup_check.py <doi or title>` until every pick prints ok, verify each, and add SINCE THEN / READING LEVEL / CODE/DATA (omit CODE/DATA if none). They aren't counted in A/B/AB.
4. Write and build the next issue with the scripts in build/ (full HTML, compact HTML under 80KB, plain text) into issue-<nnn>/, starting from issue-003/content.py, in the light ocean Nudibranchi style with the regular sections (explainer, datasets/tools, critiques/nulls, policy & ocean news, conferences/training, funding), Catch-up always last. Keep the weekly part a little leaner so the compact email stays under 80KB. Add a lab corner only for the QMUL <SUPERVISOR_1>/<SUPERVISOR_2> lab or Amy's own work, and only when key. No neuroscience or psychedelic content. The only mailto is <BOT_INBOX_ALIAS>.
5. Run `python3 build/check_issue.py <issue>` and fix everything until it passes.
6. Publish issues/<nnn>.html, update the landing page, append the rows to archive/items.jsonl and 5 lines to catchup-log.jsonl, rebuild with `python3 build/build_archive_site.py` and publish with `build/publish.sh "Issue NNN"` (AMY_GITHUB_TOKEN from env only, never printed; never touch the user-state branch). Confirm the live issue and archive return 200 before emailing.
7. Amy asked (3 Nov 2026) for issues to be SENT AUTOMATICALLY, without a draft card. Always copy the full issue HTML into the bot's attachments/ folder as literature-deep-dive-<nnn>.html. First check the inbox's sent mail and sent-log.md so the same issue is never sent twice. Then send exactly one email from <BOT_INBOX_ALIAS> to <READER_EMAIL> only (no other recipients), not marked unsolicited. Subject "Literature Deep Dive #<n>: <hook>". Body: a short plain-text note in the same format as issue 3's email (greeting "Hi Mermaid Queen! 🐠", dates covered, browser link to the issue, one-paragraph summary of the highlights including the Catch-up picks, the section list with emoji ending 🐢 Catch-up, archive link, "Reply to this email to change the mix.", sign-off "— Nudibranchi 🐚"), with that HTML attached. Append the issue to sent-log.md as SENT. If the send tool isn't available or the send fails, do NOT raise a draft card: mark the issue in sent-log.md as "published; email NOT yet sent" and save the exact subject and body to issue-<nnn>/email-body.txt. The "Literature Deep Dive send retry" routine then retries hourly 08:00–12:00 and falls back to a card only after the last try.
8. Add a dated line to the brief's change log only if the brief changed.
Then post a short note to Amy in this Grok Bot chat: issue number, live link, a one-line summary of highlights, item count, A/B/AB counts, and whether the email went out (if not, say it will retry hourly until noon); remind her to check junk if it's missing. Mention usage only if this run used about twice the baseline or more. In the first issue of each month, ask her for 2–3 essential papers for Catch-up (log any she gives in catchup-log.jsonl with known: true). If the build, check or publish fails, tell her what failed instead of sending a partial issue.

### A.2 Literature Deep Dive email requests
- id: literature-deep-dive-email-requests
- trigger: {"type":"email","inbox":"<BOT_INBOX_ALIAS>","from":["<READER_EMAIL>"]}
- prompt:

An email from Amy arrived at <BOT_INBOX_ALIAS> (Literature Deep Dive; fully separate from Patrick's digest, never touch /workspace/newsletter or Patrick's repo). Read it and handle it per /workspace/amy-digest/brief.md, using the same logic as Patrick's digest but on Amy's files under /workspace/amy-digest:
- "Shortlist add request": verify the paper from a real source (never the email alone), summarise, tag with Amy-domain fields, append to archive/shortlist.jsonl (skip if already in items.jsonl or shortlist.jsonl).
- "Archive promote request": move the row from shortlist.jsonl to items.jsonl as an "Amy's picks" item with her notes and why line.
- "Shortlist remove request": drop that row from shortlist.jsonl.
- "Digest preferences update": log only new or changed signals in archive/preferences.md (append only, dated) and add a derived rule only once a pattern repeats.
- Any other reply (feedback, topic or style changes): update brief.md and add a dated change-log line.
After any data change, run build/build_archive_site.py and push with build/publish.sh using only AMY_GITHUB_TOKEN. Do not reply to the email or send any message to anyone else. Tell Amy in this Grok Bot chat in one or two lines what changed; if the email needs nothing, stay quiet.

### A.3 Literature Deep Dive send retry
- id: literature-deep-dive-send-retry
- schedule: CRON_TZ=Europe/London 0 8-12 * * 1 (flexible, ±15 min; server-picked start :45 of 07–11)
- prompt:

Retry for Amy's Monday Literature Deep Dive email (she asked on 9 Nov 2026: if it doesn't go out automatically, retry once an hour for 5 hours until it does). Work only in /workspace/amy-digest; never touch Patrick's Neurodynamics Digest, repo, unsuffixed inbox or routines.
1. Find this week's issue: the newest issue-<nnn>/ built today, and its line in sent-log.md. Also search the inbox's sent mail for "Literature Deep Dive #<n>" sent today.
2. If that issue was already emailed (sent mail shows it, or sent-log says SENT), or no issue was published today, or a draft card for it is already waiting in chat, do nothing and send no chat message.
3. Otherwise send exactly one email from <BOT_INBOX_ALIAS> to <READER_EMAIL> only, not marked unsolicited, with subject "Literature Deep Dive #<n>: <hook>" and the same plain-text body format as previous issues (greeting "Hi Mermaid Queen! 🐠", dates covered, browser link to issues/<nnn>.html, one-paragraph highlights, emoji section list, archive link, "Reply to this email to change the mix.", "— Nudibranchi 🐚"), with the full issue HTML attached from the bot's attachments/ folder as literature-deep-dive-<nnn>.html. Then mark it SENT in sent-log.md with the time and tell Amy in this chat in one line that it went out on retry.
4. If the send still isn't possible and this is the 12:00 run (the last of the 5), put the email on a draft card for Amy instead and tell her in one line that automatic sending failed all morning. On earlier failed runs, stay quiet.

### A.4 Literature Deep Dive process sync
- id: literature-deep-dive-process-sync
- schedule: CRON_TZ=Europe/London 0 18 * * 0 (flexible, ±15 min; server-picked start 18:15)
- prompt:

Amy asked (9 Nov 2026) that process updates Patrick uses for his Neurodynamics Digest also get integrated into her Literature Deep Dive. Each run: read /workspace/amy-digest/upstream-sync.json for the last synced commit, then check https://github.com/Pattricksk/neurodynamics-digest (READ-ONLY: never push, comment or edit; use the box's gh login for reads only) and /workspace/newsletter (read-only) for process changes since then: docs/PROCESS.md, pipeline/search sources and scoring, checks, site features. If nothing relevant changed, update the synced hash if needed and stay quiet (no chat message). If something changed, port every relevant improvement to /workspace/amy-digest retuned to Amy's brief (brief.md is authoritative: her interests, light ocean Nudibranchi style, Mermaid Queen, only the <BOT_INBOX_ALIAS> address, no neuroscience/psychedelic content, never mix data, site, mail or routines with Patrick's). Update docs/PROCESS.md and the brief's change log, run build/check_issue.py on the latest issue, rebuild with build/build_archive_site.py and publish with build/publish.sh using AMY_GITHUB_TOKEN only (never printed; never touch the user-state branch), confirm the site returns 200, and update upstream-sync.json. Send no email. Then tell Amy in this chat in two or three plain sentences what was ported and anything skipped, and if a routine prompt (e.g. the weekly issue) needs changing to use it, make that change or say exactly what needs changing.

(Note: the prompts say `archive/preferences.md`, but the file lives at the root as `preferences.md`.)

---

### A.5 Proposed edits from the 6 Dec 2026 sync (pending; not yet live)
Status: NOT yet applied. The process-sync run on 6 Dec 2026 had no routine-editing tool, so the main bot (or Amy/Patrick in the
routines panel) must paste these in. Until then the live prompts are the 29 Nov export in routines-verbatim.md, and every
`build/…` path in them must be read as `buildtools/…` (the box has no build/ folder any more).

#### 1. Literature Deep Dive weekly issue (id literature-deep-dive-weekly-issue): REPLACE THE WHOLE PROMPT WITH

````text
Produce this week's Literature Deep Dive issue for Amy (addressed as Mermaid Queen), covering the previous Mon–Sun. Work only in /workspace/amy-digest and keep it completely separate from Patrick's Neurodynamics Digest (/workspace/newsletter and Patrick's repo are read-only; never touch Patrick's repo, unsuffixed inbox address or routines). brief.md is the authority and docs/PROCESS.md is the procedure; also read preferences.md and check archive/items.jsonl, sent-log.md and catchup-log.jsonl so nothing already featured is repeated. All scripts live in buildtools/ (never create or use build/ or out/ folders: the box wipes them). Keep usage efficient.
1. B sweep: `python3 pipeline/fetch_candidates.py --start <Mon> --end <Sun>`, then `python3 pipeline/chatter.py --date <Sun> --top 10 --discover`.
2. A pass: targeted web search for gaps, in Amy's priority order: CV/ML for species interactions; multimodal AI and interaction networks; bioacoustics/PAM; coral reefs; behaviour classification (lower weight); transferable CV/ML; all environments equally; emerging tools; climate/human impacts and ecosystem services; restoration/NbS; big papers from the wider field.
3. Merge and dedupe (DOI, else title), open and verify every item against its real source (never invent papers, numbers or links; say when something couldn't be verified), and record found_by A/B/AB in each weekly item's arch dict.
3b. Catch-up: pick exactly 5 must-read papers from roughly the last 10 years for the final Catch-up section per brief.md and docs/PROCESS.md §11. Rotate areas (a themed week about monthly), allow at most one pre-2016 paper, run `python3 buildtools/catchup_check.py <doi or title>` until every pick prints ok, verify each, and add SINCE THEN / READING LEVEL / CODE/DATA (omit CODE/DATA if none). They aren't counted in A/B/AB.
4. Write the next issue: copy the newest issue-<nnn>/content.py (or buildtools/content_template.py) to issue-<nnn>/content.py and set NUM, D and the dates BEFORE rendering, then run `python3 buildtools/render.py issue-<nnn>/content.py` (full HTML, compact HTML under 80KB, plain text). Light ocean Nudibranchi style with the regular sections (explainer; Datasets, tools and code, which is ALWAYS included, with one "Quiet week. Nothing new verified this week." line if empty, and is the home section for new tool, code and dataset releases; critiques/nulls; policy & ocean news; conferences/training; funding), Catch-up always last. Keep the weekly part a little leaner so the compact email stays under 80KB. Add a lab corner only for the QMUL <SUPERVISOR_1>/<SUPERVISOR_2> lab or Amy's own work, and only when key. No neuroscience or psychedelic content. The only mailto is <BOT_INBOX_ALIAS>. Also set EMAIL_HIGHLIGHTS in content.py: the one-paragraph email summary of the highlights, including the Catch-up picks and key deadlines.
5. Run `python3 buildtools/check_issue.py issue-<nnn>/issue-<nnn>-compact.html issue-<nnn>/issue-<nnn>.html issue-<nnn>/issue-<nnn>.txt` and fix everything until it passes.
6. Bookkeeping in one run: `python3 buildtools/build_records.py issue-<nnn> <Monday YYYY-MM-DD> --note "<what each method supplied, notable single-method finds, items excluded and why, chatter>"` as a dry run, then again with --write (archive rows deduped, ab/<Sunday>/provenance.json, 5 catch-up-log lines, sent-log block "email NOT yet sent"). Then `python3 buildtools/email_body.py issue-<nnn>` to write issue-<nnn>/email-body.txt.
7. Publish: copy issue-<nnn>/issue-<nnn>.html to site/issues/<nnn>.html, add its line below <!-- ISSUES (newest first) --> in site/index.html, rebuild with `python3 buildtools/build_archive_site.py` and publish with `buildtools/publish.sh "Issue NNN"` (AMY_GITHUB_TOKEN from env only, never printed; never touch the user-state branch). Confirm the live issue and archive return 200 before emailing.
8. Amy asked (3 Nov 2026) for issues to be SENT AUTOMATICALLY, without a draft card. Always copy the full issue HTML into the bot's attachments/ folder as literature-deep-dive-<nnn>.html. First check the inbox's sent mail and sent-log.md so the same issue is never sent twice. Then send exactly one email from <BOT_INBOX_ALIAS> to <READER_EMAIL> only (no other recipients), not marked unsolicited, with the subject and plain-text body exactly as in issue-<nnn>/email-body.txt and that HTML attached. Then run `python3 buildtools/build_records.py --set-status <nnn> "published to the web/archive <D Mon YYYY ~HH:MM> GMT, commit <hash> (live 200 verified); email SENT <D Mon YYYY ~HH:MM> GMT from <BOT_INBOX_ALIAS> to <READER_EMAIL>"`. If the send tool isn't available or the send fails, do NOT raise a draft card: set the status to "published to the web/archive <…>; email NOT yet sent (<reason>; subject and body in issue-<nnn>/email-body.txt)". The "Literature Deep Dive send retry" routine then retries hourly 08:00–12:00 and falls back to a card only after the last try.
9. Add a dated line to the brief's change log only if the brief changed.
Then post a short note to Amy in this Grok Bot chat: issue number, live link, a one-line summary of highlights, item count, A/B/AB counts, sections left out this week and why, any earlier issue still unsent, and whether the email went out (if not, say it will retry hourly until noon); remind her to check junk if it's missing. Mention usage only if this run used about twice the baseline or more. In the first issue of each month, ask her for 2–3 essential papers for Catch-up (log any she gives in catchup-log.jsonl with known: true). If the build, check or publish fails, tell her what failed instead of sending a partial issue.
````

#### 2. Literature Deep Dive send retry (id literature-deep-dive-send-retry): in step 3 REPLACE
"with subject "Literature Deep Dive #<n>: <hook>" and the same plain-text body format as previous issues (greeting "Hi Mermaid Queen! 🐠", dates covered, browser link to issues/<nnn>.html, one-paragraph highlights, emoji section list, archive link, "Reply to this email to change the mix.", "— Nudibranchi 🐚"),"
WITH
"with the subject and plain-text body exactly as saved in issue-<nnn>/email-body.txt (if that file is missing, write it first with `python3 buildtools/email_body.py issue-<nnn>`),"
and REPLACE "Then mark it SENT in sent-log.md with the time" WITH "Then mark it SENT with `python3 buildtools/build_records.py --set-status <nnn> "<existing published text>; email SENT <D Mon YYYY ~HH:MM> GMT on retry from <BOT_INBOX_ALIAS> to <READER_EMAIL>"`".

#### 3. Literature Deep Dive email requests (id literature-deep-dive-email-requests): path fixes only
REPLACE "archive/preferences.md" WITH "preferences.md"; REPLACE "run build/build_archive_site.py and push with build/publish.sh" WITH "run buildtools/build_archive_site.py and push with buildtools/publish.sh".

#### 4. Literature Deep Dive process sync (id literature-deep-dive-process-sync): path fixes only
REPLACE "run build/check_issue.py" WITH "run buildtools/check_issue.py"; "rebuild with build/build_archive_site.py and publish with build/publish.sh" WITH "rebuild with buildtools/build_archive_site.py and publish with buildtools/publish.sh".

---

## Appendix B: minimal generic scheduler and mailer sketch

**GitHub Actions** (hosted runner; state lives in the repo or a separate private data repo):
```yaml
on:
  schedule: [{cron: "0 7 * * 1"}]        # 07:00 UTC = 07:00 GMT; use 06:00 UTC during BST
  workflow_dispatch: {}
jobs:
  weekly:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install requests
      - run: python3 pipeline/fetch_candidates.py --start "$(date -d '7 days ago' +%F)" --end "$(date -d 'yesterday' +%F)"
      # ... agent step: A pass, write content.py, render, check, archive, build site (see §5) ...
      - run: python3 send_issue.py issue-NNN      # your mailer, e.g. the sketch below
        env: {SMTP_HOST: "...", SMTP_USER: "...", SMTP_PASS: "${{ secrets.SMTP_PASS }}"}
```
**Mailer** (Python standard library):
```python
import smtplib, os, ssl
from email.message import EmailMessage
m = EmailMessage(); m["From"] = "<BOT_INBOX_ALIAS>"; m["To"] = "<READER_EMAIL>"; m["Subject"] = SUBJECT
m.set_content(BODY_TEXT)                                   # §12.2 format
m.add_attachment(open(f"issue-{nnn}/issue-{nnn}.html", "rb").read(), maintype="text", subtype="html",
                 filename=f"literature-deep-dive-{nnn}.html")
with smtplib.SMTP_SSL(os.environ["SMTP_HOST"], 465, context=ssl.create_default_context()) as s:
    s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"]); s.send_message(m)
# then append the sent-log block (§7.6)
```
Keep the gate: refuse to send unless `check_issue.py` exits 0 and the live URL returns 200, and refuse if `sent-log.md` already has `email SENT` for this issue.
