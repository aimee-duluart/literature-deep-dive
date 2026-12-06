#!/usr/bin/env python3
"""Render a Literature Deep Dive issue (full HTML, compact email HTML, plain text) from issue-<nnn>/content.py.
Rebuilt 23 Nov 2026 from Amy's own Issue 004 outputs (light ocean style); reproduces issue-004 output.
Usage: python3 buildtools/render.py issue-005/content.py   (writes OUT_FULL, OUT_COMPACT, OUT_TXT from the content module)"""
import sys, os, re, html, textwrap, importlib.util
sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
from house_style import *
from section_icons import icon

F = FONT
def pill(text, bg, fg): return f'<span style="display:inline-block;background-color:{bg};color:{fg};border-radius:999px;padding:3px 10px;margin:0 4px 4px 0;font-family:{F};font-size:11px;line-height:16px;font-weight:bold;letter-spacing:1px;">{text}</span>'
def links(s, color=LINK): return re.sub(r"\[\[(.+?)\|(.+?)\]\]", lambda m: f'<a href="{m.group(2)}" style="color:{color}">{m.group(1)}</a>', s)
def tbl(bg, border, radius, extra=""): return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{bg}" style="background-color:{bg};border:1px solid {border};border-radius:{radius}px;border-collapse:separate;{extra}">'
TP = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
def P(text, size=15, lh=23, color=INK, margin="0 0 12px", extra=""): return f'<p style="margin:{margin};font-family:{F};font-size:{size}px;line-height:{lh}px;color:{color};{extra}">{text}</p>'
def tagpills(tags, c, t): return "".join(pill(name, *STATUS_PILLS[name]) if name in STATUS_PILLS else pill(name, t, c) for name, _ in tags)

def main_item(it, c, t):
    L = []
    head = '<tr><td style="padding:0 0 16px;">' + tbl("#ffffff", CARD_BORDER, 16) + '<tr><td style="padding:18px;">'
    if it.get("tags"): head += f'<div style="padding-bottom:4px">{tagpills(it["tags"], c, t)}</div>'
    head += f'<h3 style="margin:6px 0 6px;font-family:{F};font-size:19px;line-height:25px;color:{c};font-weight:bold;">{it["head"]}</h3>'
    L.append(head)
    if it.get("byline"): L.append(P(it["byline"], 13, 19, MUTED))
    for b in it.get("body", []): L.append(P(links(b)))
    if it.get("caveats"): L.append(P("<i>🧂 Caveats:</i> " + links(it["caveats"]), 14, 21))
    if it.get("why"):
        L.append(tbl("#f1ecff", "#ddd2fb", 12) + f'<tr><td style="padding:12px;"><div style="font-family:{F};font-size:14px;line-height:21px;color:{INK};"><b style="color:{c}">✨ Why it matters for you:</b> {links(it["why"])}</div></td></tr>')
        L.append("</table>")
    for k, v in it.get("extra", []): L.append(P(f'<b style="color:{c};font-size:11px;letter-spacing:1px">{k}</b>&nbsp; ' + links(v), 14, 21, margin="10px 0 0"))
    if it.get("ref"): L.append(P("📎 " + " · ".join(f'<a href="{u}" style="color:{LINK}">{x}</a>' for x, u in it["ref"]), 13, 19, MUTED, margin="12px 0 0"))
    L += ["</td></tr>", "</table>", "</td></tr>"]
    return L

def bullet(it, c): return f'<tr><td width="18" valign="top" style="padding:0 0 12px;color:{c};font-size:15px;line-height:23px">&bull;</td><td valign="top" style="padding:0 0 12px;font-family:{F};font-size:15px;line-height:23px;color:{INK};"><b>{it["label"]}</b> {links(it["text"])}</td></tr>'
def short_group(items, c):
    L = ['<tr><td style="padding:0 0 16px;">' + tbl("#ffffff", CARD_BORDER, 16) + '<tr><td style="padding:16px;">' + TP + bullet(items[0], c)]
    L += [bullet(x, c) for x in items[1:]]
    return L + ["</table>", "</td></tr>", "</table>", "</td></tr>"]

