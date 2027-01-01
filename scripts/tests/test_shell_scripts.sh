#!/usr/bin/env bash
# install.sh와 live_log.sh 테스트. 임시 폴더에 가짜 레포와 가짜 HOME을 만들어 돌리므로 실제 설치에는 닿지 않는다.
#   bash scripts/tests/test_shell_scripts.sh
set -uo pipefail

SCRIPTS="$(cd "$(dirname "$0")/.." && pwd)"
REAL_HOME="$HOME"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/ableton-cc-scripts.XXXXXX")" || exit 1
WORK="$(cd "$WORK" && pwd)" # TMPDIR ends with a slash on macOS: compare the same spelling install.sh prints
trap 'rm -rf "$WORK"' EXIT
fails=0
OUT=""
STATUS=0

# 테스트마다 새 레포(스크립트 사본 + 빈 산출물), 새 HOME, 아무 일도 안 하는 uv.
setup() {
  local dir="$WORK/$1"
  REPO="$dir/repo"
  HOME="$dir/home"
  mkdir -p "$HOME" "$dir/bin" "$REPO/scripts" "$REPO/mcp_server" "$REPO/remote_script/ClaudeBridge" \
    "$REPO/m4l/AVRender" "$REPO/m4l/ClaudePanel/dist" "$REPO/m4l/ClaudeMIDI"
  export HOME
  cp "$SCRIPTS/install.sh" "$SCRIPTS/live_log.sh" "$REPO/scripts/"
  echo "# bridge" > "$REPO/remote_script/ClaudeBridge/__init__.py"
  echo "render" > "$REPO/m4l/AVRender/AV Render.amxd"
  echo "panel" > "$REPO/m4l/ClaudePanel/Claude Panel.amxd"
  echo "agent" > "$REPO/m4l/ClaudePanel/dist/agent.js"
  echo "midi" > "$REPO/m4l/ClaudeMIDI/Claude MIDI.amxd"
  printf '#!/bin/sh\nexit 0\n' > "$dir/bin/uv"
  chmod +x "$dir/bin/uv"
  UV="$dir/bin/uv"
  CONF="$HOME/.config/ableton-cc"
  BRIDGE="$HOME/Music/Ableton/User Library/Remote Scripts/ClaudeBridge"
  FX="$HOME/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect"
  MIDI_FX="$HOME/Music/Ableton/User Library/Presets/MIDI Effects/Max MIDI Effect"
}

run() { # run <script> [args...] -> OUT, STATUS
  local script="$1"
  shift
  if [[ -z "$HOME" || "$HOME" == "$REAL_HOME" ]]; then echo "refusing to run with the real HOME" >&2; exit 1; fi
  OUT="$(PATH="$(dirname "$UV"):$PATH" bash "$REPO/scripts/$script" "$@" 2>&1)"
  STATUS=$?
}

check() { # check <what> <command...>
  local what="$1"
  shift
  if "$@"; then echo "ok    $what"
  else
    echo "FAIL  $what"
    fails=$((fails + 1))
    printf '%s\n' "$OUT" | sed 's/^/      | /'
  fi
}
output_has() { [[ "$OUT" == *"$1"* ]]; }
env_is() { [[ "$(cat "$CONF/env")" == "$1" ]]; }
gone() { [[ ! -e "$1" && ! -L "$1" ]]; }

# --- install.sh: env 파일
setup env_no_newline
mkdir -p "$CONF"
printf 'ANTHROPIC_API_KEY=sk-fake-123' > "$CONF/env"
run install.sh
check "env without a final newline: install succeeds" test "$STATUS" -eq 0
check "env without a final newline: the key line is kept intact" \
  env_is "ANTHROPIC_API_KEY=sk-fake-123"$'\n'"ABLETON_CC_ROOT=$REPO"$'\n'"ABLETON_CC_UV=$UV"
before="$(cat "$CONF/env")"
run install.sh
check "second install leaves env unchanged" env_is "$before"

setup env_only_uv_missing
mkdir -p "$CONF"
printf 'ABLETON_CC_ROOT=/elsewhere' > "$CONF/env"
run install.sh
check "only ABLETON_CC_UV missing: added on its own line" env_is "ABLETON_CC_ROOT=/elsewhere"$'\n'"ABLETON_CC_UV=$UV"

setup env_new
run install.sh
check "new env file: no blank first line" env_is "ABLETON_CC_ROOT=$REPO"$'\n'"ABLETON_CC_UV=$UV"

