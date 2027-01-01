#!/usr/bin/env bash
# ClaudeBridge Remote Script와 AV 트랙 M4L 장치를 Live User Library에 설치하고 인증 토큰을 만든다.
#   scripts/install.sh          symlink로 설치 (기본)
#   scripts/install.sh --copy   Live가 symlink를 따라가지 않을 때 복사로 설치
#   scripts/install.sh --uninstall  설치한 Remote Script와 M4L 장치만 지운다 (토큰은 둔다)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/remote_script/ClaudeBridge"
DEST_DIR="$HOME/Music/Ableton/User Library/Remote Scripts"
DEST="$DEST_DIR/ClaudeBridge"
CONF_DIR="$HOME/.config/ableton-cc"
TOKEN_FILE="$CONF_DIR/token"
PRESETS="$HOME/Music/Ableton/User Library/Presets"
# AV 트랙 장치(docs/design/av-1.md 5): "m4l 안의 .amxd|User Library Presets 아래 폴더". 빌드한 뒤 다시 실행한다.
M4L_DEVICES=(
  "AVRender/AV Render.amxd|Audio Effects/Max Audio Effect"
  "AVSend/AV Send.amxd|Audio Effects/Max Audio Effect"
  # Claude Panel (docs/design/phase-5.md): the device and its bundled agent go in one folder.
  # Neither is installed until the agent is built: the device alone opens an empty chat window.
  "ClaudePanel/Claude Panel.amxd|Audio Effects/Max Audio Effect/Claude Panel"
  "ClaudePanel/dist/agent.js|Audio Effects/Max Audio Effect/Claude Panel"
  # Claude MIDI (docs/design/phase-7.md 3.2)
  "ClaudeMIDI/Claude MIDI.amxd|MIDI Effects/Max MIDI Effect"
)

mode="link"
[[ "${1:-}" == "--copy" ]] && mode="copy"
[[ "${1:-}" == "--uninstall" ]] && mode="uninstall"

if [[ "$mode" == "uninstall" ]]; then
  status=0
  if [[ -L "$DEST" ]]; then rm "$DEST"; echo "removed $DEST"
  elif [[ -e "$DEST" ]]; then echo "error: $DEST is not a symlink; remove it by hand" >&2; status=1
  else echo "nothing to remove"; fi
  for entry in "${M4L_DEVICES[@]}"; do
    src="$ROOT/m4l/${entry%%|*}"
    dest="$PRESETS/${entry#*|}/$(basename "$src")"
    if [[ -L "$dest" ]] || { [[ -f "$dest" ]] && cmp -s "$src" "$dest"; }; then rm "$dest"; echo "removed $dest"
    elif [[ -e "$dest" ]]; then echo "kept    $dest (differs from $src; remove it by hand)"; fi
  done
  exit "$status"
fi

mkdir -p "$DEST_DIR"
if [[ "$mode" == "link" && -L "$DEST" && "$(readlink "$DEST")" == "$SRC" ]]; then
  echo "kept    $DEST -> $SRC"
elif [[ -L "$DEST" ]]; then
  rm "$DEST"
elif [[ -e "$DEST" ]]; then
  if [[ "$mode" == "copy" ]]; then
    rm -rf "$DEST"
  else
    echo "error: $DEST already exists and is not a symlink; remove it or use --copy" >&2
    exit 1
  fi
fi

if [[ "$mode" == "link" ]]; then
  if [[ ! -e "$DEST" ]]; then
    ln -s "$SRC" "$DEST"
    echo "linked  $DEST -> $SRC"
  fi
else
  rsync -a --delete --exclude '__pycache__' "$SRC/" "$DEST/"
  echo "copied  $SRC -> $DEST"
fi

