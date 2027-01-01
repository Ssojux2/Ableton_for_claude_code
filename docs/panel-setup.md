# Claude Panel 설치와 확인

Live 안에서 Claude(기본 Opus 5.6, effort high)와 대화하며 세트를 조작하는 M4L 장치다. 설계는 `docs/design/phase-5.md`에 있다.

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
| `ABLETON_CC_MODEL` | `claude-opus-5-6` |
| `ABLETON_CC_EFFORT` | `high` |
| `ABLETON_CC_HTTP_PORT` | `8765` |
| `ABLETON_CC_MAX_ITER` | `0` (턴당 도구 반복 한도 없음. Claude Code와 같다) |
| `ABLETON_CC_COMPACT_AT` | `150000` (입력 토큰이 이만큼이면 서버가 앞 대화를 요약한다. 최소 50000) |
| `ABLETON_CC_FALLBACKS` | `1` (`0`이면 끔) |
| `ABLETON_CC_NODE` | 자동 (`Update` 버튼이 빌드에 쓰는 `node`의 전체 경로) |
| `ABLETON_CC_NPM` | 자동 (`Update` 버튼이 의존성 설치에 쓰는 `npm`의 전체 경로) |

`node`나 `npm`을 `nvm`처럼 버전마다 경로가 다른 도구로 설치했으면 뒤의 두 줄을 적는다. 자동으로 찾는 곳에는 그 경로가 없다.

## 2. Live에서 확인 (체크리스트)

장치 화면의 표시 영역에는 상태, 비용, 모델이 나온다. 상태 앞의 점은 네 가지 색이다.

| 점 | 상태 |
|---|---|
| 초록 | `Ready` |
| 주황 | `Working…`(답하는 중), `Updating…`(업데이트 중) |
| 회색 | `Starting…`, `Connecting…` |
| 빨강 | `Live bridge down`, `MCP server down`, `No API key`, `Node too old` |

지금 쓰는 키가 어디서 왔는지는 장치가 아니라 채팅 창에 나온다. 모델 줄이 길면 끝이 `…`로 잘린다. 잘리지 않은 글은 채팅 창에 있다.

| # | 할 일 | 통과 기준 |
|---|---|---|
| 1 | 빈 세트에서 브라우저 User Library > Presets > Audio Effects > Max Audio Effect > Claude Panel을 아무 트랙에 올린다 | 3초 안에 장치의 점이 초록색이 되고 그 옆이 `Ready`, 아래 줄이 `claude-opus-5-6 · high · 56 tools`. 키를 아직 넣지 않았으면 점이 빨간색이고 `No API key`. Max Console에 "can't find agent.js"가 없고, `node vXX` 줄의 버전이 18 이상 |
| 1a | 장치 화면을 본다 | 글자가 잘리거나 겹치지 않는다. 위에서부터 표시 영역, 버튼 두 줄, 가는 회색 선, 업데이트 줄과 `Update` 버튼이 보인다. 버튼의 바탕은 한 가지 색이다. 주황색 버튼은 `Open chat` 하나다. Live의 테마를 밝은 것으로 바꿔도 글자가 읽힌다 |
| 2 | `Open chat`을 누른다 | 채팅 창이 뜬다. 안 뜨면 `Browser`로 기본 브라우저에서 열리는지 본다 |
| 3 | "템포 100으로 바꿔줘" | 도구 칩 `set_session_state {tempo: 100}`이 보이고 Live 템포가 100이 된다. 상단 비용이 0보다 크다. 두 번째 메시지부터 캐시 읽기 토큰이 0보다 크다(툴팁) |
| 4 | "Drums라는 MIDI 트랙 만들어줘" → "Drums 트랙 지워줘" | 생성은 확인 없이 된다. 삭제는 확인 카드가 뜬다. **거부**하면 트랙이 남는다. 다시 요청해 **실행**하면 지워지고, Cmd+Z 한 번에 돌아온다 |
| 4a | "Drums 트랙 지워줘"를 보내고, 확인 카드가 뜰 때까지 입력창에 다음 메시지를 계속 친다. 카드가 뜬 뒤 Space와 Enter도 누른다 | 카드가 화면에 보이지만 커서는 입력창에 그대로 있다. 삭제는 실행되지 않고 카드가 `실행`/`거부`를 기다린다(Enter로 보낸 글은 "대기 1"이 된다) |
| 5 | "92 BPM 붐뱁 8마디 비트 스케치해줘" 도중 `Stop` | 도는 동안 장치의 점이 주황색이고 `Working…`이다. 턴이 멈추고 다음 입력을 받는다. 장치가 `Ready`로 돌아온다 |
| 5a | 긴 작업 도중 입력창에 메시지를 쓰고 Enter, 다른 메시지는 `지금 보내기` | Enter로 보낸 것은 입력창 위 "대기 1"로 남았다가 작업이 끝나면 이어서 실행된다. `지금 보내기`는 진행 중인 작업을 멈추고 바로 실행된다. 대기 중에 `Stop`을 누르면 대기 메시지가 입력창으로 돌아온다 |
| 6 | 장치를 지운다 | 5초 안에 `pgrep -f "ableton-cc-mcp --http"` 결과가 비어 있다 |
| 7 | 패널을 다시 올린 채 Claude Code에서 `bridge_status` | 양쪽 모두 응답한다 |
| 8 | `~/Library/Logs/ableton-cc/panel.log`, Max Console, Live `Log.txt`를 본다 | 키 문자열(`sk-ant`)이 없고 빨간 오류가 없다 |