setup env_newline
mkdir -p "$CONF"
printf 'ANTHROPIC_API_KEY=sk-fake-123\n' > "$CONF/env"
run install.sh
check "env with a final newline: no blank line added" \
  env_is "ANTHROPIC_API_KEY=sk-fake-123"$'\n'"ABLETON_CC_ROOT=$REPO"$'\n'"ABLETON_CC_UV=$UV"

# --- install.sh: Claude Panel without its agent
setup panel_not_built
rm -r "$REPO/m4l/ClaudePanel/dist"
run install.sh
check "panel agent not built: install succeeds" test "$STATUS" -eq 0
check "panel agent not built: says the panel is skipped" output_has "skipped Claude Panel"
check "panel agent not built: no device without its agent" gone "$FX/Claude Panel"
check "panel agent not built: the other devices are installed" test -f "$FX/AV Render.amxd"
mkdir -p "$FX/Claude Panel"
echo "panel" > "$FX/Claude Panel/Claude Panel.amxd"
run install.sh
check "device left without its agent by an older install: warns" output_has "its chat window stays empty"
check "device left without its agent by an older install: kept" test -f "$FX/Claude Panel/Claude Panel.amxd"
mkdir -p "$REPO/m4l/ClaudePanel/dist"
echo "agent" > "$REPO/m4l/ClaudePanel/dist/agent.js"
run install.sh
check "panel agent built later: the agent is installed" test -f "$FX/Claude Panel/agent.js"
check "panel agent built later: no warning" test "$OUT" = "${OUT/warning:/}"
rm -r "$REPO/m4l/ClaudePanel/dist"
echo "new panel" > "$REPO/m4l/ClaudePanel/Claude Panel.amxd"
run install.sh
check "working panel, agent not built here: the installed pair is left alone" \
  test "$(cat "$FX/Claude Panel/Claude Panel.amxd")$(cat "$FX/Claude Panel/agent.js")" = "panelagent"
check "working panel, agent not built here: no warning" test "$OUT" = "${OUT/warning:/}"

# --- install.sh --uninstall
setup uninstall_copy
run install.sh --copy
check "--copy installs the bridge as a real folder" test -d "$BRIDGE" -a ! -L "$BRIDGE"
check "--copy installs the panel agent" test -f "$FX/Claude Panel/agent.js"
check "--copy installs Claude MIDI with the MIDI effects" test -f "$MIDI_FX/Claude MIDI.amxd"
run install.sh --uninstall
check "--uninstall after --copy: exits non-zero" test "$STATUS" -ne 0
check "--uninstall after --copy: says why" output_has "is not a symlink; remove it by hand"
check "--uninstall after --copy: the bridge folder is left alone" test -f "$BRIDGE/__init__.py"
check "--uninstall after --copy: panel device removed" gone "$FX/Claude Panel/Claude Panel.amxd"
check "--uninstall after --copy: panel agent removed" gone "$FX/Claude Panel/agent.js"
check "--uninstall after --copy: AV Render removed" gone "$FX/AV Render.amxd"
check "--uninstall after --copy: Claude MIDI removed" gone "$MIDI_FX/Claude MIDI.amxd"

setup uninstall_link
run install.sh
check "default install links the bridge" test -L "$BRIDGE"
check "default install copies Claude MIDI (Live does not list symlinked files)" \
  test -f "$MIDI_FX/Claude MIDI.amxd" -a ! -L "$MIDI_FX/Claude MIDI.amxd"
run install.sh --uninstall
check "--uninstall after a symlink install: exits 0" test "$STATUS" -eq 0
check "--uninstall after a symlink install: link removed" gone "$BRIDGE"
check "--uninstall after a symlink install: panel agent removed" gone "$FX/Claude Panel/agent.js"

# --- live_log.sh
setup live_log
run live_log.sh
check "live_log without Live preferences: exits non-zero" test "$STATUS" -ne 0
check "live_log without Live preferences: explains" output_has "no Live 12 Log.txt"
prefs="$HOME/Library/Preferences/Ableton"
mkdir -p "$prefs/Live 12.4.7" "$prefs/Live 12.4.10"
run live_log.sh
check "live_log without a Log.txt: explains" output_has "no Live 12 Log.txt"
touch "$prefs/Live 12.4.7/Log.txt" "$prefs/Live 12.4.10/Log.txt"
run live_log.sh
check "live_log prints the newest version's log" test "$STATUS" -eq 0 -a "$OUT" = "$prefs/Live 12.4.10/Log.txt"

echo
if [[ "$fails" -gt 0 ]]; then echo "$fails failed"; exit 1; fi
echo "all passed"
