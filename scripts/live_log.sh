#!/usr/bin/env bash
# Print the path of the newest Live 12 Log.txt (Live keeps one preferences folder per version).
#   tail -f "$(bash scripts/live_log.sh)"
set -euo pipefail
dir=$(ls -d "$HOME/Library/Preferences/Ableton/Live 12."* 2>/dev/null | sort -V | tail -1 || true)
[[ -n "$dir" && -f "$dir/Log.txt" ]] || { echo "no Live 12 Log.txt under ~/Library/Preferences/Ableton" >&2; exit 1; }
echo "$dir/Log.txt"