아래 9~14는 키 입력 확인이다. 9, 10, 12, 13은 저장한 키를 지우거나 바꾼다. 키를 다시 넣을 수 있을 때만 한다. 못 하면 건너뛰고 그렇게 적는다.

| # | 할 일 | 통과 기준 |
|---|---|---|
| 9 | 키가 저장된 상태에서 채팅 창의 `API 키`를 누른다. `저장한 키 지우기`를 한 번 누르고 6초 기다린다. 다시 한 번 누르고 `정말 지우기`를 누른다 | 한 번 누른 것으로는 지워지지 않는다. 두 번째에 채팅 창의 상태가 `key missing`이 되고 장치가 `No API key`가 된다. 터미널에서 `security find-generic-password -s ableton-cc`의 종료 코드가 44다 |
| 10 | 장치를 지우고 다시 올린 뒤 `Open chat`을 누른다 | 장치가 `No API key`이고 채팅 창의 상태가 `key missing`이다. 키 설정이 열려 있다. 커서가 키 입력란으로 저절로 가지 않는다 |
| 11 | 키 입력란에 키를 넣고 `저장`을 누른다. 넣는 방법 셋을 각각 해 본다(타자, Cmd+V, 키 설정의 `붙여넣기`) | 입력란이 비고 "저장했습니다"가 보인다. 장치를 다시 올리지 않아도 채팅 창의 상태가 `key keychain`이 되고 장치가 `Ready`가 된다. 붙여 넣은 글이 채팅 입력창에 들어가지 않는다. "템포 100으로 바꿔줘"가 동작한다. Keychain 대화상자가 떴는지 적는다 |
| 12 | 아무 영문자 30자를 키로 저장하고 "템포 90으로 바꿔줘"를 보낸다. 그다음 올바른 키를 저장하고 같은 메시지를 다시 보낸다 | 틀린 키에서는 "API 키가 거부되었습니다(401)"가 보인다. 올바른 키를 저장한 뒤에는 동작한다. 앞의 대화가 창에 남아 있다 |
| 13 | 체크 9처럼 키를 지운다. 터미널에서 `security add-generic-password -s ableton-cc -a "$USER" -w`로 키를 넣는다. 장치를 그대로 두고 메시지를 보낸다. 그다음 키 설정에서 같은 키를 다시 저장한다 | 메시지가 동작하고 채팅 창의 상태가 `key keychain`이 된다. 다시 저장했을 때 "저장했습니다"가 보인다 |
| 14 | 체크 8을 다시 한다(`panel.log`, Max Console, `Log.txt`) | 키 문자열이 없다. 체크 12에서 넣은 30자도 없다 |

아래 15~22는 `Update` 버튼 확인이다(4절). 버튼은 `main` 브랜치에서만 동작한다. 먼저 4절의 "처음 한 번"을 한다. 시험용으로 받은 다른 폴더를 `ABLETON_CC_ROOT`로 쓰지 않는다. `install.sh`가 Remote Script의 연결을 그 폴더로 바꾼다.

