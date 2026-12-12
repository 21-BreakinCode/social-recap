#!/usr/bin/env bash
# Usage: recap.sh <ig_handle|-> <threads_handle|-> <start YYYY-MM-DD> <end YYYY-MM-DD> [out_dir]
# Runs every step: scrape, parse, media + OCR, analyze, build the notebook, render the share cards.
# Set SKIP_SCRAPE=1 to rebuild from the raw files already in out_dir.
set -euo pipefail

if [ $# -lt 4 ] || [ $# -gt 5 ]; then
  echo "usage: recap.sh <ig_handle|-> <threads_handle|-> <start YYYY-MM-DD> <end YYYY-MM-DD> [out_dir]" >&2
  exit 1
fi
scripts_dir="$(cd "$(dirname "$0")" && pwd)"
ig_handle="${1#@}"; threads_handle="${2#@}"; start_date="$3"; end_date="$4"
name_handle="$ig_handle"; [ "$name_handle" != "-" ] || name_handle="$threads_handle"
out_dir="${5:-out/social-recap/${name_handle}_${start_date}_${end_date}}"

[ "${SKIP_SCRAPE:-0}" = "1" ] || "$scripts_dir/scrape.sh" "$ig_handle" "$threads_handle" "$start_date" "$end_date" "$out_dir"
python3 -I "$scripts_dir/parse.py" "$out_dir" "$ig_handle" "$threads_handle" "$start_date" "$end_date"
python3 -I "$scripts_dir/fetch_media.py" "$out_dir"
python3 -I "$scripts_dir/analyze.py" "$out_dir"
python3 -I "$scripts_dir/build_notebook.py" "$out_dir"
"$scripts_dir/cards.sh" "$out_dir"
echo "notebook: $out_dir/index.html"