PANEL_DIR="$PRESETS/Audio Effects/Max Audio Effect/Claude Panel"
panel_built=1
if [[ ! -f "$ROOT/m4l/ClaudePanel/dist/agent.js" ]]; then
  panel_built=0
  echo "skipped Claude Panel (optional; its agent is not built, see docs/panel-setup.md)"
  if [[ -f "$PANEL_DIR/Claude Panel.amxd" && ! -f "$PANEL_DIR/agent.js" ]]; then
    echo "warning: $PANEL_DIR has the device but no agent.js, so its chat window stays empty. Build the agent and run this script again, or delete that folder." >&2
  fi
fi

# .amxd는 항상 복사한다: Live 브라우저는 파일 symlink를 목록에 넣지 않는다(docs/api-findings.md AV 절).
for entry in "${M4L_DEVICES[@]}"; do
  [[ "$entry" == ClaudePanel/* && "$panel_built" -eq 0 ]] && continue
  src="$ROOT/m4l/${entry%%|*}"
  if [[ ! -f "$src" ]]; then
    echo "skipped $src (not built)"
    continue
  fi
  dest_dir="$PRESETS/${entry#*|}"
  dest="$dest_dir/$(basename "$src")"
  mkdir -p "$dest_dir"
  if [[ -f "$dest" && ! -L "$dest" ]] && cmp -s "$src" "$dest"; then
    echo "kept    $dest"
    continue
  fi
  rm -f "$dest"
  cp "$src" "$dest"
  echo "copied  $src -> $dest"
done

mkdir -p "$CONF_DIR"
chmod 700 "$CONF_DIR"
if [[ ! -s "$TOKEN_FILE" ]]; then
  (umask 077; openssl rand -hex 24 > "$TOKEN_FILE")
  echo "created $TOKEN_FILE"
else
  chmod 600 "$TOKEN_FILE"
  echo "kept    $TOKEN_FILE"
fi

# Claude Panel settings: where the repo and uv are, so the panel can start the MCP HTTP server.
# Existing lines (including ANTHROPIC_API_KEY, if the user put one there) are never changed.
ENV_FILE="$CONF_DIR/env"
(umask 077; touch "$ENV_FILE")
chmod 600 "$ENV_FILE"
add_env() {
  # The user may have saved the file without a final newline: never glue a setting onto their last line.
  if [[ -s "$ENV_FILE" && -n "$(tail -c 1 "$ENV_FILE")" ]]; then echo >> "$ENV_FILE"; fi
  echo "$1" >> "$ENV_FILE"
}
grep -q '^ABLETON_CC_ROOT=' "$ENV_FILE" || { add_env "ABLETON_CC_ROOT=$ROOT"; echo "added   ABLETON_CC_ROOT to $ENV_FILE"; }
if command -v uv >/dev/null 2>&1 && ! grep -q '^ABLETON_CC_UV=' "$ENV_FILE"; then
  add_env "ABLETON_CC_UV=$(command -v uv)"; echo "added   ABLETON_CC_UV to $ENV_FILE"
fi

if command -v uv >/dev/null 2>&1; then
  (cd "$ROOT/mcp_server" && uv sync --quiet) && echo "synced  mcp_server (uv)"
fi

cat <<'EOF'

다음 단계 (Live에서 직접):
  1. Live를 재시작한다 (Remote Script 목록은 시작할 때 읽는다).
  2. Settings > Link, Tempo & MIDI > Control Surface에서 ClaudeBridge를 고른다 (Input/Output은 None).
  3. 빈 세트를 연다.
  4. AV 장치는 브라우저 User Library > Presets > Audio Effects > Max Audio Effect에 있다 (docs/av-setup.md).
  5. Claude Panel은 에이전트를 빌드했을 때만 같은 위치의 Claude Panel 폴더에 있다 (docs/panel-setup.md).
  6. Claude MIDI는 브라우저 User Library > Presets > MIDI Effects > Max MIDI Effect에 있다.
확인:
  grep -n ClaudeBridge "$(bash scripts/live_log.sh)" | tail -5
  uv run --python 3.11 scripts/probe_live.py
  uv run --python 3.11 scripts/smoke_live.py
EOF
