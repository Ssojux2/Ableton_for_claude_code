# Claude Panel 설치와 확인

Live 안에서 Claude(기본 Opus 5.5, effort high)와 대화하며 세트를 조작하는 M4L 장치다. 설계는 `docs/design/phase-5.md`에 있다.

패널은 선택 사항이다. Live 밖의 Claude Code로 쓸 때는 API 키가 필요 없다. 패널만 사용자의 API 키로 동작한다.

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

API 키를 넣는 방법은 셋이다. 하나만 하면 된다.

1. **채팅 창:** 장치를 올리고 `Open chat`을 누른다. 채팅 창의 `API 키` 버튼을 누른다. 키를 넣고 `저장`을 누른다. 키는 Keychain에 저장된다. 장치를 다시 올리지 않아도 다음 메시지부터 그 키를 쓴다.
2. **터미널:** 아래 명령을 실행한다. 명령이 키를 물어보면 붙여 넣는다. 키는 Keychain에 저장된다.

   ```bash
   security add-generic-password -s ableton-cc -a "$USER" -w
   ```

3. **env 파일:** Keychain을 쓰지 않을 때의 방법이다. `~/.config/ableton-cc/env`(권한 600)에 `ANTHROPIC_API_KEY=...` 줄을 넣는다.

채팅 창과 터미널로 넣은 키는 Keychain에만 저장된다. 레포, 장치, Live 세트, 로그에는 남지 않는다.

패널은 환경 변수 `ANTHROPIC_API_KEY`, Keychain, env 파일 순서로 키를 찾는다. 환경 변수가 있으면 Keychain에 저장한 키는 가려져서 쓰이지 않는다. 지금 어느 키를 쓰는지는 채팅 창의 `API 키`를 누르면 보인다.

저장한 키는 같은 곳의 `저장한 키 지우기`로 지운다. 한 번 누르면 버튼이 `정말 지우기`로 바뀐다. 5초 안에 다시 누르면 지워진다. 더블클릭은 한 번 누른 것으로 친다. 환경 변수와 env 파일의 키는 지우지 않는다.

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
| 1 | 빈 세트에서 브라우저 User Library > Presets > Audio Effects > Max Audio Effect > Claude Panel을 아무 트랙에 올린다 | 3초 안에 상태 줄이 `ready 56 tools claude-opus-5-5 high key keychain`. 키를 아직 넣지 않았으면 끝이 `key missing`. Max Console에 "can't find agent.js"가 없고, `node vXX` 줄의 버전이 18 이상 |
| 2 | `Open chat`을 누른다 | 채팅 창이 뜬다. 안 뜨면 `Browser`로 기본 브라우저에서 열리는지 본다 |
| 3 | "템포 100으로 바꿔줘" | 도구 칩 `set_session_state {tempo: 100}`이 보이고 Live 템포가 100이 된다. 상단 비용이 0보다 크다. 두 번째 메시지부터 캐시 읽기 토큰이 0보다 크다(툴팁) |
| 4 | "Drums라는 MIDI 트랙 만들어줘" → "Drums 트랙 지워줘" | 생성은 확인 없이 된다. 삭제는 확인 카드가 뜬다. **거부**하면 트랙이 남는다. 다시 요청해 **실행**하면 지워지고, Cmd+Z 한 번에 돌아온다 |
| 4a | "Drums 트랙 지워줘"를 보내고, 확인 카드가 뜰 때까지 입력창에 다음 메시지를 계속 친다. 카드가 뜬 뒤 Space와 Enter도 누른다 | 카드가 화면에 보이지만 커서는 입력창에 그대로 있다. 삭제는 실행되지 않고 카드가 `실행`/`거부`를 기다린다(Enter로 보낸 글은 "대기 1"이 된다) |
| 5 | "92 BPM 붐뱁 8마디 비트 스케치해줘" 도중 `Stop` | 턴이 멈추고 다음 입력을 받는다 |
| 5a | 긴 작업 도중 입력창에 메시지를 쓰고 Enter, 다른 메시지는 `지금 보내기` | Enter로 보낸 것은 입력창 위 "대기 1"로 남았다가 작업이 끝나면 이어서 실행된다. `지금 보내기`는 진행 중인 작업을 멈추고 바로 실행된다. 대기 중에 `Stop`을 누르면 대기 메시지가 입력창으로 돌아온다 |
| 6 | 장치를 지운다 | 5초 안에 `pgrep -f "ableton-cc-mcp --http"` 결과가 비어 있다 |
| 7 | 패널을 다시 올린 채 Claude Code에서 `bridge_status` | 양쪽 모두 응답한다 |
| 8 | `~/Library/Logs/ableton-cc/panel.log`, Max Console, Live `Log.txt`를 본다 | 키 문자열(`sk-ant`)이 없고 빨간 오류가 없다 |

아래 9~14는 키 입력 확인이다. 9, 10, 12, 13은 저장한 키를 지우거나 바꾼다. 키를 다시 넣을 수 있을 때만 한다. 못 하면 건너뛰고 그렇게 적는다.

