#!/usr/bin/env python3
"""Per-issue bookkeeping for Literature Deep Dive in ONE safe run (ported 6 Dec 2026 from the Neurodynamics Digest's
build_records_template.py, upstream commit a6ebcdc, adapted to Amy's pipeline and made re-runnable).

It reads issue-<nnn>/content.py (+ research/meta.json) through archive_items.py, then:
  1. appends archive rows to archive/items.jsonl (dedupe by DOI, else lower-cased title; append only)
  2. writes ab/<Sunday>/provenance.json in the canonical shape (weekly items only, found_by A/B/AB,
     Catch-up counted in counts.catchup); an existing file is kept unless --force-provenance
  3. appends one line per Catch-up paper to catchup-log.jsonl (skips DOIs/titles already logged)
  4. appends the issue block to sent-log.md with STATUS "...; email NOT yet sent" (skipped if a block for this
     issue already exists). Amy's issues are sent AUTOMATICALLY (no draft card): after the send succeeds, run
     --set-status to change the header to SENT. The retry routine reads this header.

Every step is idempotent, so a second run adds nothing twice. Always do a dry run first.
Usage:
  python3 buildtools/build_records.py issue-007 2026-12-07 --note "B supplied ...; A added ..."            # dry run
  python3 buildtools/build_records.py issue-007 2026-12-07 --note-file ab/2026-12-06/note.txt --write
  python3 buildtools/build_records.py --set-status 007 "published to the web/archive 7 Dec 2026 ~07:12 GMT, commit abc1234 (live 200 verified); email SENT 7 Dec 2026 ~07:15 GMT from <BOT_INBOX_ALIAS> to <READER_EMAIL>"
The issue date is the Monday the issue goes out; the coverage is the Monday-Sunday before it; ab/ uses that Sunday.
"""
import sys, os, re, json, datetime, argparse
from collections import Counter
sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
from config import ROOT, view_url
import archive_items

def norm_title(t): return re.sub(r"\s+", " ", (t or "").strip().lower())
def load_jsonl(p):
    if not os.path.exists(p): return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

def dedupe(rows, existing):
    dois = {(e.get("doi") or "").lower() for e in existing if e.get("doi")}
    titles = {norm_title(e.get("title")) for e in existing}
    new, skipped = [], []
    for r in rows:
        if (r.get("doi") and r["doi"].lower() in dois) or norm_title(r.get("title")) in titles:
            skipped.append(r); continue
        new.append(r); titles.add(norm_title(r.get("title")))
        if r.get("doi"): dois.add(r["doi"].lower())
    return new, skipped

def fmt_day(d): return f"{d.day} {d.strftime('%b %Y')}"

