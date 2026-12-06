#!/usr/bin/env python3
"""Archive rows (+ catch-up log lines) for an issue, from issue-<nnn>/content.py and issue-<nnn>/research/meta.json.
Rebuilt 23 Nov 2026 to match the Issue 004 row schema. Usage: python3 buildtools/archive_items.py issue-005 2026-11-23 [--write]
Since 6 Dec 2026 the weekly run uses build_records.py (archive rows + provenance + catch-up log + sent-log in one idempotent run),
which calls main() here with write=False. --write still works and now skips rows already present (DOI, else title)."""
import sys, os, re, json, html, importlib.util
sys.dont_write_bytecode = True  # never leave __pycache__ in issue folders
ROOT = "/workspace/amy-digest"
def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"\[\[(.+?)\|(.+?)\]\]", r"\1", s or ""))).strip()
def sents(s, n=2): p = re.split(r"(?<=[.!?])\s+", strip(s)); return " ".join(p[:n])
def first_link(it):
    urls = [u for _, u in it.get("ref", [])] + re.findall(r"\[\[.+?\|(.+?)\]\]", it.get("text", ""))
    return urls[0] if urls else None
def doi_of(url):
    m = re.match(r"https?://(?:dx\.)?doi\.org/(.+)", url or ""); return m.group(1).lower() if m else None
def main(folder, date, write):
    num = folder.split("-")[1]
    spec = importlib.util.spec_from_file_location("c", os.path.join(ROOT, folder, "content.py")); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
    mp = os.path.join(ROOT, folder, "research", "meta.json"); meta = json.load(open(mp)) if os.path.exists(mp) else {}
    meta = {k.lower(): v for k, v in meta.items()}
    rows, clog = [], []
    for s in C.SECTIONS:
        for it in s["items"]:
            if it["kind"] == "explainer": continue
            a = dict(it.get("arch", {})); url = first_link(it); doi = doi_of(url); m = meta.get(doi or "", {})
            cu = s["title"] == "Catch-up"
            itype = a.pop("item_type", None) or ("preprint" if any(t == "PREPRINT" for t, _ in it.get("tags", [])) else "paper")
            pub = a.pop("pub_date", None) or (m.get("online") or m.get("posted") or m.get("created") or m.get("print") or "")
            pub = "-".join(x.zfill(2) if i else x for i, x in enumerate(pub.split("-"))) if pub else ""
            title = a.pop("title", None) or (re.sub(r"\s+", " ", strip(m["title"])) if m.get("title") else strip(it.get("head") or it.get("label")))
            r = dict(issue=num, issue_date=date, section=s["title"], title=title,
                     digest_headline=strip(it.get("head") or it.get("label")).rstrip("."),
                     authors=a.pop("authors", None) or m.get("authors") or [], venue=a.pop("venue", None) or html.unescape(m.get("venue") or ""),
                     pub_date=pub, doi=doi, url=url, item_type=itype, modality="none", populations=[],
                     methods=a.pop("methods", []), topics=a.pop("topics", []),
                     summary=strip(it["body"][0]) if cu else (sents(it["body"][0]) if it.get("body") else sents(it.get("text", ""))),
                     caveats=strip(it.get("caveats")) or None, verified=True, source="newsletter", notes="")
            if itype in ("news", "event", "funding"): r["authors"] = []; r["venue"] = r["venue"] or ""
            if cu:
                ex = dict(it.get("extra", []))
                def xl(v): return re.sub(r"\[\[(.+?)\|(.+?)\]\]", r"\1 (\2)", strip_keep(v))
                r.update(catchup=True, since_then=xl(ex.get("SINCE THEN", "")), reading_level=ex.get("READING LEVEL", ""))
                if ex.get("CODE/DATA"): r["code_data"] = xl(ex["CODE/DATA"])
                r["interest_area"] = a.pop("interest_area", "")
                yr = next((int(t) for t, _ in it.get("tags", []) if re.fullmatch(r"(19|20)\d\d", t)), None)
                clog.append(dict(date=date, doi=doi, title=title, year=yr, interest_area=r["interest_area"], issue=num))
            r.update(a)
            rows.append(r)
    if write:  # 6 Dec 2026: dedupe by DOI, else title, so an accidental second --write adds nothing (prefer build_records.py)
        def fresh(path, rs):
            ex = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()] if os.path.exists(path) else []
            dois = {(e.get("doi") or "").lower() for e in ex if e.get("doi")}; tl = {re.sub(r"\s+", " ", (e.get("title") or "").strip().lower()) for e in ex}
            return [r for r in rs if not ((r.get("doi") and r["doi"].lower() in dois) or re.sub(r"\s+", " ", (r.get("title") or "").strip().lower()) in tl)]
        with open(os.path.join(ROOT, "archive/items.jsonl"), "a", encoding="utf-8") as f:
            for r in fresh(os.path.join(ROOT, "archive/items.jsonl"), rows): f.write(json.dumps(r, ensure_ascii=False) + "\n")
        with open(os.path.join(ROOT, "catchup-log.jsonl"), "a", encoding="utf-8") as f:
            for r in fresh(os.path.join(ROOT, "catchup-log.jsonl"), clog): f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return rows, clog
def strip_keep(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
if __name__ == "__main__":
    rows, clog = main(sys.argv[1], sys.argv[2], "--write" in sys.argv)
    for r in rows: print(r["section"][:22], "|", r.get("found_by"), "|", r["pub_date"], "|", r["title"][:70], "|", r["doi"] or r["url"])
    print(len(rows), "rows;", len(clog), "catch-up lines", "(written)" if "--write" in sys.argv else "(dry run)")