| # | 할 일 | 통과 기준 |
|---|---|---|
| 9 | 키가 저장된 상태에서 채팅 창의 `API 키`를 누른다. `저장한 키 지우기`를 한 번 누르고 6초 기다린다. 다시 한 번 누르고 `정말 지우기`를 누른다 | 한 번 누른 것으로는 지워지지 않는다. 두 번째에 상태가 `key missing`이 된다. 터미널에서 `security find-generic-password -s ableton-cc`의 종료 코드가 44다 |
| 10 | 장치를 지우고 다시 올린 뒤 `Open chat`을 누른다 | 상태가 `key missing`이다. 키 설정이 열려 있다. 커서가 키 입력란으로 저절로 가지 않는다 |
| 11 | 키 입력란에 키를 넣고 `저장`을 누른다. 넣는 방법 셋을 각각 해 본다(타자, Cmd+V, 키 설정의 `붙여넣기`) | 입력란이 비고 "저장했습니다"가 보인다. 장치를 다시 올리지 않아도 상태가 `key keychain`이 된다. 붙여 넣은 글이 채팅 입력창에 들어가지 않는다. "템포 100으로 바꿔줘"가 동작한다. Keychain 대화상자가 떴는지 적는다 |
| 12 | 아무 영문자 30자를 키로 저장하고 "템포 90으로 바꿔줘"를 보낸다. 그다음 올바른 키를 저장하고 같은 메시지를 다시 보낸다 | 틀린 키에서는 "API 키가 거부되었습니다(401)"가 보인다. 올바른 키를 저장한 뒤에는 동작한다. 앞의 대화가 창에 남아 있다 |
| 13 | 체크 9처럼 키를 지운다. 터미널에서 `security add-generic-password -s ableton-cc -a "$USER" -w`로 키를 넣는다. 장치를 그대로 두고 메시지를 보낸다. 그다음 키 설정에서 같은 키를 다시 저장한다 | 메시지가 동작하고 상태가 `key keychain`이 된다. 다시 저장했을 때 "저장했습니다"가 보인다 |
| 14 | 체크 8을 다시 한다(`panel.log`, Max Console, `Log.txt`) | 키 문자열이 없다. 체크 12에서 넣은 30자도 없다 |

결과는 `docs/api-findings.md`의 Phase 5 절에 적는다. 적을 것: Node 버전, 검색 경로, 창이 열렸는지, Keychain 프롬프트, 캐시 적중, 실제 턴 비용, Keychain에 쓸 때 대화상자가 떴는지, jweb에서 타자와 붙여넣기가 됐는지.

## 3. 문제 해결

- **채팅 창에 `jweb`이라는 글자만 보인다:** 장치 옆에 `agent.js`가 없다. 에이전트가 채팅 화면의 주소를 보내므로, 에이전트가 없으면 창이 비어 있다. 1절의 빌드와 `install.sh`를 실행한다. 그다음 장치를 지우고 다시 올린다. 0.2.0까지의 `install.sh`는 에이전트를 빌드하지 않아도 장치를 복사했다.
- **상태 `key missing`:** 채팅 창의 `API 키`에서 키를 넣는다. 터미널이나 env 파일로 넣었으면 메시지를 다시 보낸다. 장치를 다시 올리지 않는다.
- **동작하는 키를 터미널에서 다른 키로 바꿨을 때:** 패널은 옛 키를 계속 쓴다. 키 설정에서 새 키를 저장하거나 장치를 다시 올린다.
- **`API 키가 거부되었습니다(401)`:** 키 설정에서 키를 다시 넣는다. 그 뒤 메시지를 다시 보낸다. 거부된 메시지는 대화 기록에서 빠져 있다.
- **`Keychain에 쓰지 못했습니다`:** 터미널 명령이나 env 파일로 키를 넣는다.
- **`새 키가 Keychain에서 읽히지 않습니다`:** 이름이 `ableton-cc`이고 계정이 다른 옛 항목이 먼저 읽히는 경우다. 쓰는 키는 바뀌지 않았다. Keychain 접근 앱에서 `ableton-cc` 항목이 둘 이상인지 확인한다.
- **`MCP server not reachable`:** 다른 터미널에서 `bash scripts/panel_server.sh`로 서버를 직접 띄워 본다. `ABLETON_CC_ROOT`, `ABLETON_CC_UV`가 env 파일에 있는지 확인한다(`install.sh`가 넣는다).
- **`not the ableton server (health proof mismatch)`:** 8765 포트를 다른 프로세스가 쓰고 있다. 토큰은 보내지 않았다. `lsof -nP -iTCP:8765 -sTCP:LISTEN`으로 확인해 끄거나, env 파일에서 `ABLETON_CC_HTTP_PORT`를 바꾼다.
- **`bridge down`:** Live 설정에서 Control Surface가 ClaudeBridge로 돼 있는지 본다.
- **Claude Code와 동시 사용:** 두 쪽이 동시에 세트를 바꾸면 undo 단계가 섞일 수 있다. 한 번에 한 쪽만 쓴다.
