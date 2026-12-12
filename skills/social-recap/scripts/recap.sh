#!/usr/bin/env bash
# Usage: recap.sh <start YYYY-MM-DD> <end YYYY-MM-DD> <link> [<link>]
# A link is an Instagram or Threads profile link, such as https://www.instagram.com/nasa/ or https://www.threads.com/@nasa.
# Runs every step: scrape, parse, media + OCR, analyze, build the notebook, render the share cards.
# SOURCES: comma list of posts, highlights, threads (default: all three). Run probe.sh first to see which exist.
#   With threads in SOURCES and no Threads link, the Instagram handle is used on Threads.
# OUT_DIR: output folder (default: out/social-recap/<handle>_<start>_<end>).
# SKIP_SCRAPE=1: rebuild from the raw files already in the output folder.
set -euo pipefail

if [ $# -lt 3 ] || [ $# -gt 4 ]; then
  echo "usage: recap.sh <start YYYY-MM-DD> <end YYYY-MM-DD> <link> [<link>]" >&2
  exit 1
fi
scripts_dir="$(cd "$(dirname "$0")" && pwd)"
start_date="$1"; end_date="$2"; shift 2
sources="${SOURCES:-posts,highlights,threads}"
for source in ${sources//,/ }; do
  [[ "$source" =~ ^(posts|highlights|threads)$ ]] || { echo "bad source: $source (use posts, highlights, threads)" >&2; exit 1; }
done
handles="$(python3 -I "$scripts_dir/links.py" "$@")"
read -r ig_handle threads_handle < <(python3 -c 'import json,sys; h=json.loads(sys.argv[1]); print(h["ig"] or "-", h["threads"] or h["ig"] or "-")' "$handles")
[[ ",$sources," == *,posts,* || ",$sources," == *,highlights,* || "$ig_handle" == "-" ]] || ig_handle="-"
[[ ",$sources," == *,threads,* ]] || threads_handle="-"
[ "$ig_handle" != "-" ] || [ "$threads_handle" != "-" ] || { echo "no source left: check the links and SOURCES" >&2; exit 1; }
name_handle="$ig_handle"; [ "$name_handle" != "-" ] || name_handle="$threads_handle"
out_dir="${OUT_DIR:-out/social-recap/${name_handle}_${start_date}_${end_date}}"

[ "${SKIP_SCRAPE:-0}" = "1" ] || "$scripts_dir/scrape.sh" "$ig_handle" "$threads_handle" "$start_date" "$end_date" "$out_dir" "$sources"
python3 -I "$scripts_dir/parse.py" "$out_dir" "$ig_handle" "$threads_handle" "$start_date" "$end_date" "$sources"
python3 -I "$scripts_dir/fetch_media.py" "$out_dir"
python3 -I "$scripts_dir/analyze.py" "$out_dir"
python3 -I "$scripts_dir/build_notebook.py" "$out_dir"
"$scripts_dir/cards.sh" "$out_dir"
echo "notebook: $out_dir/index.html"
