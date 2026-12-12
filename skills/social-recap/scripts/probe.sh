#!/usr/bin/env bash
# Usage: probe.sh <link> [<link>]
# Prints one JSON line: which sources exist for these profile links, so the user can pick them.
# {"ig": {"handle", "status": found|not_found|login_wall, "highlights": N}, "threads": {"handle", "status", "guessed"}}
# "guessed": true means no Threads link was given, so the probe tried the Instagram handle on Threads.
set -euo pipefail

if [ $# -lt 1 ] || [ $# -gt 2 ]; then
  echo "usage: probe.sh <link> [<link>]" >&2
  exit 1
fi
scripts_dir="$(cd "$(dirname "$0")" && pwd)"
handles="$(python3 -I "$scripts_dir/links.py" "$@")"
python3 -c 'import sys; print(open(sys.argv[1]).read().replace("__CONFIG__", sys.argv[2]))' "$scripts_dir/probe.mjs" "$handles" | ego-browser nodejs