def explainer_pills(it, c, t): return pill("EXPLAINER", "#fff0b8", "#6f5300") + pill(it["label"], t, c)
def explainer(it, c, t):
    L = ['<tr><td style="padding:0 0 16px;">' + tbl("#fff7e6", "#f1dfb5", 16) + '<tr><td style="padding:18px;">' + explainer_pills(it, c, t) + '<div style="height:8px;line-height:8px;font-size:0">&nbsp;</div>' + P(links(it["paras"][0]))]
    L += [P(links(p)) for p in it["paras"][1:]]
    return L + ["</td></tr>", "</table>", "</td></tr>"]
def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"\[\[(.+?)\|(.+?)\]\]", r"\1", s)))
def explainer_compact(it, c, t, sid, view):
    first = strip(it["paras"][0]); sents = re.split(r"(?<=[.!?])\s+", first)
    teaser = html.escape(" ".join(sents[:2]), quote=False)
    return ['<tr><td style="padding:0 0 16px;">' + tbl("#fff7e6", "#f1dfb5", 16) + '<tr><td style="padding:18px;">' + explainer_pills(it, c, t) + P(f'{teaser} … <a href="{view}#{sid}" style="color:{LINK}">Read the full explainer in the web issue</a>.', margin="8px 0 0") + "</td></tr></table></td></tr>"]
def catchup_compact(items, view):
    parts = [f'Summaries, why-it-matters, SINCE THEN, reading level and code/data are in the <a href="{view}#catchup" style="color:{LINK}">web issue</a>.']
    for it in items:
        rl = dict(it.get("extra", [])).get("READING LEVEL", "")
        parts.append(f'&bull; <a href="{it["ref"][0][1]}" style="color:{LINK}"><b>{it["head"]}</b></a> {it.get("byline","")}' + (f" <i>({rl})</i>" if rl else ""))
    return ['<tr><td style="padding:0 0 16px;">' + tbl("#ffffff", CARD_BORDER, 16) + '<tr><td style="padding:16px;">' + P("<br><br>".join(parts), 14, 21, margin="0") + "</td></tr></table></td></tr>"]

def section_head(i, s):
    e, c, t = icon(s["title"]); sid = f"s{i:02d}"
    extra = '<a name="catchup" id="catchup"></a>' if s["title"] == "Catch-up" else ""
    return [f'<tr><td id="{sid}" data-section="{s["title"]}" style="padding:4px 0 14px;"><a name="{sid}"></a>{extra}' + tbl(t, t, 14) + f'<tr><td style="padding:14px;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td valign="middle" style="padding:0 12px 0 0;font-size:28px;line-height:34px;">{e}</td><td valign="middle"><div style="font-family:{F};font-size:22px;line-height:27px;color:{c};font-weight:bold;">{s["title"]}</div><div style="font-family:{F};font-size:14px;line-height:20px;color:{MUTED};">{s.get("sub","")}</div></td></tr>',
            "</table>", "</td></tr>", "</table>", "</td></tr>"]

