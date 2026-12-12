#!/usr/bin/env bash
# Usage: scrape.sh <ig_handle|-> <threads_handle|-> <start YYYY-MM-DD> <end YYYY-MM-DD> <out_dir> [sources]
# sources is a comma list of posts, highlights, threads (default: all three).
# Saves raw API responses to <out_dir>/raw/{ig,threads,highlights}/ through the signed-in ego-browser.
set -euo pipefail

if [ $# -lt 5 ] || [ $# -gt 6 ]; then
  echo "usage: scrape.sh <ig_handle|-> <threads_handle|-> <start YYYY-MM-DD> <end YYYY-MM-DD> <out_dir> [sources]" >&2
  exit 1
fi
ig_handle="${1#@}"; threads_handle="${2#@}"; start_date="$3"; end_date="$4"; out_dir="$5"; sources=",${6:-posts,highlights,threads},"
for date_value in "$start_date" "$end_date"; do
  [[ "$date_value" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "bad date: $date_value (use YYYY-MM-DD)" >&2; exit 1; }
done
[[ "$start_date" < "$end_date" || "$start_date" == "$end_date" ]] || { echo "start date is after end date" >&2; exit 1; }
for handle in "$ig_handle" "$threads_handle"; do
  [[ "$handle" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "bad handle: $handle" >&2; exit 1; }
done

scripts_dir="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out_dir"
out_dir="$(cd "$out_dir" && pwd)"
start_epoch="$(python3 -c 'import sys,datetime; print(int(datetime.datetime.fromisoformat(sys.argv[1]).timestamp()))' "$start_date")"

run_ego() { # <script.mjs> <config json>
  python3 -c 'import sys; print(open(sys.argv[1]).read().replace("__CONFIG__", sys.argv[2]))' "$1" "$2" | ego-browser nodejs
}

if [ "$ig_handle" != "-" ] && [[ "$sources" == *,posts,* ]]; then
  run_ego "$scripts_dir/scrape_feed.mjs" "{\"site\":\"ig\",\"url\":\"https://www.instagram.com/$ig_handle/\",\"rawDir\":\"$out_dir/raw/ig\",\"startEpoch\":$start_epoch,\"maxScrolls\":60}"
fi
if [ "$ig_handle" != "-" ] && [[ "$sources" == *,highlights,* ]]; then
  run_ego "$scripts_dir/scrape_highlights.mjs" "{\"handle\":\"$ig_handle\",\"rawDir\":\"$out_dir/raw/highlights\",\"startEpoch\":$start_epoch}"
fi
if [ "$threads_handle" != "-" ] && [[ "$sources" == *,threads,* ]]; then
  run_ego "$scripts_dir/scrape_feed.mjs" "{\"site\":\"threads\",\"url\":\"https://www.threads.com/@$threads_handle\",\"rawDir\":\"$out_dir/raw/threads\",\"startEpoch\":$start_epoch,\"maxScrolls\":60}"
fi
