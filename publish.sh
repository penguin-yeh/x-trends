#!/usr/bin/env bash
# Build and publish to https://penguin-yeh.github.io/x-trends/
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
SITE=/workspace/x-trends-site
git -C "$SITE" pull -q --rebase || true
cd "$SRC"
NEWEST=$(ls data | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}\.json$' | sort | tail -1 | sed 's/\.json$//')
python3 build.py -o "$SITE/$NEWEST.html"
cp "$SITE/$NEWEST.html" "$SITE/index.html"
cd "$SITE"
git add -A
if git diff --cached --quiet; then echo "nothing to publish"; exit 0; fi
git commit -q -m "${1:-X trends $NEWEST $(date +%H:%M)}"
git push -q origin main
echo "pushed $NEWEST -> https://penguin-yeh.github.io/x-trends/"