def build_html(C, compact=False):
    L = ["<!DOCTYPE html>",
         f'<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting"><meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"><title>{html.escape(C.SUBJECT, quote=False)}</title></head>',
         f'<body bgcolor="{PAGE}" style="margin:0;padding:0;background-color:{PAGE};"><div style="display:none;max-height:0;overflow:hidden;mso-hide:all">{html.escape(C.PREHEADER, quote=False)}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAGE}" style="background-color:{PAGE};"><tr><td align="center" style="padding:18px 8px;"><table role="presentation" width="680" cellpadding="0" cellspacing="0" border="0" style="width:680px;max-width:100%;"><tr><td align="right" style="padding:0 6px 10px;font-family:{F};font-size:12px;line-height:16px;color:{MUTED};">{C.TOPRIGHT} &middot; <a href="{C.VIEW_URL}" style="color:{LINK}">View in browser</a></td></tr>',
         f'<tr><td>' + tbl(SHELL, CARD_BORDER, 26) + '<tr><td style="padding:16px 16px 20px;">' + TP + '<tr><td style="padding:0 0 16px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#0d7383" style="background-color:#0d7383;background-image:linear-gradient(135deg,#0d7383 0%,#26679e 55%,#6a4fae 100%);border-radius:22px;border-collapse:separate;"><tr><td align="center" style="padding:28px 22px 24px;">' + f'<div style="font-family:{F};font-size:12px;line-height:18px;color:#ffffff;font-weight:bold;letter-spacing:3px;">{C.KICKER}</div><h1 style="margin:8px 0 6px;font-family:{F};font-size:40px;line-height:46px;color:#ffffff;font-weight:bold;">{C.TITLE} 🪸</h1>',
         f'<div style="font-family:{F};font-size:16px;line-height:23px;color:#ffffff;">{html.escape(C.TAGLINE, quote=False)}</div><div style="padding-top:12px;"><div style="font-size:18px;line-height:25px;letter-spacing:4px;">{EMOJI_ROW}</div></div></td></tr>',
         "</table>", "</td></tr>",
         '<tr><td style="padding:0 0 22px;">' + tbl("#ffffff", CARD_BORDER, 18) + '<tr><td style="padding:20px;">' + P(C.GREETING, 17, 25, extra="font-weight:bold;")]
    L += [P(x, 16, 24) for x in C.INTRO]
    L.append('<p style="margin:4px 0 14px;">' + " &nbsp;".join(pill(k, *STATUS_PILLS[k]) + f'<span style="font-family:{F};font-size:12px;line-height:18px;color:{MUTED};">= {v}</span>' for k, v in C.KEY_PILLS) + "</p>")
    toc = []
    for i, s in enumerate(C.SECTIONS, 1):
        e, c, t = icon(s["title"])
        toc.append(f'<tr><td style="padding:3px 0;font-family:{F};font-size:14px;line-height:21px;color:{INK};"><a href="#s{i:02d}" style="color:{c};text-decoration:none;font-weight:bold">{e}&nbsp; {s["title"]}</a></td></tr>')
    L.append(tbl(SHELL, CARD_BORDER, 14) + f'<tr><td style="padding:14px;"><a name="contents"></a><div id="contents" style="font-family:{F};font-size:13px;line-height:18px;color:{PINK};font-weight:bold;letter-spacing:2px;padding-bottom:6px;">IN THIS ISSUE</div>' + TP + toc[0])
    L += toc[1:] + ["</table>", "</td></tr>", "</table>", "</td></tr>", "</table>", "</td></tr>"]
    for i, s in enumerate(C.SECTIONS, 1):
        e, c, t = icon(s["title"]); L += section_head(i, s)
        items = s["items"]
        if compact and s["title"] == "Catch-up": L += catchup_compact(items, C.VIEW_URL)
        else:
            j = 0
            while j < len(items):
                it = items[j]; k = it["kind"]
                if k == "short":
                    g = [it]
                    while j + 1 < len(items) and items[j + 1]["kind"] == "short": j += 1; g.append(items[j])
                    L += short_group(g, c)
                elif k == "explainer": L += explainer_compact(it, c, t, f"s{i:02d}", C.VIEW_URL) if compact else explainer(it, c, t)
                else: L += main_item(it, c, t)
                j += 1
        L.append(f'<tr><td align="right" style="padding:0 0 22px;font-family:{F};font-size:12px"><a href="#contents" style="color:{LINK};text-decoration:none">↑ back to contents</a></td></tr>')
    L.append('<tr><td style="padding:0 0 16px;">' + tbl("#fdeef3", "#f6d2de", 18) + f'<tr><td style="padding:20px;"><h2 style="margin:0 0 10px;font-family:{F};font-size:22px;line-height:28px;color:{PINK};font-weight:bold;">{C.SIGNOFF_TITLE}</h2>')
    L += [P(x) for x in C.SIGNOFF] + ["</td></tr>", "</table>", "</td></tr>"]
    L.append(f'<tr><td align="center" style="padding:4px 0 10px;"><div style="font-size:16px;line-height:22px;letter-spacing:4px;">{EMOJI_ROW}</div></td></tr>')
    L.append(f'<tr><td style="padding:0 8px 8px;font-family:{F};font-size:12px;line-height:18px;color:{MUTED};">{html.escape(C.DISCLAIMER)}</td></tr>')
    L.append(f'<tr><td align="center" style="padding:4px 8px 4px;font-family:{F};font-size:12px;line-height:18px;color:{MUTED};">{C.IMPRINT}</td></tr>')
    L += ["</table>", "</td></tr>", "</table>", "</td></tr>", "</table>", "</td></tr>", "</table>", "</body></html>", ""]
    return "".join(L) + "\n" if compact else "\n".join(L)

