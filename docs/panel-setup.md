# Claude Panel 설치와 확인

Live 안에서 Claude(기본 Opus 5.5, effort high)와 대화하며 세트를 조작하는 M4L 장치다. 설계는 `docs/design/phase-5.md`에 있다.

- 도구는 Claude Code와 같은 MCP 서버의 56개를 쓴다. 패널은 MCP 서버를 HTTP 모드(127.0.0.1:8765, bridge 토큰 인증)로 띄워서 붙는다.
- 삭제 도구와 `lom_set`/`lom_call`은 패널의 확인 버튼을 눌러야 실행된다.

## 1. 준비 (한 번)

Live에서 ClaudeBridge가 Control Surface로 선택돼 있어야 한다(`docs/PLAN.md`, `scripts/install.sh`).

```bash
npm --prefix m4l/ClaudePanel/agent install
```

```bash
npm --prefix m4l/ClaudePanel/agent run build
```

```bash
uv run --python 3.11 m4l/gen/build.py
```

```bash
bash scripts/install.sh
```

API 키를 Keychain에 넣는다. 명령이 키를 물어보면 붙여 넣는다. 키는 레포·장치·로그·UI에 저장되지 않는다.

```bash
security add-generic-password -s ableton-cc -a "$USER" -w
```

Keychain을 쓰지 않으려면 `~/.config/ableton-cc/env`(권한 600)에 `ANTHROPIC_API_KEY=...` 줄을 넣는다.

`~/.config/ableton-cc/env`에서 바꿀 수 있는 설정:

| 설정 | 기본값 |
|---|---|
| `ABLETON_CC_MODEL` | `claude-opus-5-5` |
| `ABLETON_CC_EFFORT` | `high` |
| `ABLETON_CC_HTTP_PORT` | `8765` |
| `ABLETON_CC_MAX_ITER` | `0` (턴당 도구 반복 한도 없음. Claude Code와 같다) |
| `ABLETON_CC_COMPACT_AT` | `150000` (입력 토큰이 이만큼이면 서버가 앞 대화를 요약한다. 최소 50000) |
| `ABLETON_CC_FALLBACKS` | `1` (`0`이면 끔) |

## 2. Live에서 확인 (체크리스트)

| # | 할 일 | 통과 기준 |
|---|---|---|
| 1 | 빈 세트에서 브라우저 User Library > Presets > Audio Effects > Max Audio Effect > Claude Panel을 아무 트랙에 올린다 | 3초 안에 상태 줄이 `ready 56 tools claude-opus-5-5 high key keychain`. Max Console에 "can't find agent.js"가 없고, `node vXX` 줄의 버전이 18 이상 |
| 2 | `Open chat`을 누른다 | 채팅 창이 뜬다. 안 뜨면 `Browser`로 기본 브라우저에서 열리는지 본다 |
| 3 | "템포 100으로 바꿔줘" | 도구 칩 `set_session_state {tempo: 100}`이 보이고 Live 템포가 100이 된다. 상단 비용이 0보다 크다. 두 번째 메시지부터 캐시 읽기 토큰이 0보다 크다(툴팁) |
| 4 | "Drums라는 MIDI 트랙 만들어줘" → "Drums 트랙 지워줘" | 생성은 확인 없이 된다. 삭제는 확인 카드가 뜬다. **거부**하면 트랙이 남는다. 다시 요청해 **실행**하면 지워지고, Cmd+Z 한 번에 돌아온다 |
| 4a | "Drums 트랙 지워줘"를 보내고, 확인 카드가 뜰 때까지 입력창에 다음 메시지를 계속 친다. 카드가 뜬 뒤 Space와 Enter도 누른다 | 카드가 화면에 보이지만 커서는 입력창에 그대로 있다. 삭제는 실행되지 않고 카드가 `실행`/`거부`를 기다린다(Enter로 보낸 글은 "대기 1"이 된다) |
| 5 | "92 BPM 붐뱁 8마디 비트 스케치해줘" 도중 `Stop` | 턴이 멈추고 다음 입력을 받는다 |
| 5a | 긴 작업 도중 입력창에 메시지를 쓰고 Enter, 다른 메시지는 `지금 보내기` | Enter로 보낸 것은 입력창 위 "대기 1"로 남았다가 작업이 끝나면 이어서 실행된다. `지금 보내기`는 진행 중인 작업을 멈추고 바로 실행된다. 대기 중에 `Stop`을 누르면 대기 메시지가 입력창으로 돌아온다 |
| 6 | 장치를 지운다 | 5초 안에 `pgrep -f "ableton-cc-mcp --http"` 결과가 비어 있다 |
| 7 | 패널을 다시 올린 채 Claude Code에서 `bridge_status` | 양쪽 모두 응답한다 |
| 8 | `~/Library/Logs/ableton-cc/panel.log`, Max Console, Live `Log.txt`를 본다 | 키 문자열(`sk-ant`)이 없고 빨간 오류가 없다 |

결과는 `docs/api-findings.md`의 Phase 5 절에 적는다. 적을 것: Node 버전, 검색 경로, 창이 열렸는지, Keychain 프롬프트, 캐시 적중, 실제 턴 비용.

## 3. 문제 해결

- **상태 `key missing`:** 1절의 Keychain 명령을 실행한 뒤 장치를 지우고 다시 올린다. 키는 장치가 시작할 때 한 번만 읽으므로 `New chat`으로는 바뀌지 않는다.
- **`MCP server not reachable`:** 다른 터미널에서 `bash scripts/panel_server.sh`로 서버를 직접 띄워 본다. `ABLETON_CC_ROOT`, `ABLETON_CC_UV`가 env 파일에 있는지 확인한다(`install.sh`가 넣는다).
- **`not the ableton server (health proof mismatch)`:** 8765 포트를 다른 프로세스가 쓰고 있다. 토큰은 보내지 않았다. `lsof -nP -iTCP:8765 -sTCP:LISTEN`으로 확인해 끄거나, env 파일에서 `ABLETON_CC_HTTP_PORT`를 바꾼다.
- **`bridge down`:** Live 설정에서 Control Surface가 ClaudeBridge로 돼 있는지 본다.
- **Claude Code와 동시 사용:** 두 쪽이 동시에 세트를 바꾸면 undo 단계가 섞일 수 있다. 한 번에 한 쪽만 쓴다.
