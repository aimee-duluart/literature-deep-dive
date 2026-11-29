# Light ocean house style for Literature Deep Dive (Nudibranchi)
from config import RECIPIENT
FONT = "Helvetica,Arial,sans-serif"
INK = "#15314a"; MUTED = "#4f6676"; LINK = "#0b6e7f"; PAGE = "#e3f4f6"; CARD_BORDER = "#cfe8ec"; SHELL = "#f4fbfb"
PINK = "#c43a67"; EMOJI_ROW = "🌊 🐠 🪸 🐚 🐢 🐙 🦀 🐬 🌸 🌊"
STATUS_PILLS = {"PREPRINT": ("#ffe8d6", "#94450f"), "PEER REVIEWED": ("#daf5e9", "#136843"), "ICYMI": ("#e0eeff", "#285b94")}
def signoff_lines(first_issue=False):
    return ["Thanks for diving in. Reply if you'd like more or less of something, a deeper dive, or a different mix. Replies from " + RECIPIENT + ", and Grok Bot chat messages, update your brief.",
            "The next issue surfaces on Monday morning (UK time).",
            "— Nudibranchi"]
