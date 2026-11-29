# section title -> (emoji, accent colour, tint)
SECTIONS = {
 "The headline act": ("🐠", "#0b6e7f", "#d9f3f2"),
 "Behaviour classification": ("🦀", "#b0401c", "#ffe8dd"),
 "Multimodal AI and interaction networks": ("🕸️", "#6544b0", "#eee8ff"),
 "Bioacoustics and PAM": ("🐋", "#1f5ea6", "#ddecff"),
 "Coral reef ecology and conservation": ("🪸", "#bf3459", "#ffe4eb"),
 "Transferable CV/ML advances": ("🤖", "#2a5f9e", "#e1edfb"),
 "Emerging ecology and conservation tools": ("🧰", "#86399a", "#f6e7fa"),
 "Climate, human impacts and ecosystem services": ("🌍", "#a14f0c", "#fff0dc"),
 "Restoration and nature-based solutions": ("🌱", "#227544", "#ddf4e5"),
 "Wider field: big papers": ("🌊", "#156a8c", "#dcf0f8"),
 "Weekly ML/CV explainer": ("💡", "#7f5c00", "#fff3c9"),
 "Datasets, tools and code": ("💾", "#4a52ad", "#e7e8ff"),
 "Critiques and nulls": ("🧐", "#77512b", "#f5ebdd"),
 "Policy and ocean news": ("🏛️", "#2e5f75", "#e2eff4"),
 "Conferences, workshops, events and training": ("🎟️", "#a1366f", "#fbe5f1"),
 "Funding radar": ("💰", "#735f00", "#faf2cc"),
 "Lab corner": ("🔬", "#0f6b5a", "#dcf5ee"),
 "Catch-up": ("🐢", "#8a4a1c", "#fbeadb"),
}
def icon(title): return SECTIONS[title]