def set_status(num, text):
    p = os.path.join(ROOT, "sent-log.md"); s = open(p, encoding="utf-8").read()
    rx = re.compile(rf"^(## Issue {num} · [^·\n]+ · STATUS: ).*$", re.M)
    if not rx.search(s): sys.exit(f"no '## Issue {num} · … · STATUS:' header in sent-log.md")
    s = rx.sub(lambda m: m.group(1) + text, s, count=1)
    open(p, "w", encoding="utf-8").write(s); print(f"sent-log: Issue {num} STATUS updated")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?"); ap.add_argument("date", nargs="?", help="issue date (the Monday), YYYY-MM-DD")
    ap.add_argument("--note", default=""); ap.add_argument("--note-file")
    ap.add_argument("--write", action="store_true"); ap.add_argument("--force-provenance", action="store_true")
    ap.add_argument("--set-status", nargs=2, metavar=("NNN", "TEXT"))
    a = ap.parse_args()
    if a.set_status: return set_status(*a.set_status)
    if not (a.folder and a.date): ap.error("folder and date are required")
    num = a.folder.rstrip("/").split("-")[1]
    d = datetime.date.fromisoformat(a.date); sun = d - datetime.timedelta(days=1); mon = sun - datetime.timedelta(days=6)
    coverage = f"{mon.isoformat()} to {sun.isoformat()}"
    note = open(a.note_file, encoding="utf-8").read().strip() if a.note_file else a.note
    rows, _ = archive_items.main(a.folder, a.date, False)
    weekly = [r for r in rows if not r.get("catchup")]; cu = [r for r in rows if r.get("catchup")]
    problems = []
    nofb = [r["title"][:60] for r in weekly if r.get("found_by") not in ("A", "B", "AB")]
    if nofb: problems.append(f"{len(nofb)} weekly row(s) without found_by A/B/AB: " + "; ".join(nofb[:5]))
    if len(cu) != 5: problems.append(f"Catch-up has {len(cu)} rows (expected 5)")
    if not note: problems.append("no --note / --note-file for provenance (what each method supplied, exclusions, chatter)")

    # 1. archive rows
    items_p = os.path.join(ROOT, "archive/items.jsonl")
    new, skipped = dedupe(rows, load_jsonl(items_p))
    for r in skipped: print("archive: skip duplicate:", r["title"][:70])
    print(f"archive rows: {len(new)} new, {len(skipped)} already present")
    # 2. provenance (canonical shape)
    cnt = Counter(r.get("found_by") for r in weekly)
    prov = dict(issue=num, issue_date=a.date, coverage=coverage,
                counts={"total_weekly": len(weekly), "A_only": cnt.get("A", 0), "B_only": cnt.get("B", 0), "both": cnt.get("AB", 0), "catchup": len(cu)},
                note=note, items=[dict(section=r["section"], title=r["title"], doi=r.get("doi"), url=r.get("url"), found_by=r.get("found_by")) for r in weekly])
    prov_p = os.path.join(ROOT, "ab", sun.isoformat(), "provenance.json")
    prov_write = a.force_provenance or not os.path.exists(prov_p)
    print(f"provenance: {prov['counts']} -> {os.path.relpath(prov_p, ROOT)}" + ("" if prov_write else " (exists; kept, use --force-provenance to replace)"))
    # 3. catch-up log
    clog_p = os.path.join(ROOT, "catchup-log.jsonl")
    cnew, cskip = dedupe(cu, load_jsonl(clog_p))
    clines = []
    for r in cnew:
        yr = int(r["pub_date"][:4]) if re.match(r"\d{4}", r.get("pub_date") or "") else None
        clines.append(dict(date=a.date, doi=r.get("doi"), title=r["title"], year=yr, interest_area=r.get("interest_area", ""), issue=num))
    print(f"catchup-log: {len(clines)} new, {len(cskip)} already logged")
    # 4. sent-log block
    sl_p = os.path.join(ROOT, "sent-log.md"); sl = open(sl_p, encoding="utf-8").read() if os.path.exists(sl_p) else ""
    has_block = re.search(rf"^## Issue {num} · ", sl, re.M) is not None
    block = [f"\n## Issue {num} · {fmt_day(d)} · STATUS: built {fmt_day(d)}; web {view_url(num)} (publish pending); email NOT yet sent"]
    block += [f"- [{num}|{r.get('found_by') or '?'}] {r['title']} — {r.get('url') or ''} — {a.date}" for r in weekly]
    block += [f"- [{num}|CU] {r['title']} — {r.get('url') or ''} — {a.date}" for r in cu]
    print("sent-log: block for this issue already present (kept)" if has_block else f"sent-log: block with {len(block) - 1} lines to append")
    for p in problems: print("WARNING:", p)
    if not a.write:
        print("\n(dry run: nothing written; add --write)"); 
        if not has_block: print("\n".join(block))
        return
    if problems and "--allow-warnings" not in sys.argv:
        sys.exit("fix the warnings above (or pass --allow-warnings) before --write")
    with open(items_p, "a", encoding="utf-8") as f:
        for r in new: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    if prov_write:
        os.makedirs(os.path.dirname(prov_p), exist_ok=True)
        json.dump(prov, open(prov_p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(clog_p, "a", encoding="utf-8") as f:
        for c in clines: f.write(json.dumps(c, ensure_ascii=False) + "\n")
    if not has_block:
        with open(sl_p, "a", encoding="utf-8") as f: f.write("\n".join(block) + "\n")
    print("written.")

if __name__ == "__main__":
    main()
