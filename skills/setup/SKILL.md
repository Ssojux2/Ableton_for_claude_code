---
name: setup
description: ClaudeBridge Remote Script를 Ableton Live에 설치하고 인증 토큰을 만든다. 플러그인을 설치한 뒤 한 번 실행한다.
disable-model-invocation: true
---

# ableton-cc 설치

플러그인 폴더는 `${CLAUDE_PLUGIN_ROOT}`이다. 아래 명령은 이 경로를 그대로 쓴다.

## 순서

1. `command -v uv`로 `uv`가 있는지 본다. 없으면 멈추고 사용자에게 `uv`를 설치해 달라고 한다. 대신 설치하지 않는다.
2. 설치 스크립트를 실행한다. 이 명령은 Ableton의 User Library와 `~/.config/ableton-cc/`에 쓴다. 사용자가 권한 요청을 거절하면 멈춘다.
   - 플러그인 폴더 경로에 `/.claude/plugins/cache/`가 들어 있으면: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/install.sh" --copy`
   - 그 밖에는: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/install.sh"`
3. 출력에 `error:` 줄이 있으면 그 줄을 그대로 전하고 멈춘다. 파일을 지우거나 옵션을 바꿔서 직접 해결하지 않는다.
4. 출력 끝의 "확인" 명령은 레포 안에서 쓰는 상대 경로다. 실행하지 않는다.
5. 사용자에게 Live에서 직접 할 일을 알려준다. 이 단계는 대신 할 수 없다.
   1. Live를 재시작한다.
   2. Settings > Link, Tempo & MIDI > Control Surface에서 ClaudeBridge를 고른다. Input과 Output은 None으로 둔다.
   3. 빈 세트를 연다.
6. 사용자가 끝냈다고 하면 `bridge_status` 도구를 부른다.
   - 도구가 보이지 않으면 `/mcp`에서 `plugin:ableton-cc:ableton`을 다시 연결하라고 안내한다. 처음에는 `uv`가 의존성을 받느라 서버가 늦게 뜰 수 있다.
   - 연결 오류가 나면 5단계를 다시 확인하게 한다. Live 로그 경로는 `bash "${CLAUDE_PLUGIN_ROOT}/scripts/live_log.sh"`가 알려준다.
7. 보고한다: 설치 방식(symlink 또는 복사), 토큰 파일 위치, `bridge_status` 결과, 사용자가 아직 확인하지 않은 것.

## 다시 실행할 때

- 플러그인 폴더의 위치가 바뀌었을 때
- 복사로 설치했는데 플러그인을 업데이트했을 때

## 제거

`bash "${CLAUDE_PLUGIN_ROOT}/scripts/install.sh" --uninstall`을 실행한다. 토큰은 남는다. 복사로 설치한 Remote Script는 스크립트가 지우지 않으므로 사용자가 직접 지운다.
