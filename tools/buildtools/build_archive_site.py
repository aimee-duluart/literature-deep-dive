#!/usr/bin/env python3
"""Incremental archive-site build for Literature Deep Dive (rebuilt 23 Nov 2026).
Keeps every existing entry of site/archive/items.json and its item page untouched; appends rows from archive/items.jsonl
that are not yet in items.json, adds derived fields (id, issue_url, relevance, modality_groups, method_groups, pub_status,
similar/similar_w, zotero, venue_clean, detail_url) and writes their item pages. Usage: python3 buildtools/build_archive_site.py"""
import json, re, os, math, html, collections
ROOT = "/workspace/amy-digest"; SITE = os.path.join(ROOT, "site"); A = os.path.join(SITE, "archive")
e = lambda s: html.escape(str(s or ""))
CORE = {"The headline act", "Multimodal AI and interaction networks", "Bioacoustics and PAM", "Coral reef ecology and conservation", "Restoration and nature-based solutions", "Lab corner"}
MID = {"Behaviour classification", "Transferable CV/ML advances", "Datasets, tools and code", "Critiques and nulls", "Emerging ecology and conservation tools", "Climate, human impacts and ecosystem services"}
def relevance(r):
    if r.get("relevance") in (1, 2, 3): return r["relevance"]
    if r.get("item_type") in ("news", "event", "funding"): return 1
    return 3 if r["section"] in CORE else 2 if r["section"] in MID else 1
METHOD_RX = {
 "Classification / recognition": r"classif|recogni|CNN|EfficientNet|BirdNET|re-?identification|deep learning|fine-grained",
 "Object detection / segmentation": r"detect|segment|YOLO|DETR",
 "Tracking / pose": r"track|pose|DeepLabCut|identity|keypoint|3D",
 "Foundation / multimodal models": r"foundation|embedding|self-supervised|DINO|CLIP|vision-language|multimodal|linear prob|few-shot|Perch|LLM|language model",
 "Datasets / benchmarks / tools": r"benchmark|dataset|R package|toolbox|package|workflow",
 "Network analysis": r"network|metaweb|food web|null model",
 "Statistical / ecological modelling": r"model(l)?ing|occupancy|Bayesian|simulation|eco-evolutionary|ordination|partitioning|calibration|statistic|multidiversity",
 "Acoustic analysis": r"acoustic|sound|TDOA|epoch folding|call|song",
 "Remote sensing / drones": r"remote sens|LiDAR|thermal|aerial|satellite|drone|ROV",
 "Molecular / eDNA": r"eDNA|metabarcod|genom|microbiome|sequenc",
 "Field monitoring / survey": r"field|survey|camera trap|monitoring|censu",
}
def pub_status(r):
    t = r.get("item_type")
    if t in ("news", "event", "funding", "software") : return ""
    if t == "preprint" or re.search(r"arXiv|bioRxiv|EcoEvoRxiv|preprint", r.get("venue") or "", re.I): return "Preprint"
    if t in ("paper", "tool") or (t == "dataset" and r.get("doi")): return "Peer reviewed"
    return ""
STOP = set("the and for with from that this into over under their than using use based new are was were its our can not but how what when who".split())
def toks(t): return [w for w in re.findall(r"[a-z0-9][a-z0-9\-]+", (t or "").lower()) if w not in STOP and len(w) > 2]
def doc(r):
    tags = r.get("methods", []) + r.get("topics", []) + r.get("realms", []) + r.get("modalities", []) + r.get("tasks", []) + r.get("taxa", [])
    return toks(r["title"] + " " + (r.get("summary") or "")) + toks(" ".join(tags)) * 2
