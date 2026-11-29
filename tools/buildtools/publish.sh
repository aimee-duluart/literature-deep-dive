#!/usr/bin/env bash
# Publish site/ to aimee-duluart/literature-deep-dive (main only). Token from $AMY_GITHUB_TOKEN, never printed.
# Never pushes or touches any other branch (in particular user-state); never force-pushes.
set -euo pipefail
MSG="${1:?usage: publish.sh \"Issue NNN\"}"
cd /workspace/amy-digest/site
: "${AMY_GITHUB_TOKEN:?AMY_GITHUB_TOKEN not set}"
[ "$(git rev-parse --abbrev-ref HEAD)" = "main" ] || { echo "not on main" >&2; exit 1; }
AUTH="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$AMY_GITHUB_TOKEN" | base64 -w0)"
g() { git -c http.https://github.com/.extraheader="$AUTH" "$@"; }
g fetch -q origin main
[ "$(git rev-list --count HEAD..origin/main)" = "0" ] || { echo "origin/main has commits not in local main; stopping" >&2; exit 1; }
git add -A
git -c user.name="Literature Deep Dive" -c user.email="<BOT_INBOX_ALIAS>" commit -q -m "$MSG"
g push -q origin main:main
git log --oneline -1
