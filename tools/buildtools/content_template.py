# -*- coding: utf-8 -*-
# Literature Deep Dive content TEMPLATE (6 Dec 2026, ported from upstream content_template.py, commit a6ebcdc).
# The output paths point at /tmp ON PURPOSE: render.py writes to the absolute OUT_* paths, so testing this template can
# never overwrite a real issue. For a real issue copy the newest issue-<nnn>/content.py (or this file) to
# issue-<nnn>/content.py and set NUM, D and the dates; render.py refuses to write into a folder whose number differs from NUM.
# Test:  python3 buildtools/render.py buildtools/content_template.py && python3 buildtools/check_issue.py /tmp/ldd-template-test/*
# Links: [[text|url]]; write &amp; for a literal ampersand in HTML strings. Section titles must match buildtools/section_icons.py.
import sys; sys.path.insert(1, '/workspace/amy-digest/buildtools')
from config import view_url
from house_style import signoff_lines
NUM = "NNN"
SUBJECT = "Literature Deep Dive #<n>: <two or three highlights>"
TITLE = "Literature Deep Dive"
KICKER = "ISSUE NNN · <D MON YYYY>"
GREETING = "Hi Mermaid Queen! 🐠"
TAGLINE = "your weekly dip into reef science, interactions & AI 🐚💗"
VIEW_URL = view_url(NUM)
TOPRIGHT = "Issue NNN · <D>–<D Mon>"
PREHEADER = "One-sentence inbox preview of the week's highlights."
D = "/tmp/ldd-template-test/"          # real issue: "/workspace/amy-digest/issue-<nnn>/"
OUT_COMPACT = D + "issue-NNN-compact.html"
OUT_FULL = D + "issue-NNN.html"
OUT_TXT = D + "issue-NNN.txt"

INTRO = [
 "Issue <n> covers <Mon D>–<Sun D Mon YYYY>. Every item was checked against its DOI, preprint server or organiser page, and I've said where I could only read the abstract.",
 "The theme, more or less: <b><theme></b>. <One short paragraph tying the week's picks together; a touch of sass now and then.>",
]
KEY_PILLS = [("PREPRINT", "not peer reviewed"), ("PEER REVIEWED", "journal published"), ("ICYMI", "older than this week")]
QUIET = dict(kind="short", label="Quiet week.", text="Nothing new verified this week.")
EXAMPLE_MAIN = dict(kind="main", tags=[("PEER REVIEWED",1),("METHODS / TOOL",0)],
  head="<Headline in plain words>", byline="<First, Second … Last (N authors)> · <Venue> · online <D Mon YYYY>",
  body=["<What they did, with numbers.>", "<What they found.>"],
  caveats="<Honest caveats; say if only the abstract was read.>",
  why="<Why it matters for you: tie it to species-interaction CV/ML, reef video or soundscapes.>",
  arch=dict(realms=["Coral reef"], modalities=["Video / imagery"], tasks=["Interaction classification"], study_type="Methods / tool", taxa=["Fish"], methods=["<method>"], topics=["<topic>"], relevance=3, found_by="B"),
  ref=[("doi:10.xxxx/xxxxx","https://doi.org/10.xxxx/xxxxx")])
EXAMPLE_TOOL = dict(kind="short", tags=[("PEER REVIEWED",1),("DATASET / BENCHMARK",0)],
  arch=dict(item_type="dataset", realms=["Marine"], modalities=["Video / imagery"], tasks=["Detection"], study_type="Dataset", methods=["<method>"], topics=["<topic>"], found_by="AB"),
  label="<Tool or dataset: what it is> (<Venue>, <D Mon>).", text="<What it contains or does, licence, where the code/data live.> [[link|https://example.org]]")
EXAMPLE_CATCHUP = dict(kind="main", tags=[("PEER REVIEWED",1),("<YYYY>",0),("<AREA TAG>",0)],
  head="<Paper title>", byline="<Authors> · <Venue> · <YYYY>",
  body=["<What it found.>", "Why it mattered: <one or two sentences>."],
  caveats="<Caveats.>", why="<Why it matters for you.>",
  extra=[("SINCE THEN","<One verified line on what came next.> [[doi:10.xxxx/yyyyy|https://doi.org/10.xxxx/yyyyy]]"),
         ("READING LEVEL","Read the methods"),
         ("CODE/DATA","<only if public code/data exist; otherwise delete this row>")],
  arch=dict(interest_area="<Rotation area>", realms=["Marine"], study_type="Methods / tool", methods=["<method>"], topics=["<topic>"]),
  ref=[("<Venue>, <YYYY> · doi:10.xxxx/zzzzz","https://doi.org/10.xxxx/zzzzz")])

SECTIONS = [
 dict(title="The headline act", sub="", items=[EXAMPLE_MAIN]),
 dict(title="Multimodal AI and interaction networks", sub="", items=[]),
 dict(title="Bioacoustics and PAM", sub="", items=[]),
 dict(title="Coral reef ecology and conservation", sub="", items=[]),
 dict(title="Behaviour classification", sub="", items=[]),
 dict(title="Transferable CV/ML advances", sub="", items=[]),
 dict(title="Emerging ecology and conservation tools", sub="", items=[]),     # studies applying/evaluating tools; new releases go to Datasets, tools and code
 dict(title="Climate, human impacts and ecosystem services", sub="", items=[]),
 dict(title="Restoration and nature-based solutions", sub="", items=[]),
 dict(title="Wider field: big papers", sub="", items=[]),
 dict(title="Lab corner", sub="", items=[]),                                   # only when the QMUL lab or Amy publishes something key
 dict(title="Weekly ML/CV explainer", sub="<technique>", items=[dict(kind="explainer", label="ML/CV 101 · <TECHNIQUE>", paras=["<b>The idea.</b> …", "<b>Watch for:</b> …"])]),
 dict(title="Datasets, tools and code", sub="", items=[EXAMPLE_TOOL]),        # ALWAYS included (6 Dec 2026): use [QUIET] on a quiet week; new tool/code/dataset releases live HERE
 dict(title="Critiques and nulls", sub="", items=[]),
 dict(title="Policy and ocean news", sub="short pointers", items=[]),
 dict(title="Conferences, workshops, events and training", sub="dates as published", items=[QUIET]),
 dict(title="Funding radar", sub="for a QMUL 2nd-year PhD", items=[QUIET]),
 dict(title="Catch-up", sub="five must-reads you may have missed 🧭", items=[EXAMPLE_CATCHUP] * 5),   # always last, exactly 5
]
SECTIONS = [s for s in SECTIONS if s["items"]]
SIGNOFF_TITLE = "Back to the surface 🌊"
SIGNOFF = signoff_lines(first_issue=False)
DISCLAIMER = "Summaries draw on abstracts and publisher, preprint or organiser pages (accessed <D Mon YYYY>). Preprints aren't peer reviewed. Funding and event details can change: confirm with the organiser and your research office, and check sources before citing."
IMPRINT = "Literature Deep Dive · made for A. du Luart · Issue NNN · <D Mon YYYY>"