def page(r):
    meta = []
    if r["zotero"]:
        meta.append(f'<meta name="citation_title" content="{e(r["title"])}">')
        meta += [f'<meta name="citation_author" content="{e(a)}">' for a in r.get("authors", [])]
        if r["venue_clean"]: meta.append(f'<meta name="citation_journal_title" content="{e(r["venue_clean"])}">')
        if r.get("pub_date"): meta.append(f'<meta name="citation_publication_date" content="{e(r["pub_date"].replace("-", "/"))}">')
        if r.get("doi"): meta.append(f'<meta name="citation_doi" content="{e(r["doi"])}">')
        if r.get("url"): meta.append(f'<meta name="citation_abstract_html_url" content="{e(r["url"])}">')
    tags = [*r.get("realms", []), *r.get("modality_groups", []), *r.get("tasks", []), *([r["study_type"]] if r.get("study_type") else []), *([r["pub_status"]] if r.get("pub_status") else []), *r.get("taxa", []), *r.get("methods", []), *["#" + t for t in r.get("topics", [])]]
    mline = " · ".join(x for x in [r.get("venue_clean"), r.get("pub_date"), ("doi:" + r["doi"]) if r.get("doi") else ""] if x)
    au = f'<div class="au">{e(", ".join(r["authors"]))}</div>' if r.get("authors") else ""
    cav = f'<div class="cav"><b>🧂 Caveats:</b> {e(r["caveats"])}</div>' if r.get("caveats") else ""
    notes = ""
    if r.get("catchup"):
        notes = f'<p class="note"><b>Catch-up area:</b> {e(r.get("interest_area"))}</p><p class="note"><b>Since then:</b> {e(r.get("since_then"))}</p><p class="note"><b>Reading level:</b> {e(r.get("reading_level"))}</p>' + (f'<p class="note"><b>Code / data:</b> {e(r.get("code_data"))}</p>' if r.get("code_data") else "")
    links = []
    if r.get("url"): links.append(f'<a href="{e(r["url"])}" target="_blank" rel="noopener">Open the {"paper" if r["zotero"] else "page"} →</a>')
    links.append(f'<a href="../{r["issue_url"]}">In issue #{r["issue"]} →</a>')
    head = open(os.path.join(A, "item", "004-0135.html"), encoding="utf-8").read()
    style = re.search(r'(<link rel="icon".*?<body><main>)', head, re.S).group(1)
    return ("<!doctype html>\n" + '<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow">\n'
            + f'<title>{e(r["title"])} · Literature Deep Dive Archive</title>\n' + "".join(m + "\n" for m in meta) + style + "\n"
            + f'<p class="m"><a href="../">← Back to the archive</a> · {e(r["section"])} · {e(r.get("item_type"))}</p>\n<h1>{e(r["title"])}</h1>\n{au}<div class="m">{e(mline)}</div>\n'
            + '<div class="tags" style="margin:12px 0">' + "".join(f"<span>{e(t)}</span>" for t in tags) + "</div>\n"
            + f'<p>{e(r.get("summary"))}</p>{cav}\n{notes}\n'
            + ('<div class="z">Zotero: click the Zotero button in your browser toolbar to save this item. For the PDF too, open the paper and save from there.</div>\n' if r["zotero"] else "")
            + "<p>" + " · ".join(links) + "</p>\n</main></body></html>\n")
def main():
    items = json.load(open(os.path.join(A, "items.json"), encoding="utf-8"))
    have = {(x["issue"], x["title"]) for x in items}
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "archive/items.jsonl"), encoding="utf-8") if l.strip()]
    new = [r for r in rows if (r["issue"], r["title"]) not in have]
    anchors = {}
    for r in new:
        if r["issue"] not in anchors:
            s = open(os.path.join(SITE, "issues", r["issue"] + ".html"), encoding="utf-8").read()
            anchors[r["issue"]] = dict((b, a) for a, b in re.findall(r'id="(s\d+)" data-section="([^"]+)"', s))
    n0 = len(items)
    for i, r in enumerate(new):
        r["issue_url"] = f'../issues/{r["issue"]}.html#{anchors[r["issue"]].get(r["section"], "contents")}'
        r["relevance"] = relevance(r); r["id"] = f'{r["issue"]}-{n0 + i:04d}'
        r["modality_groups"] = list(r.get("modalities", []))
        txt = " ".join(r.get("methods", []) + r.get("topics", []))
        r["method_groups"] = [g for g, rx in METHOD_RX.items() if re.search(rx, txt, re.I)]
        r["pub_status"] = pub_status(r)
        r["zotero"] = r.get("item_type") in ("paper", "preprint", "tool") or (r.get("item_type") == "dataset" and bool(r.get("doi")))
        r["venue_clean"] = re.sub(r"\s*\((preprint|journal|paper)\)\s*$", "", r.get("venue") or "", flags=re.I).strip()
        r["detail_url"] = f'item/{r["id"]}.html'
    allr = items + new
    docs = {r["id"]: collections.Counter(doc(r)) for r in allr}
    df = collections.Counter(w for c in docs.values() for w in c); N = len(allr)
    vec = {k: {w: (1 + math.log(n)) * math.log(1 + N / df[w]) for w, n in c.items()} for k, c in docs.items()}
    norm = {k: math.sqrt(sum(x * x for x in v.values())) or 1 for k, v in vec.items()}
    for r in new:
        v = vec[r["id"]]
        sc = sorted(((sum(v[w] * o.get(w, 0) for w in v) / (norm[r["id"]] * norm[k]), k) for k, o in vec.items() if k != r["id"]), reverse=True)[:6]
        r["similar"] = [k for s, k in sc if s > 0]; r["similar_w"] = [round(s, 3) for s, k in sc if s > 0]
        open(os.path.join(A, "item", r["id"] + ".html"), "w", encoding="utf-8").write(page(r))
    json.dump(allr, open(os.path.join(A, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"items.json: {n0} kept + {len(new)} new = {len(allr)}; item pages written: {len(new)}")
if __name__ == "__main__": main()
