#!/usr/bin/env bash
# ClaudeBridge Remote Script를 Live User Library에 설치하고 인증 토큰을 만든다.
#   scripts/install.sh          symlink로 설치 (기본)
#   scripts/install.sh --copy   Live가 symlink를 따라가지 않을 때 복사로 설치
#   scripts/install.sh --uninstall  설치한 Remote Script만 지운다 (토큰은 둔다)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/remote_script/ClaudeBridge"
DEST_DIR="$HOME/Music/Ableton/User Library/Remote Scripts"
DEST="$DEST_DIR/ClaudeBridge"
CONF_DIR="$HOME/.config/ableton-cc"
TOKEN_FILE="$CONF_DIR/token"

mode="link"
[[ "${1:-}" == "--copy" ]] && mode="copy"
[[ "${1:-}" == "--uninstall" ]] && mode="uninstall"

if [[ "$mode" == "uninstall" ]]; then
  if [[ -L "$DEST" ]]; then rm "$DEST"; echo "removed $DEST"
  elif [[ -e "$DEST" ]]; then echo "error: $DEST is not a symlink; remove it by hand" >&2; exit 1
  else echo "nothing to remove"; fi
  exit 0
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

mkdir -p "$CONF_DIR"
chmod 700 "$CONF_DIR"
if [[ ! -s "$TOKEN_FILE" ]]; then
  (umask 077; openssl rand -hex 24 > "$TOKEN_FILE")
  echo "created $TOKEN_FILE"
else
  chmod 600 "$TOKEN_FILE"
  echo "kept    $TOKEN_FILE"
fi

if command -v uv >/dev/null 2>&1; then
  (cd "$ROOT/mcp_server" && uv sync --quiet) && echo "synced  mcp_server (uv)"
fi

cat <<'EOF'

다음 단계 (Live에서 직접):
  1. Live를 재시작한다 (Remote Script 목록은 시작할 때 읽는다).
  2. Settings > Link, Tempo & MIDI > Control Surface에서 ClaudeBridge를 고른다 (Input/Output은 None).
  3. 빈 세트를 연다.
확인:
  grep -n ClaudeBridge "$HOME/Library/Preferences/Ableton/Live 12.4.6/Log.txt" | tail -5
  uv run --python 3.11 scripts/probe_live.py
  uv run --python 3.11 scripts/smoke_live.py
EOF
