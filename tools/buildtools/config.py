# Literature Deep Dive build config (rebuilt 23 Nov 2026). Canonical scripts live in /workspace/amy-digest/buildtools (NOT build/: the box wipes folders named build/, out/, dist/ ...).
ROOT = "/workspace/amy-digest"
SITE = "https://aimee-duluart.github.io/literature-deep-dive"
MAIL = "<BOT_INBOX_ALIAS>"
RECIPIENT = "<READER_EMAIL>"
def view_url(num): return f"{SITE}/issues/{num}.html"