| # | 할 일 | 통과 기준 |
|---|---|---|
| 15 | 장치를 다시 올린다 | 맨 아래 줄에 `Version <7자>`와 `Update` 버튼이 보인다. 7자가 `git rev-parse --short=7 HEAD`와 같다 |
| 16 | `Update`를 누른다(받을 것이 없는 상태) | 몇 초 안에 `Latest version · <7자>`. 대화가 그대로 있다. `panel.log`에 빌드와 설치 기록이 없다 |
| 17 | 다른 clone이나 GitHub에서 에이전트 소스(`m4l/ClaudePanel/agent/src/`)를 조금 고친 커밋을 `main`에 올린다. 패널에 메시지를 하나 보낸 뒤 `Update`를 누른다 | 업데이트 줄이 `Fetching…` → … → `Restarting…`으로 바뀐다. 그동안 장치의 상태는 `Updating…`이다. 20초 안에 `Ready`와 `56 tools`가 보이고 업데이트 줄이 `Updated to <새 7자>`다. 직접 할 일이 있으면 뒤에 `· see chat`이 붙는다. 채팅 창이 다시 열리고 업데이트 상자에 옛 커밋, 새 커밋, 커밋 제목이 있다. 앞의 대화는 없다. 채팅 창 위쪽의 커밋이 새 것이다 |
| 18 | 17 뒤에 터미널에서 `git status --short`, `pgrep -f "ableton-cc-mcp --http"` | 추적 파일에 바뀐 것이 없다. 서버 프로세스가 하나다 |
| 19 | 긴 작업을 시키고 도는 중에 `Update`를 누른다 | `Not updated: a chat turn is running`. 작업이 계속된다 |
| 20 | 터미널에서 `git switch -c tmp-check`를 한 뒤 누른다. `git switch main`과 `git branch -d tmp-check`로 되돌린다 | `Not updated: repo is not on main`. 채팅 창에 브랜치 이름과 명령이 보인다. HEAD가 그대로다 |
| 21 | 추적 파일 하나에 빈 줄을 더하고 누른다. 그 뒤 되돌린다 | `Not updated: local file changes`. 그 파일 이름이 보인다. 파일이 그대로다 |
| 22 | `panel.log`, Max Console을 본다 | 키 문자열과 인증 정보가 없다. `panel.log`에 단계마다 한 줄이 있다. Max Console에 커밋 제목이 없다 |

17에서 업데이트 줄이 `Update failed: reload device`면 재시작이 옛 에이전트를 읽은 것이다. 결과를 `docs/api-findings.md`의 "패널 Update 버튼" 절에 적는다.

키 입력까지의 결과는 `docs/api-findings.md`의 Phase 5 절에 적는다. 적을 것: Node 버전, 검색 경로, 창이 열렸는지, Keychain 프롬프트, 캐시 적중, 실제 턴 비용, Keychain에 쓸 때 대화상자가 떴는지, jweb에서 타자와 붙여넣기가 됐는지.

## 3. 문제 해결