W = 78
def wrap(s): return textwrap.fill(strip(s), W)
def build_txt(C):
    T = [f"Subject: {C.SUBJECT}", "", EMOJI_ROW, f"{C.TITLE.upper()} · {C.KICKER}", C.TAGLINE, EMOJI_ROW, "", C.GREETING, ""]
    for x in C.INTRO: T += [wrap(x), ""]
    T += ["Key: " + " · ".join(f"{k} = {v}" for k, v in C.KEY_PILLS), "", "IN THIS ISSUE"]
    T += [f"  {icon(s['title'])[0]}  {s['title']}" for s in C.SECTIONS] + [""]
    bar = "~" * 60
    for s in C.SECTIONS:
        e = icon(s["title"])[0]
        T += [bar, f"{e}  {s['title'].upper()}" + (f"  ({strip(s['sub'])})" if s.get("sub") else ""), bar, ""]
        for it in s["items"]:
            k = it["kind"]
            if k == "short": T += [textwrap.fill("* " + strip(it["label"]) + " " + strip(it["text"]), W), ""]
            elif k == "explainer":
                T.append(f"[EXPLAINER] [{strip(it['label'])}]")
                for p in it["paras"]: T += [wrap(p), ""]
            else:
                if it.get("tags"): T.append(" ".join(f"[{strip(n)}]" for n, _ in it["tags"]))
                T += [wrap(it["head"]), ""]
                if it.get("byline"): T += [strip(it["byline"]), ""]
                for b in it.get("body", []): T += [wrap(b), ""]
                if it.get("caveats"): T += [wrap("Caveats: " + it["caveats"]), ""]
                if it.get("why"): T += [wrap("Why it matters for you: " + it["why"]), ""]
                for kk, v in it.get("extra", []): T += [wrap(kk.title() + ": " + v), ""]
                if it.get("ref"): T += ["Links: " + " · ".join(f"{strip(x)} <{u}>" for x, u in it["ref"]), ""]
    T += [bar, strip(C.SIGNOFF_TITLE).upper(), ""]
    for x in C.SIGNOFF: T += [wrap(x), ""]
    T += [bar, wrap(C.DISCLAIMER), "", strip(C.IMPRINT)]
    return "\n".join(T)

def load(path):
    spec = importlib.util.spec_from_file_location("content", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
if __name__ == "__main__":
    C = load(sys.argv[1])
    # Overwrite guard (6 Dec 2026, from upstream's /tmp template-path fix): never write into another issue's folder.
    for out in (C.OUT_FULL, C.OUT_COMPACT, C.OUT_TXT):
        m = re.search(r"/issue-(\d{3}|NNN)/", out)
        if m and m.group(1) != str(C.NUM):
            sys.exit(f"refusing to write {out}: NUM is {C.NUM!r} but the path is issue-{m.group(1)}/ (fix D / OUT_* first)")
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    for out, txt in ((C.OUT_FULL, build_html(C)), (C.OUT_COMPACT, build_html(C, compact=True)), (C.OUT_TXT, build_txt(C))):
        open(out, "w", encoding="utf-8").write(txt); print(f"{out}: {len(txt.encode('utf-8'))/1024:.1f} KB")
