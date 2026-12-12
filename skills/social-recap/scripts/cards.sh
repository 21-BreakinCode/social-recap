#!/usr/bin/env bash
# Usage: cards.sh <out_dir>
# Renders <out_dir>/share/card.html (written by build_notebook.py) to share/story-9x16.png (1080x1920)
# and share/post-1x1.png (1080x1080) with playwright-cli. playwright-cli blocks file:// URLs,
# so the folder is served on 127.0.0.1 for the length of the render.
set -euo pipefail

if [ $# -ne 1 ] || [ ! -f "$1/share/card.html" ]; then
  echo "usage: cards.sh <out_dir>   (run build_notebook.py first: share/card.html is missing)" >&2
  exit 1
fi
out_dir="$(cd "$1" && pwd)"
port="${SOCIAL_RECAP_PORT:-8733}"
session="social-recap-cards"
work_dir="$(mktemp -d)"   # playwright-cli writes .playwright-cli/ into its working folder

python3 -I -m http.server "$port" --bind 127.0.0.1 --directory "$out_dir" >/dev/null 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null; (cd "$work_dir" && playwright-cli -s="$session" close >/dev/null 2>&1); rm -rf "$work_dir"' EXIT
sleep 1

cd "$work_dir"
render() { # <format> <width> <height> <png>
  playwright-cli -s="$session" resize "$2" "$3" >/dev/null
  playwright-cli -s="$session" goto "http://127.0.0.1:$port/share/card.html?format=$1" >/dev/null
  playwright-cli -s="$session" run-code "async page => { await page.waitForSelector('body[data-ready=\"1\"]'); }" >/dev/null
  playwright-cli -s="$session" screenshot --filename="$4" >/dev/null
}
playwright-cli -s="$session" open "about:blank" >/dev/null
render story 1080 1920 "$out_dir/share/story-9x16.png"
render post 1080 1080 "$out_dir/share/post-1x1.png"
sips -g pixelWidth -g pixelHeight "$out_dir/share/story-9x16.png" "$out_dir/share/post-1x1.png" | grep pixel