- **채팅 창에 `jweb`이라는 글자만 보인다:** 장치 옆에 `agent.js`가 없다. 에이전트가 채팅 화면의 주소를 보내므로, 에이전트가 없으면 창이 비어 있다. 1절의 빌드와 `install.sh`를 실행한다. 그다음 장치를 지우고 다시 올린다. 0.3.0까지의 `install.sh`는 에이전트를 빌드하지 않아도 장치를 복사했다.
- **장치가 `No API key`이거나 채팅 창의 상태가 `key missing`이다:** 채팅 창의 `API 키`에서 키를 넣는다. 터미널이나 env 파일로 넣었으면 메시지를 다시 보낸다. 장치를 다시 올리지 않는다.
- **동작하는 키를 터미널에서 다른 키로 바꿨을 때:** 패널은 옛 키를 계속 쓴다. 키 설정에서 새 키를 저장하거나 장치를 다시 올린다.
- **`API 키가 거부되었습니다(401)`:** 키 설정에서 키를 다시 넣는다. 그 뒤 메시지를 다시 보낸다. 거부된 메시지는 대화 기록에서 빠져 있다.
- **`Keychain에 쓰지 못했습니다`:** 터미널 명령이나 env 파일로 키를 넣는다.
- **`새 키가 Keychain에서 읽히지 않습니다`:** 이름이 `ableton-cc`이고 계정이 다른 옛 항목이 먼저 읽히는 경우다. 쓰는 키는 바뀌지 않았다. Keychain 접근 앱에서 `ableton-cc` 항목이 둘 이상인지 확인한다.
- **장치가 `MCP server down`이거나 채팅 창에 `MCP server not reachable`이 보인다:** 다른 터미널에서 `bash scripts/panel_server.sh`로 서버를 직접 띄워 본다. `ABLETON_CC_ROOT`, `ABLETON_CC_UV`가 env 파일에 있는지 확인한다(`install.sh`가 넣는다).
- **`not the ableton server (health proof mismatch)`:** 8765 포트를 다른 프로세스가 쓰고 있다. 토큰은 보내지 않았다. `lsof -nP -iTCP:8765 -sTCP:LISTEN`으로 확인해 끄거나, env 파일에서 `ABLETON_CC_HTTP_PORT`를 바꾼다.
- **장치가 `Node too old`다:** Max에 들어 있는 Node가 18보다 낮다. Max Console의 `node vXX` 줄에서 버전을 본다.
- **장치가 `Live bridge down`이거나 채팅 창의 상태에 `bridge down`이 보인다:** Live 설정에서 Control Surface가 ClaudeBridge로 돼 있는지 본다. 고친 뒤 메시지를 보내면 연결을 다시 확인하고 표시가 바뀐다.
- **업데이트 줄이 `Restarting…`에서 20초 넘게 멈춘다:** 장치를 지우고 브라우저에서 다시 올린다.
- **업데이트 줄이 `Not updated: …`나 `Update failed: …`다:** `Open chat`을 누른다. 업데이트 상자에 까닭과 할 일이 있다. 4절의 표에도 있다.
- **Claude Code와 동시 사용:** 두 쪽이 동시에 세트를 바꾸면 undo 단계가 섞일 수 있다. 한 번에 한 쪽만 쓴다.

## 4. 업데이트

장치의 `Update` 버튼을 누르면 레포를 `origin`의 `main`까지 올리고 패널을 새 버전으로 다시 시작한다. 진행은 버튼 왼쪽의 업데이트 줄에 영어로 나온다. 결과와 할 일은 채팅 창 위쪽의 업데이트 상자에 나온다. 설계는 `docs/design/panel-update.md`에 있다.

### 버튼이 하는 일

1. 시작해도 되는지 본다. 브랜치, 고친 파일, Remote Script의 연결을 확인한다.
2. `origin`의 `main`을 받아 fast-forward한다. 로컬 커밋이나 고친 파일을 지우지 않는다.
3. 패널의 의존성이 바뀌었으면 `npm ci --ignore-scripts`로 다시 설치한다. 그다음 에이전트를 빌드한다.
4. `scripts/install.sh`를 실행한다. 새 에이전트가 이 장치의 폴더에 들어갔는지 확인한다.
5. 에이전트를 다시 시작한다. 바뀐 커밋과 직접 할 일을 채팅 창에 보여 준다.

이미 최신이면 1번과 받기까지만 하고 `Latest version`으로 끝난다. 중간에 실패하면 고친 뒤 다시 누른다. 남은 단계부터 이어서 한다.

- 다시 시작하면 대화와 세션 비용 표시가 지워진다. 이미 최신이면 지워지지 않는다.
- 기본 브라우저에 열어 둔 채팅 탭은 주소가 바뀌어 끊긴다. 장치의 `Browser`를 다시 누른다.
- 업데이트하는 동안에는 메시지를 보낼 수 없다.
- 업데이트는 사용자가 장치의 버튼을 누를 때만 시작된다. 모델의 도구와 채팅 창에는 이 기능이 없다.

### 버튼이 하지 않는 일

아래는 직접 한다. 필요한 것은 업데이트 상자의 "직접 할 일"에 나온다.

- 바뀐 장치를 세트에 다시 올리기(Claude Panel, AV 장치, Claude MIDI)
- Remote Script가 바뀌었을 때 새 세트 열기. `config.py`가 바뀌었으면 Live 다시 시작하기
- 패널이 띄우지 않은 MCP 서버를 끄고 다시 띄우기
- 열려 있는 Claude Code 세션에서 `/reload-plugins` 실행하기
- 같은 세트에 올린 다른 Claude Panel 장치를 다시 시작하기

### 멈추는 경우

`Not updated`로 끝나면 바뀐 것이 없다.

| 업데이트 줄 | 까닭 | 할 일 |
|---|---|---|
| `Not updated: a chat turn is running` | 대화가 진행 중이다 | 끝나거나 `Stop`을 누른 뒤 다시 누른다 |
| `Not updated: repo path unknown` | 레포 위치를 모른다 | 레포 폴더에서 `bash scripts/install.sh`를 실행하고 장치를 다시 올린다 |
| `Not updated: git not found` | `git`이 없다 | 터미널에서 `xcode-select --install`을 실행한다 |
| `Not updated: not a git checkout` | git으로 받은 폴더가 아니다 | README의 업데이트 절 B를 따른다 |
| `Not updated: repo is not on main` | 다른 브랜치다 | 터미널에서 `git switch main`을 실행한 뒤 다시 누른다 |
| `Not updated: local file changes` | 추적 파일에 고친 것이 있다 | 커밋하거나 되돌린 뒤 다시 누른다 |
| `Not updated: another checkout is installed` | Live의 Remote Script가 다른 폴더를 가리킨다 | 이 레포를 쓰려면 여기서 `bash scripts/install.sh`를 직접 실행한다 |
| `Not updated: Remote Script is a copy` | Remote Script가 복사로 설치돼 있다 | `git pull`, `npm --prefix m4l/ClaudePanel/agent run build`, `bash scripts/install.sh --copy`를 차례로 실행하고 장치를 다시 올린다 |
| `Not updated: diverged from origin` | 로컬의 `main`과 `origin/main`이 갈라졌다 | 로컬에 지킬 커밋이 없으면 `git fetch origin`과 `git reset --hard origin/main`을 실행한다. 로컬에만 있는 커밋과 고친 추적 파일이 사라진다 |

`Update failed`로 끝나면 어느 단계인지 뒤에 나온다. `fetch`와 `merge`에서는 레포가 그대로다. 다만 `merge`가 도중에 끊겼으면 레포가 중간 상태일 수 있다. 그때는 업데이트 상자가 알려 준다. `npm`, `build`, `install`에서는 레포만 새 버전이고 패널은 옛 버전으로 돈다. `verify`, `restart`, `reload device`는 새 에이전트가 아직 쓰이지 않는다는 뜻이다. 업데이트 상자의 안내를 따른다.

손으로 하려면 레포 폴더에서 차례로 실행한다. 그다음 장치를 지우고 다시 올린다.

```bash
git pull
```

```bash
npm --prefix m4l/ClaudePanel/agent ci
```

```bash
npm --prefix m4l/ClaudePanel/agent run build
```

```bash
bash scripts/install.sh
```

### 처음 한 번

`Update` 버튼이 없는 옛 장치를 쓰고 있으면 첫 업데이트는 위의 네 명령으로 한다. 장치를 지우고 브라우저에서 다시 올린 뒤 `Update` 버튼과 `Version <7자>`가 보이면 된다.

2027-01-01에 `main`의 히스토리를 다시 썼다. 그 전에 받은 레포에서는 `git pull`이 "divergent branches"로 멈춘다. 그때는 `git pull` 대신 아래 둘을 실행한다. 로컬에만 있는 커밋과 고친 추적 파일이 사라진다.

```bash
git fetch origin
```

```bash
git reset --hard origin/main
```

### 네트워크에서 받은 코드

버튼은 네트워크에서 받은 코드를 실행한다. fast-forward 뒤에 도는 `build.mjs`, `install.sh`, 새 `agent.js`는 방금 `origin`에서 받은 것이다. `npm ci`가 받은 esbuild도 빌드에서 실행된다. 그래서 이 레포의 `origin`의 `main`에 쓸 수 있는 사람은 이 컴퓨터에서 사용자 권한으로 코드를 실행할 수 있다. 손으로 `git pull` 뒤 `install.sh`를 실행하는 것과 같은 신뢰다. 다른 점은 검토 없이 한 번의 클릭으로 일어난다는 것이다. 받기 전에 내용을 보고 싶으면 터미널에서 `git fetch origin`과 `git log -p main..origin/main`을 먼저 실행한다.

`npm`과 빌드에 넘기는 환경 변수에는 API 키가 없다. 커밋 제목과 파일 이름은 채팅 창에만 나온다. Max Console에는 나오지 않는다.
