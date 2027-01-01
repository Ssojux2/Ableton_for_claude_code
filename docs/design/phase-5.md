# Phase 5 상세 설계 — Live 패널 (Claude Panel)

작성: fable-planner, 2026-10-23. 구현: Opus 5.5(high). 기준: `docs/PLAN.md` 4절·Phase 5, `docs/design/av-1.md` 5절(생성 파이프라인), `docs/api-findings.md` AV 절(`.amxd` 직접 생성, symlink 미지원, shortname), 현재 코드(MCP 도구 56개, mcp 2.3.0, `m4l/gen/build.py`·`maxpat.py`, `scripts/install.sh`).
산출물: (1) MCP 서버 HTTP 모드, (2) M4L 장치 `Claude Panel`(`m4l/ClaudePanel/`, AV 파이프라인으로 생성), (3) node.script 에이전트(TypeScript, esbuild 단일 번들), (4) 채팅 UI(HTML 한 파일), (5) 테스트(pytest·node --test)와 Live 체크리스트, (6) `docs/panel-setup.md`.

개정: 2026-12-31, 채팅 창에서 키를 넣는 기능과 실행 중 키 교체(10절). 이 개정으로 결정 9번, 4.2, 4.6, 4.7, 5, 6.2, 6.4, 7, 9절의 키 관련 문장이 바뀌었다.

개정: 2027-01-02, 장치 화면을 다시 설계했다(상태 영역, 버튼 두 줄, 업데이트 줄). 이 문서의 장치 화면 좌표, 버튼 수, `route` 글, 상태 줄의 예(`ready 56 tools …`)는 옛것이다. 지금 기준은 `m4l/spec/claude_panel.py`와 `docs/progress.md`의 "패널 장치 화면 다시 설계"다. 에이전트는 장치에 `state`, `label`, `status`를 보내고, 키의 출처는 채팅 창에만 나온다.

목표: **Live 안에서 "템포 100으로 바꿔줘"를 치면 Opus 5.5가 같은 56개 MCP 도구로 세트를 바꾸고, 파괴 도구는 패널에서 확인 버튼을 눌러야 실행되며, 턴·세션 비용이 보인다.** Claude Code는 계속 stdio를 쓴다. Remote Script는 바꾸지 않는다.

기본 사용법은 Live 밖의 Claude Code다. 이때는 Anthropic API 키가 필요 없다. 패널은 선택 사항이다. 패널만 사용자 자신의 API 키로 동작한다.

## 0. 핵심 결정

1. **도구는 MCP 서버 한 곳.** 같은 `create_server()` 객체를 `--http`로 띄워 127.0.0.1:8765 `/mcp`에서 streamable HTTP로 낸다. 패널은 MCP 클라이언트로 붙어 `tools/list`를 Claude 도구 정의로 바꾼다. 패널 전용 로컬 도구는 `read_skill` 하나뿐이다.
2. **HTTP 인증은 bridge 토큰 재사용.** 모든 요청에 `Authorization: Bearer <~/.config/ableton-cc/token>`을 요구한다(없거나 틀리면 401). 바인딩은 127.0.0.1 고정이고 `--host`는 loopback 외 값을 거부한다. 다른 로컬 앱은 토큰 파일(0600)을 읽지 못하므로 Live를 조종할 수 없다.
3. **HTTP 서버는 패널이 필요할 때 띄운다.** 에이전트가 `GET /health`로 확인하고 없으면 `uv run --directory $ABLETON_CC_ROOT/mcp_server ableton-cc-mcp --http --exit-with-stdin`을 spawn한다. 서버는 stdin이 닫히면(장치 제거·Live 종료) 스스로 끝난다. launchd는 쓰지 않는다. 수동 실행용 `scripts/panel_server.sh`를 둔다.
4. **UI 경로: jweb ↔ node.script는 Max 메시지가 아니라 WebSocket이다.** node.script가 127.0.0.1의 임시 포트에서 `index.html`을 서빙하고 같은 포트로 WebSocket을 연다. Max 메시지로는 URL 한 개(`url http://127.0.0.1:<port>/?k=<nonce>`)와 상태·비용 숫자만 오간다. 이유: Max 메시지는 공백·쉼표·세미콜론·`$`를 토큰으로 해석해 채팅 텍스트를 깨뜨린다. WebSocket은 핸드셰이크에 nonce를 요구해 다른 로컬 앱이 붙지 못한다.
5. **채팅 창은 subpatcher 플로팅 창.** 장치 뷰(169 px)에는 상태 두 줄과 버튼 4개(`Open chat`, `Browser`, `New chat`, `Stop`)만 두고, `[p claude_chat]` 안의 `jweb`을 `pcontrol open`으로 띄운다. [미검증] Live 안에서 subpatcher 창이 열리는지. 실패하면 `Browser` 버튼(node가 `open <url>`)으로 같은 UI를 기본 브라우저에서 쓴다. UI는 어차피 웹 페이지라 두 경로가 동일하다.
6. **런타임 파일은 `agent.js` 하나.** esbuild가 SDK·`ws`·UI HTML·스킬 MD까지 `dist/agent.js`(CJS)에 넣는다. 장치 폴더에서 `npm install`은 하지 않는다. `.amxd`는 `m4l/gen/build.py`가 생성한다(Max에서 저장하지 않는다).
7. **안전 정책은 `.claude/settings.json`을 거울처럼 따른다.** `policy.json`의 `confirm` 목록(= settings `ask` 7개)과 `destructiveHint`가 true인 도구는 확인 버튼, `readOnlyHint`는 자유, 나머지 쓰기는 자유(UI 체크박스 "모든 쓰기 확인"을 켜면 확인). pytest가 `policy.json == settings ask`를 고정한다.
8. **모델 호출 규칙(Opus 5.5)**: `thinking` 키를 보내지 않는다(비활성화 불가). `output_config.effort`는 항상 명시(기본 `high`). `tool_choice: {type: "auto"}`만. 스트리밍 + `finalMessage()`. `stop_reason`을 먼저 본다. `fallbacks: "default"` + 베타 헤더 `server-side-fallback-2026-07-01` 기본 켬. 기록은 덧붙이기만 하고 thinking 블록은 그대로 돌려보낸다. 병렬 tool_use의 결과는 user 메시지 하나에 담는다. **SDK 필드명·이벤트명은 코딩 전에 claude-api 스킬의 `typescript/` 문서로 확인한다**(7절).
9. API 키는 환경 변수 `ANTHROPIC_API_KEY` → Keychain(`security find-generic-password -s ableton-cc -w`) → `~/.config/ableton-cc/env`의 `ANTHROPIC_API_KEY` 순서로 읽는다. 사용자는 키를 채팅 창의 키 설정에서 넣을 수 있다. 이때 키는 페이지에서 에이전트로만 간다(WebSocket). 에이전트는 키를 Keychain에 저장한다. 에이전트는 키를 페이지로 돌려보내지 않는다. 페이지가 받는 것은 출처(`keySource`: `env|keychain|file|missing`)와 Keychain에 저장한 키가 있는지(`keyStored`)뿐이다. 키는 로그·대화 기록·Max 메시지·Max 콘솔·`.amxd`·Live 세트·레포에 나오지 않는다. 자세한 내용은 10절이다.
10. 새 MCP 도구 없음(56 유지). Remote Script·`config.py` 변경 없음.

## 1. 파일 배치

```
mcp_server/src/ableton_cc/http.py          신규: build_http_app(), run_http(), stdin 감시 (2절)
mcp_server/src/ableton_cc/server.py        main()에 argparse(--http, --port, --host, --exit-with-stdin). create_server()·stdio 경로 불변
mcp_server/tests/test_http_mode.py         신규 (6.1)
m4l/spec/claude_panel.py                   신규: 장치 spec (3절)
m4l/ClaudePanel/policy.json                {"confirm": [...7개]}
m4l/ClaudePanel/ui/index.html              채팅 UI(HTML+CSS+JS 한 파일, 외부 리소스 없음)
m4l/ClaudePanel/agent/{package.json, tsconfig.json, build.mjs, src/*.ts, test/*.test.ts}   (4절)
m4l/ClaudePanel/dist/agent.js              빌드 산출물(gitignore). Claude Panel.amxd·.maxpat은 git에 넣는다(AV와 같음)
m4l/tests/test_panel_build.py              신규 (6.3)
scripts/panel_server.sh                    신규: exec uv run --directory "$ROOT/mcp_server" ableton-cc-mcp --http "$@"
docs/panel-setup.md                        사용자 설치·확인 안내(키 등록, 빌드, 체크리스트 6.4)
.gitignore                                 + m4l/ClaudePanel/dist/, m4l/ClaudePanel/agent/node_modules/
```

**공유 파일(AV 트랙 소유) 변경 — 추가만 한다:**
- `scripts/install.sh`: `M4L_DEVICES`에 두 줄 추가 `"ClaudePanel/Claude Panel.amxd|Audio Effects/Max Audio Effect/Claude Panel"`, `"ClaudePanel/dist/agent.js|Audio Effects/Max Audio Effect/Claude Panel"`(기존 복사 루프가 하위 폴더도 처리한다). 루프 앞에 `dist/agent.js`가 없으면 그 두 항목을 건너뛰고 "build the panel: npm --prefix m4l/ClaudePanel/agent run build"를 출력하는 가드. 토큰 블록 뒤에 env 파일 블록: `$CONF_DIR/env`를 0600으로 만들고 `ABLETON_CC_ROOT=$ROOT`, `ABLETON_CC_UV=$(command -v uv)` 줄이 없을 때만 덧붙인다(기존 값은 건드리지 않는다). `--uninstall`은 기존 루프가 처리한다.
- `m4l/gen/extract_objects.py` `NAMES`: `"jweb", "node.script", "textbutton", "pcontrol", "inlet", "outlet"` 추가 → `objects.json` 재생성. 추출이 안 되는 항목은 `maxpat._layout` 규칙으로 보강: `node.script` (1, 2, ["", ""]), `jweb` (1, 2, ["", ""]), `inlet` (0, 1), `outlet` (1, 0). [미검증] 실제 outlet 수 — `extract_objects.py` 결과가 우선이다.
- `m4l/gen/maxpat.py`: 메서드 두 개 추가. `Patcher.ui(maxclass, pos, size, presentation=None, **attrs)`(newobj가 아닌 UI 박스. `textbutton`은 `objects.json`의 inlet/outlet 수를 쓴다) 와 `Patcher.subpatcher(name, child, pos)`(`{"maxclass": "newobj", "text": f"p {name}", "patcher": child.to_dict()["patcher"], numinlets = child 안 inlet 수, numoutlets = outlet 수}`; child dict에서 `project`·`devicewidth` 키는 뺀다). 기존 메서드·출력은 바꾸지 않는다.
- `m4l/tests/test_build.py` `test_every_object_is_known`: `"patcher" in b` 인 박스는 건너뛴다(한 줄). 그 외 기존 테스트는 그대로 패널에도 적용된다(`test_parameters_dict_matches_live_boxes`는 파라미터 0개로 통과, `test_device_view_fits_live_height`가 패널 뷰도 검사).

## 2. MCP 서버 HTTP 모드

### 2.1 CLI
`ableton-cc-mcp` (인자 없음) = stdio, 지금과 동일(`.mcp.json` 불변). `ableton-cc-mcp --http [--port 8765] [--host 127.0.0.1] [--exit-with-stdin]`: 포트 기본값은 `ABLETON_CC_HTTP_PORT` 또는 8765. `--host`가 `127.0.0.1`/`localhost`/`::1`이 아니면 `SystemExit(2)` "panel HTTP mode binds loopback only". 로그는 stderr.

### 2.2 `http.py`
```python
def build_http_app(server: MCPServer, token_path: str) -> ASGIApp
def run_http(server, *, host, port, token_path, exit_with_stdin) -> None   # uvicorn.run(app, host=host, port=port, log_config=None)
def watch_stdin(stream, on_close: Callable[[], None]) -> threading.Thread  # read()가 EOF를 돌려주면 on_close
```
- 내부 앱: `server.streamable_http_app(streamable_http_path="/mcp", json_response=True, stateless_http=False, host=host)`(기본 `TransportSecuritySettings`가 Host/Origin을 localhost로 제한한다).
- 감싸는 ASGI 미들웨어 `BearerToken(app, token_path)`: 시작 때 토큰을 읽는다(없으면 `SystemExit` "run scripts/install.sh"). 모든 HTTP 요청에서 `scope["client"][0]`이 `127.0.0.1`/`::1`이 아니거나 `Authorization` 헤더가 `Bearer <token>`과 `hmac.compare_digest`로 일치하지 않으면 `401 {"error": "unauthorized"}`. `GET /health` → `200 {"ok": true, "server": "ableton", "transport": "streamable-http"}`(토큰 필요, bridge는 건드리지 않는다). 나머지 경로는 내부 앱으로.
- lifespan: mcp 2.3의 modern streamable HTTP는 `app.lifespan`을 **프로세스 시작 때 한 번** 돌린다(`_streamable_http_modern.py` 주석에서 확인). 그래서 `BridgeClient` 하나를 모든 세션이 공유한다(이미 lock으로 직렬화). stdio와 HTTP 서버는 프로세스가 다르므로 bridge에 클라이언트 둘이 붙는다(지원됨).
- `--exit-with-stdin`: `watch_stdin(sys.stdin.buffer, lambda: os.kill(os.getpid(), signal.SIGTERM))` → uvicorn이 정상 종료.
- 의존성 추가 없음(`uvicorn`·`starlette`는 `mcp`가 이미 끌어온다. `uv.lock` 확인).

[미검증] 직접 만든 ASGI 래퍼 + `uvicorn.run`이 `MCPServer.run(transport="streamable-http", ...)`(`host`, `port`, `streamable_http_path`, `json_response`, `stateless_http`, `transport_security` 인자, `mcp/server/mcpserver/server.py:387`)와 같은 동작을 하는지 → 6.1 테스트가 검증한다. 실패 시 `server.run(transport="streamable-http", ...)` + `@server.custom_route("/health")`로 바꾸고 토큰 검사는 `custom_starlette_routes` 쪽 `Middleware`로 옮긴다.

## 3. M4L 장치 `Claude Panel` (`m4l/spec/claude_panel.py`)

`DEVICE = {"name": "Claude Panel", "dir": "ClaudePanel", "type": "audio_effect", "width": 300}`. Live 파라미터 없음(`params.json` 없음 → `params=[]`). 어떤 트랙에도 올릴 수 있고 소리는 `plugin~ → plugout~` 직결.

패치(모두 생성기로):
- `node.script agent.js @watch 0` — `live.thisdevice → delay 500 → [script start(`. `@autostart`는 쓰지 않는다(시작 시점을 하나로). 오른쪽 outlet → `print ClaudePanel`.
- node.script 왼쪽 outlet → `route url status cost`:
  - `url` → `prepend url` → `[p claude_chat]` inlet 0 (안: `inlet → jweb`).
  - `status` → `prepend set` → 장치 뷰 comment 1 (예: `ready 56 tools opus-5-5 high key keychain`). 쉼표·`$` 금지.
  - `cost` (`cost <turn> <session>` 숫자 2개) → `sprintf set turn %.2f  session %.2f USD` → comment 2.
- `textbutton` 4개(presentation, `@text`): `Open chat` → `[open(` → `pcontrol` → `[p claude_chat]`; `Browser` → `[browser(` → node.script; `New chat` → `[new(`; `Stop` → `[abort(`.
- `[p claude_chat]`: child `Patcher(width=520)`, `openinpresentation 1`, rect 520×680, 안에 `inlet`, `jweb @rendermode 1`(presentation 0 0 520 680). jweb은 `url` 메시지로 페이지를 연다. ESC·닫기는 Max 창 기본 동작. 창 크기를 바꾸면 `js/fit.js`(v8.codebox)가 200 ms마다 창 크기를 읽어 jweb(`varname chat`)을 창에 맞추고, 페이지는 CSS로 다시 배치된다(Max에는 창 크기 변경 알림이 없어 폴링한다). 창은 툴바 없이 연다.
- node.script 메시지(patch → node): `script start`, `new`, `abort`, `browser`. node → patch: `url <symbol>`, `status <words…>`, `cost <f> <f>`.

설치 레이아웃: `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/Claude Panel/{Claude Panel.amxd, agent.js}`. [미검증] Live가 `.amxd` 폴더를 Max 검색 경로에 넣어 `node.script agent.js`가 풀리는지 → 로드 뒤 Max Console에 "node.script: can't find agent.js"가 없고 `script start` 뒤 상태가 바뀌면 통과. 실패 시 `install.sh`가 `~/Documents/Max 9/Library/ClaudePanel/agent.js`에도 복사한다(Max 사용자 라이브러리는 검색 경로).

## 4. node.script 에이전트 (`m4l/ClaudePanel/agent/`, TypeScript)

### 4.1 빌드
- `package.json`: deps `@anthropic-ai/sdk`, `@modelcontextprotocol/sdk`, `ws`; dev `esbuild`, `typescript`, `@types/node`, `@types/ws`. scripts: `build` = `node build.mjs`, `test` = `node build.mjs --tests && node --test dist-test/`.
- `build.mjs`: `src/main.ts → ../dist/agent.js`, `platform: "node"`, `format: "cjs"`, `target: "node18"`, `bundle: true`, `external: ["max-api"]`, `loader: {".md": "text", ".html": "text", ".json": "json"}`, `define: {__BUILD__: JSON.stringify(ISO date)}`. `--tests`는 `test/*.test.ts`를 `dist-test/`로 각각 번들(`max-api` external 유지).
- 스킬·UI·정책은 import로 번들: `../../ui/index.html`, `../../policy.json`, `../../../../.claude/skills/{beat-sketch,mix-check,arrange-song,ableton-compose,ableton-sound-design,ableton-mix}/SKILL.md`.
- [미검증] Max 9.1.5 node.script의 Node 버전 ≥ 18(global `fetch`, `AbortController`). 시작 때 `maxApi.post("ClaudePanel node " + process.version)`로 확인. 18 미만이면 `target`을 낮추고 `undici`를 번들해 `fetch`로 주입한다(`Anthropic({fetch})`).

### 4.2 모듈과 인터페이스 (`src/`)
```
main.ts            max-api 핸들러(new/abort/browser), Config → ensureMcpServer → McpBridge.connect → Agent → HttpUi. 상태를 outlet status/cost로
config.ts          loadConfig(): Config {apiKey, keySource: "env"|"keychain"|"file"|"missing", model, effort, httpPort, root, uv, maxIter, compactAt, fallbacks}
keychain.ts        readKeychain(service="ableton-cc"): execFile("/usr/bin/security", ["find-generic-password","-s",service,"-w"]) → trim, 실패 시 null
serverLauncher.ts  ensureMcpServer(cfg, log): health 200 → {spawned:false}; 아니면 spawn(cfg.uv, ["run","--directory",`${root}/mcp_server`,"ableton-cc-mcp","--http","--port",port,"--exit-with-stdin"], {stdio:["pipe","ignore",logFd]}) 후 250 ms 간격 15 s 폴링. 실패 → Error("MCP server not reachable; run scripts/panel_server.sh")
mcp.ts             McpBridge: connect(url, token) → {tools: ToolInfo[](이름순 정렬), instructions}; callTool(name, args, timeoutMs=60000) → {text, isError}; 연결이 끊기면 다음 호출에서 ensureMcpServer + 재연결 1회
tools.ts           toClaudeTools(mcpTools, localTools): {name, description, input_schema} 이름순, 마지막 항목에 cache_control {type:"ephemeral"}; LOCAL_TOOLS = [read_skill]
policy.ts          classify(tool): "read" | "write" | "confirm"  (readOnlyHint → read; policy.confirm 포함 또는 destructiveHint → confirm; else write)
prompt.ts          buildSystem(instructions): 고정 문자열(아래)
agent.ts           class Agent(deps: {client: AnthropicLike, mcp: McpLike, ui: UiEvents, cfg, now}) — run(userText), abort(), reset(), confirm(id, ok)
cost.ts            PRICES = {"claude-opus-5-5": {input:4, output:20, cacheRead:0.2, cacheWrite:5}} USD/MTok; computeCost(usage, model) → number|null
ui.ts              HttpUi: http.createServer(index.html 서빙) + WebSocketServer({server, verifyClient: url ?k === nonce}); 127.0.0.1 임시 포트; broadcast(event), onMessage(handler)
```
2026-12-31 개정(10절): `Config`에서 `apiKey`와 `keySource`가 빠진다. 키는 `keys.ts`의 `KeyStore`가 쥔다. `keychain.ts`는 읽기·쓰기·지우기를 하는 `SecurityKeychain`이 된다. `apiClient.ts`의 `SwappableClient`가 실행 중에 키를 바꾼다.

`AnthropicLike`는 `messages.stream(params, {headers, signal})`가 `{on("text", fn), finalMessage(): Promise<Message>, abort()}`를 돌려주는 최소 인터페이스다. 테스트는 가짜를 주입한다. `cacheWrite` 단가 5는 [확인] 항목(공식 단가표). 모델이 표에 없으면 비용을 `n/a`로 표시한다.

### 4.3 요청 파라미터(고정, 캐시 친화)
```
{ model: cfg.model,                      // 기본 "claude-opus-5-5" (ABLETON_CC_MODEL)
  max_tokens: 64000,
  system: [{type:"text", text: SYSTEM, cache_control:{type:"ephemeral"}}],
  tools: TOOLS,                          // 정렬, 마지막에 cache_control
  tool_choice: {type:"auto"},
  output_config: {effort: cfg.effort},   // 기본 "high" (ABLETON_CC_EFFORT)
  fallbacks: "default",                  // cfg.fallbacks=false면 키와 헤더 모두 생략 (ABLETON_CC_FALLBACKS=0)
  messages }
옵션: {headers: {"anthropic-beta": "server-side-fallback-2026-07-01"}, signal}
```
`thinking` 키 없음. `strict`는 쓰지 않는다(pydantic 스키마의 `$defs`·`anyOf`가 strict에서 거부될 수 있음, [미검증]). 도구 스키마 때문에 400이 나면 오류 메시지의 도구 이름을 뽑아 그 도구만 빼고 한 번 재시도하고 상태 줄에 `dropped <name>`을 띄운다.

### 4.4 에이전트 루프 (`agent.ts`)
1. `submit(text, images, mode)`: 쉬고 있으면 바로 실행한다. busy면 `mode:"queue"`(기본)는 대기열 끝에 넣고, `"now"`는 대기열 맨 앞에 넣은 뒤 진행 중인 턴을 중단한다. 대기열은 한 busy 구간 안에서 차례로 실행되고, `Stop`·`New chat`은 대기열을 비우며 메시지를 UI 입력창으로 돌려준다(`queue` 이벤트의 `restored`). 턴마다 `snapshot = mcp.callTool("get_session_overview", {}, 15000)`(실패 시 `"unavailable: <msg>"`, 4000자 초과면 자른다). `messages.push({role:"user", content:[{type:"text", text:"<session_snapshot>…</session_snapshot>"}, {type:"text", text}]})`.
2. 반복(한도 없음. `cfg.maxIter`를 주면 그만큼): 스트림 시작, `text` 델타를 `assistant_delta`로 전송, `final = await finalMessage()`. `usage` 누적 → `usage` 이벤트(턴·세션 토큰 4종과 비용). `messages.push({role:"assistant", content: final.content})` — thinking·text·tool_use 블록을 **그대로**.
3. `stop_reason`: `refusal` → error "모델이 거부했습니다", 종료. `max_tokens` → 끊긴 `tool_use`에 오류 결과를 달고 같은 user 메시지에 이어 쓰기 지시를 붙여 자동으로 계속(턴당 3회, 넘으면 error). `pause_turn` → 같은 기록으로 계속. `model_context_window_exceeded` → error, 종료. `end_turn`/기타 → 종료. `tool_use` → 4단계.
4. tool_use 블록 전부를 `Promise.all(execTool)`로 실행하고 결과를 **순서대로** user 메시지 하나에 넣는다. `execTool`: `read_skill`은 로컬. `classify`가 `confirm`이거나(또는 `confirmAllWrites`이고 `write`) → `confirm_request` 이벤트, 120 s 안에 답이 없거나 거부 → `{type:"tool_result", tool_use_id, content:"User denied this call in the panel.", is_error:true}`. 승인·자유 → `mcp.callTool`(60 s). 결과 텍스트는 30000자에서 자른다. 오류·타임아웃 → `is_error:true`와 메시지. `batch`는 confirm이 아니다(파괴 도구는 `batchable=False`라 batch에 못 들어간다).
5. `abort()`: `AbortController.abort()`. 스트리밍 중이면 그 assistant 메시지는 기록에 넣지 않는다. 도구 실행 중이면 남은 tool_use마다 `is_error` "aborted by user" 결과를 넣어 기록을 닫은 뒤 종료(다음 요청이 400 나지 않게).
6. `reset()`: 기록·세션 비용 초기화(`New chat`). 기록은 메모리에만 두고 저장하지 않는다. 긴 대화는 서버 쪽 compaction(베타 `compact-2026-01-12`, `context_management.edits: [{type:"compact_20260112", trigger:{type:"input_tokens", value: cfg.compactAt}}]`)으로 이어 간다. 입력이 trigger를 넘으면 API가 앞부분을 `compaction` 블록으로 요약하고, 응답 content를 그대로 기록에 붙이므로 다음 요청에도 그 블록이 간다. UI에는 `notice` 이벤트로 알린다. 비용은 `usage.iterations`의 `compaction` 항목까지 더한다.
7. 타임아웃: API 요청 전체 600 s(signal), 도구 60 s, snapshot 15 s, confirm 120 s.

### 4.5 시스템 프롬프트 (`prompt.ts`, 프로세스마다 고정)
순서: (a) 역할 — Live 안 패널에서 Ableton을 조작한다, 사용자 언어로 짧게 답하고 바뀐 것·Cmd+Z 횟수·사용자가 직접 할 일을 보고한다; (b) `<server_instructions>`에 MCP `initialize`가 준 `instructions`(현재 `INSTRUCTIONS` 6줄); (c) CLAUDE.md 조작 규칙 2·3·4·5·7·8 요약 + "파괴 도구는 패널의 확인 버튼을 거친다. 거부되면 다른 방법을 제안하되 우회하지 않는다"; (d) 절차 스킬 3개 전문(`<skill name="beat-sketch">…`); (e) "지식 스킬 `ableton-compose`·`ableton-sound-design`·`ableton-mix`는 `read_skill`로 읽는다"; (f) "각 user 메시지 앞의 `<session_snapshot>`이 최신 상태다. 큰 변경 뒤에만 `get_session_overview`를 다시 부른다". 세션 스냅샷·날짜 같은 가변값은 system에 넣지 않는다.

### 4.6 WebSocket 프로토콜(JSON 한 건씩)
UI → agent: `{type:"user", text}`, `{type:"confirm", id, ok}`, `{type:"abort"}`, `{type:"new"}`, `{type:"settings", confirmAllWrites}`.
agent → UI: `{type:"state", status, model, effort, tools, keySource, bridge:"ok"|"down"}`, `{type:"history", items}`(접속 직후 재전송), `{type:"assistant_delta", text}`, `{type:"assistant_done"}`, `{type:"tool_call", id, name, args, kind}`, `{type:"tool_result", id, ok, summary}`(summary 300자), `{type:"confirm_request", id, name, args}`, `{type:"usage", turn, session, costTurn, costSession}`, `{type:"error", message}`.
UI(`index.html`): 메시지 목록(assistant 마크다운 최소 처리: 줄바꿈·코드), 도구 칩(이름·args 요약·결과 ok/err), 확인 카드(도구명·args JSON·**실행/거부** 버튼), 하단 입력창(Enter 전송, Shift+Enter 줄바꿈), 상단 바(status, 모델·effort, `turn $x.xx · session $y.yy`, 토큰 4종 툴팁), 버튼 Stop·New chat, 체크박스 "모든 쓰기 확인". 외부 CDN 없음.

### 4.6 보완 (2026-10-26, 사용자 피드백 반영)
Max 안 jweb에서는 Cmd+V/C를 Max/Live가 가로채고 Clipboard API도 없어서, 복사·붙여넣기를 node가 맡는다(`src/clipboard.ts`: `pbpaste`, `osascript`+`sips`, `pbcopy`). 프로토콜 추가: UI→agent `{type:"clipboard_read", id}`, `{type:"clipboard_write", text, id?}`, agent→UI `{type:"clipboard", id, text?, image?, ok?, error?}`, `{type:"user", text, images?:[{media_type, data, thumb?}]}`. 이미지는 최대 5장, 장당 base64 3.5 MB, 긴 변 1568 px. user 턴은 `[snapshot, ...image, text]`이고 텍스트만 보내면 이전과 같다. WS 메시지 한도는 24 MiB다. 자세한 내용은 `m4l/ClaudePanel/agent/README.md`.

### 4.6 보완 (2026-12-31, 키 입력)
프로토콜 추가: UI→agent `{type:"key_set", id, key}`, `{type:"key_clear", id}`. agent→UI `{type:"key_result", id, op, ok, error?, message?, keySource, keyStored}`(보낸 소켓에만). `state` 이벤트에 `keyStored`, `keyWritable`이 더해지고 `keyHelp`는 항상 실린다. 필드와 규칙은 10.5절이다.

### 4.7 설정·키·로그
- `~/.config/ableton-cc/env`(`KEY=value` 줄, `#` 주석): `ANTHROPIC_API_KEY`(선택), `ABLETON_CC_MODEL`, `ABLETON_CC_EFFORT`, `ABLETON_CC_HTTP_PORT`, `ABLETON_CC_ROOT`, `ABLETON_CC_UV`, `ABLETON_CC_MAX_ITER`, `ABLETON_CC_FALLBACKS`. `install.sh`가 ROOT·UV만 쓴다.
- 키 순서: `process.env.ANTHROPIC_API_KEY` → Keychain → env 파일. 없으면 상태 `key missing`이고 채팅 창의 키 설정이 열린다. 키를 넣는 방법은 셋이다. 채팅 창의 키 설정(10절), 터미널 명령(`security add-generic-password -s ableton-cc -a "$USER" -w`), env 파일이다. Live 자식 프로세스에서 `security`로 읽는 것은 동작했다(`api-findings.md` Phase 5 절, "키는 Keychain에서 읽었다"). 그때 대화상자가 떴는지는 기록에 없다([미검증]). 쓰기도 [미검증]이다(10.10절).
- 개발용 환경 변수 둘(프로세스 환경에서만 읽는다. env 파일에서는 읽지 않는다): `ABLETON_CC_KEYCHAIN_SERVICE`, `ABLETON_CC_KEYCHAIN_PATH`(10.3절).
- 로그: `~/Library/Logs/ableton-cc/panel.log`(에이전트, 요청 요약·도구 호출·오류. 키·헤더·본문 전체는 안 적음), `mcp-http.log`(spawn한 서버 stderr). `maxApi.post`는 시작·오류 한 줄만.

## 5. 안전·오류 처리

- 네트워크 경계: MCP HTTP(127.0.0.1:8765, Bearer 토큰), UI HTTP/WS(127.0.0.1 임시 포트, URL nonce). 둘 다 비로컬 주소는 바인딩하지 않는다. Anthropic API 외 외부 연결 없음.
- 파괴 도구 7개 + `destructiveHint`는 확인 필수(기본값으로 끌 수 없다). 확인 카드에는 args 전체를 보여 준다. 거부도 모델에 `is_error`로 전달한다.
- 폭주 방지: 요청 600 s, Stop 버튼, 출력 한도 자동 이어 쓰기 턴당 3회, 선택적 `ABLETON_CC_MAX_ITER`. 2026-10-28에 Claude Code 동작에 맞춰 도구 반복 30·`pause_turn` 3 한도와 150k 거부를 없앴다(대신 compaction).
- 서버 생명주기: 패널이 띄운 HTTP 서버는 stdin으로 묶여 장치 제거·Live 종료 때 끝난다. 다른 패널이 그 서버를 쓰고 있었다면 다음 호출에서 재연결·재spawn한다. 포트 충돌(bind 실패)은 "already running"으로 보고 연결만 시도한다.
- Claude Code와 동시 사용: bridge는 다중 클라이언트를 받는다. 두 쪽이 동시에 쓰면 undo 단계가 섞일 수 있으니 `panel-setup.md`에 "한 번에 한 쪽"을 적는다.
- 장애 메시지는 사용자 행동으로 끝낸다: bridge 미연결(Live Control Surface 선택), 서버 없음(`scripts/panel_server.sh`), 키 없음(채팅 창의 키 설정), 키 거부(401, 키 설정에서 다시 넣기), Node 버전.

## 6. 테스트

### 6.1 `mcp_server/tests/test_http_mode.py` (pytest, anyio)
fixture `http_server`: `build_http_app(create_server(port=fake_bridge.port, token_path=token_file), token_file)`를 `uvicorn.Server`로 백그라운드 스레드에서 free port에 띄우고 `server.started`까지 대기, 끝나면 `should_exit`.
- `test_requires_bearer_token`: `POST /mcp` 헤더 없음 → 401, 틀린 토큰 → 401, `GET /health` 토큰 없음 → 401, 맞으면 200 `{"ok": true}`.
- `test_tools_over_http`: `Client(streamable_http_client(f"{url}/mcp", http_client=create_mcp_http_client(headers={"Authorization": f"Bearer {TOKEN}"})))` → `list_tools()` 56개, `call_tool("get_session_state", {})` → fake bridge에 `session.get` 요청 1건, annotations 유지. [미검증] `Client`에 Transport 객체를 바로 넘기는 경로(`client.py:288`에 `Transport` 허용으로 적혀 있음). 안 되면 `httpx2.AsyncClient(transport=ASGITransport(app))`.
- `test_cli_defaults`: `parse_args([])` → stdio; `["--http"]` → 127.0.0.1, 8765; `["--http","--host","0.0.0.0"]` → `SystemExit`.
- `test_watch_stdin_fires_on_eof`: `os.pipe()`의 쓰기 끝을 닫으면 콜백 1회.
- `test_panel_policy_matches_settings`: `m4l/ClaudePanel/policy.json`의 `confirm` 집합 == settings `ask` 집합 == `DESTRUCTIVE | {lom_set, lom_call}`. `EXPECTED_TOOL_COUNT` 56 유지.

### 6.2 `m4l/ClaudePanel/agent/test/*.test.ts` (`node --test`, 가짜 Anthropic·가짜 MCP 주입)
- `agent.test`: 시나리오 [text → tool_use(set_session_state) → end_turn]에서 (a) 요청에 `thinking` 없음, `output_config.effort==="high"`, `tool_choice.type==="auto"`, `fallbacks==="default"`, 베타 헤더, system·마지막 tool에 `cache_control`, tools 이름순; (b) 첫 user 메시지 = snapshot 블록 + 텍스트; (c) assistant 메시지가 `final.content`와 동일 참조 내용(thinking 블록 포함)이고 이전 메시지가 수정되지 않음(깊은 비교 스냅샷); (d) tool_result가 user 메시지 하나, tool_use 순서 유지; (e) usage 이벤트의 비용 = 단가 계산값.
- `confirm.test`: `delete_track` → `confirm_request`; 거부 → MCP 호출 0회, `is_error` 결과; 승인 → 호출 1회. `lom_set`도 confirm. `set_track`은 자유, `confirmAllWrites=true`면 confirm. `get_track`은 항상 자유.
- `stop_reason.test`: `refusal`은 요청 1회 후 error; `max_tokens`는 자동으로 이어 쓰고 4번째에 error; compaction 블록은 다시 보내고 notice는 한 번; `pause_turn` 2회 뒤 `end_turn` → 요청 3회; `maxIter`를 주면 거기서 멈추고 error. `queue.test`: 대기열, 지금 보내기, 취소, Stop 시 되돌림.
- `abort.test`: 도구 실행 중 abort → 모든 tool_use에 "aborted" `is_error` 결과가 추가되고 다음 `run`이 정상 시작.
- `tools.test`: `inputSchema→input_schema`, 정렬, `read_skill` 포함(스킬 6개 이름 enum), `read_skill("mix-check")`가 SKILL.md 텍스트를 돌려준다.
- `cost.test`: in 10k·out 2k·cache read 50k → 0.04+0.04+0.01 = 0.09(소수 6자리 비교); 모르는 모델 → null.
- `config.test`: env 파일 파싱(따옴표·주석·빈 줄), `state` 이벤트와 로그 문자열에 키 문자열이 없음. 키 순서 테스트는 `keys.test`로 옮긴다(10.8절).
- 키 입력 테스트(`keychain.test`, `keys.test`, `apiClient.test`와 기존 파일에 더하는 것)는 10.8절이다.
- `ui.test`: 임시 포트에 HttpUi 시작, `GET /`이 HTML, nonce 없는 WS는 거부, 맞는 nonce는 `state` 이벤트 수신.

### 6.3 `m4l/tests/test_panel_build.py` (pytest, 기존 `m4l/tests`와 같이 실행)
- spec 빌드 성공, `.amxd` 타입 `audio_effect`, `parameters` 빈 dict, `node.script agent.js` 박스 1개, `textbutton` 4개가 presentation 안(≤169 px), `route url status cost`·`pcontrol`·`p claude_chat` 존재.
- 중첩 patcher: `inlet` 1개·`jweb` 1개, 중첩 lines의 id·inlet/outlet 범위 유효(`test_ids_unique_and_lines_valid` 로직을 함수로 빼서 재사용).
- `policy.json`의 `confirm`이 모두 `TOOLS` 이름.

### 6.4 Live 체크리스트 (`docs/panel-setup.md`, 사용자가 직접)
준비: `npm --prefix m4l/ClaudePanel/agent install && npm --prefix m4l/ClaudePanel/agent run build` → `uv run --python 3.11 m4l/gen/build.py` → `bash scripts/install.sh`. Live는 ClaudeBridge가 선택된 상태. 키는 채팅 창의 키 설정(체크 11)이나 터미널 명령 `security add-generic-password -s ableton-cc -a "$USER" -w`로 넣는다.

| # | 단계 | 통과 기준 |
|---|---|---|
| 1 | 빈 세트, 브라우저 User Library > … > Max Audio Effect > Claude Panel을 아무 트랙에 올린다 | 3 s 안에 상태가 `ready 56 tools claude-opus-5-5 high key keychain`(키를 아직 넣지 않았으면 끝이 `key missing`). Max Console에 "can't find agent.js" 없음, `node vXX` 줄이 18 이상 |
| 2 | `Open chat` | 플로팅 창에 채팅 UI. 안 열리면 `Browser`로 열리는지 적는다 |
| 3 | "템포 100으로 바꿔줘" | 도구 칩 `set_session_state {tempo: 100}` → Live 템포 100 → 답변 한두 줄. 상단 비용 `turn > 0`, 두 번째 메시지부터 `cache_read > 0`(툴팁) |
| 4 | "Drums라는 MIDI 트랙 만들어줘" → "Drums 트랙 지워줘" | 생성은 확인 없이. 삭제는 확인 카드. **거부** → 모델이 거부를 알림, 트랙 남음. 다시 요청 → **실행** → 삭제, Cmd+Z 1번에 복구 |
| 5 | "92 BPM 붐뱁 8마디 비트 스케치해줘" 중 `Stop` | 턴이 멈추고 다음 입력이 된다. 세션 비용이 계속 누적된다 |
| 6 | 장치를 지운다 | 5 s 안에 `pgrep -f "ableton-cc-mcp --http"`가 비어 있다 |
| 7 | 패널을 다시 올린 채 Claude Code에서 `bridge_status` | 양쪽 모두 응답(stdio 불변) |
| 8 | `ps`·`panel.log`·Max Console·`Log.txt` | 키 문자열(`sk-ant`) 없음, 빨간 오류 없음 |

키 입력 확인(2026-12-31 개정). 9, 10, 12, 13은 저장한 키를 지우거나 바꾼다. 키를 다시 넣을 수 있을 때만 한다. 못 하면 건너뛰고 그렇게 적는다.

| # | 단계 | 통과 기준 |
|---|---|---|
| 9 | 키가 저장된 상태에서 채팅 창의 `API 키`를 누른다. `저장한 키 지우기`를 한 번 누르고 6초 기다린다. 다시 한 번 누르고 `정말 지우기`를 누른다 | 한 번 누른 것으로는 지워지지 않는다. 두 번째에 상태가 `key missing`이 된다. 터미널에서 `security find-generic-password -s ableton-cc -w`의 종료 코드가 44다 |
| 10 | 장치를 지우고 다시 올린 뒤 `Open chat` | 상태가 `key missing`이다. 키 설정이 열려 있다. 커서가 키 입력란으로 저절로 가지 않는다 |
| 11 | 키 입력란에 키를 넣고 `저장`을 누른다. 넣는 방법 셋을 각각 해 본다(타자, Cmd+V, 키 설정의 `붙여넣기`) | 입력란이 비고 "저장했습니다"가 보인다. 장치를 다시 올리지 않아도 상태가 `key keychain`이 된다. 붙여 넣은 글이 채팅 입력창에 들어가지 않는다. "템포 100으로 바꿔줘"가 동작한다. Keychain 대화상자가 떴는지 적는다 |
| 12 | 아무 영문자 30자를 키로 저장하고 "템포 90으로 바꿔줘"를 보낸다. 그다음 올바른 키를 저장하고 같은 메시지를 다시 보낸다 | 틀린 키에서는 "API 키가 거부되었습니다(401)"가 보인다. 올바른 키를 저장한 뒤에는 동작한다. 앞의 대화가 창에 남아 있다 |
| 13 | 체크 9처럼 키를 지운다. 터미널에서 `security add-generic-password -s ableton-cc -a "$USER" -w`로 키를 넣는다. 장치를 그대로 두고 메시지를 보낸다. 그다음 키 설정에서 같은 키를 다시 저장한다 | 메시지가 동작하고 상태가 `key keychain`이 된다. 다시 저장했을 때 "저장했습니다"가 보인다(터미널로 만든 항목을 패널이 고친다) |
| 14 | 체크 8을 다시 한다(`panel.log`, Max Console, `Log.txt`) | 키 문자열이 없다. 체크 12에서 넣은 30자도 없다 |

사용자만 확인할 수 있는 것: 1(검색 경로), 2(subpatcher 창·jweb), 3의 캐시 적중·실제 요금, 4의 확인 UX, 6의 프로세스 종료, Keychain 프롬프트 유무, 9~14 전부(jweb의 password 입력란, Live 안에서 Keychain 쓰기). Opus는 끝 보고에 이 목록을 그대로 적는다.

## 7. 미검증 항목·검증·대안

| 항목 | 검증 | 실패 시 |
|---|---|---|
| ASGI 래퍼 + uvicorn이 mcp 2.3 streamable HTTP와 호환 | 6.1 | `MCPServer.run(transport="streamable-http")` + `custom_route`/Middleware |
| `Client(streamable_http_client(..., http_client=))` | 6.1 | `ASGITransport` |
| Anthropic TS SDK: `output_config.effort`, `fallbacks`, 베타 헤더, `stream().finalMessage()`, `stop_reason` `pause_turn`/`refusal`, usage 필드명, `cache_control` 위치 | **코딩 전 claude-api 스킬 `typescript/` 문서**, 첫 Live 턴 | 문서 기준으로 이름 수정; `fallbacks` 400이면 `ABLETON_CC_FALLBACKS=0` 기본으로 바꾸고 `api-findings`에 기록 |
| `@modelcontextprotocol/sdk` `StreamableHTTPClientTransport(url, {requestInit:{headers}})` 옵션명 | SDK 타입 정의 | 커스텀 `fetch`로 헤더 주입 |
| node.script Node ≥ 18 | 체크 1 | `undici` 번들 |
| 장치 폴더가 Max 검색 경로 | 체크 1 | `~/Documents/Max 9/Library/ClaudePanel` 복사 |
| Live 안 `pcontrol open` 플로팅 창, jweb에서 127.0.0.1 HTTP·WS | 체크 2 | `Browser` 버튼 |
| Keychain 무프롬프트(읽기) | 체크 1·3. 2026-10-26에 읽기는 동작했다. 대화상자 여부는 기록에 없다 | env 파일 |
| 키 입력의 미검증 항목(jweb의 password 입력란, Live 안에서 Keychain 쓰기 등) | 10.10절 | 10.10절 |
| 프롬프트 캐시 적중(`cache_read_input_tokens > 0`) | 체크 3 | tools/system 직렬화 안정성 점검(정렬·고정 문자열) |
| pydantic 스키마(`$defs`)를 Claude tools가 받는지 | 체크 3 첫 요청 | 4.3의 도구 제외 재시도, 필요 시 서버에서 스키마 인라인 |
| `textbutton`·`jweb`·`node.script` inlet/outlet 수 | `extract_objects.py` 재생성, `test_every_object_is_known` | `_layout` 규칙 |

## 8. 구현 순서

1. `http.py` + `server.py` argparse + `test_http_mode.py`(fake bridge) → `scripts/panel_server.sh`로 실제 서버 띄워 `curl -H "Authorization: Bearer $(cat ~/.config/ableton-cc/token)" http://127.0.0.1:8765/health` 확인.
2. `agent/`: cost·policy·tools·config → Agent 루프 + 가짜 테스트 → ui.ts + index.html → main.ts(max-api) → `npm run build`로 `dist/agent.js`.
3. 터미널에서 번들을 먼저 돌려본다: `node dist/agent.js`는 `max-api`가 없으면 stub(로그만)으로 떨어지게 해서(`try { require("max-api") } catch`), 브라우저로 `http://127.0.0.1:<port>/?k=…`를 열어 체크 3·4를 Live 없이 bridge만 켜고 시연한다.
4. `extract_objects.py`·`maxpat.py` 추가 → `claude_panel.py` → `build.py` → `test_panel_build.py` + 기존 `m4l/tests` 통과.
5. `install.sh` 추가분, `.gitignore`, `docs/panel-setup.md`, `progress.md` → 사용자 체크리스트 요청.

키 입력(2026-12-31 개정)의 구현 순서는 10.11절에 따로 있다. 위 1~5는 끝난 작업이라 고치지 않는다.

## 9. Phase 5 완료 기준

1. `cd mcp_server && uv run pytest` 전부 통과(HTTP 모드 테스트 포함, 도구 56개), `uv run --python 3.11 --with pytest pytest m4l/tests`, `npm --prefix m4l/ClaudePanel/agent test`, `node --test m4l/AVRender/js/`(AV 회귀) 모두 통과. `m4l/gen/build.py --check`가 깨끗하다.
2. `.mcp.json`과 Claude Code stdio 동작이 바뀌지 않았다(체크 7).
3. Live 체크리스트 1·3·4·6·7·8 통과. 2는 subpatcher 창 또는 Browser 중 하나로 통과하고 결과를 `api-findings.md`에 적는다.
4. 레포·`.amxd`·`dist/agent.js`·로그에 API 키가 없다(`grep -r "sk-ant" m4l docs ~/Library/Logs/ableton-cc` 빈 결과). `policy.json`과 settings `ask`가 테스트로 묶여 있다.
5. `api-findings.md`에 Phase 5 절(Node 버전, 검색 경로, 창, Keychain, 캐시 적중, 실제 턴 비용)을 적고, Opus의 끝 보고에 사용자만 확인할 수 있었던 항목과 결과가 있다.
6. 키 입력(2026-12-31 개정)의 완료 기준은 10.11절이다.

## 10. 키 입력과 실행 중 키 교체 (2026-12-31)

용어: **쓰는 키**는 에이전트가 지금 API에 보내는 키다. **저장한 키**는 Keychain의 서비스 `ableton-cc` 항목이다. **키 설정**은 채팅 페이지의 `#keyPanel`이다. **키 입력란**은 그 안의 `#keyInput`이다. **출처**는 `keySource` 값이다.

### 10.1 결정

1. **입력 경로.** 키 설정은 채팅 페이지 안에 있다. 페이지는 키를 기존 WebSocket으로 보낸다. Max 오브젝트, Live 파라미터, Max 메시지로는 키가 지나가지 않는다. 그래서 `.amxd`, `m4l/spec`, `scripts/install.sh`는 바뀌지 않는다.
2. **저장 위치.** Keychain 한 곳이다. 서비스는 `ableton-cc`, 계정은 macOS 사용자 이름이다(터미널 명령의 `-a "$USER"`와 같은 값). `/usr/bin/security -i`를 띄우고 명령 한 줄을 표준 입력으로 준다. 키는 프로세스 인자에 나오지 않는다.
3. **저장에 실패하면 오류만 알린다.** env 파일에 쓰지 않는다. 메모리에만 두고 쓰지도 않는다. 이유는 둘이다. Keychain이 env 파일보다 먼저라서, 옛 항목이 남아 있으면 파일에 쓴 키가 가려진다. env 파일은 사용자가 손으로 고치는 파일이라 에이전트가 다시 쓰지 않는다. 오류 문구가 터미널 명령과 env 파일 방식을 알려 준다.
4. **우선순위는 그대로다.** 환경 변수 → Keychain → env 파일. 저장이나 지우기 뒤에는 세 출처를 다시 읽고 그 결과를 알린다. 환경 변수가 있으면 저장은 되지만 쓰는 키는 환경 변수의 키다. 페이지는 `keySource`와 `keyStored`로 이 상태를 글로 보여 준다(10.6절 표).
5. **실행 중 교체.** 장치를 다시 올리지 않는다. 대화 기록은 유지한다. 진행 중인 API 요청은 옛 키로 끝난다. 다음 요청부터 새 키를 쓴다. 저장은 턴이 진행 중이어도 받는다.
6. **지우기를 넣는다.** 저장한 키만 지운다. 환경 변수와 env 파일은 건드리지 않는다. 버튼을 두 번 눌러야 지워진다(10.6절). 턴이 진행 중이면 거부한다(`busy`).
7. **저장 전에 API로 확인하지 않는다.** 형식만 본다(영문, 숫자, `_`, `-`, 20~256자). 틀린 키를 저장하면 첫 메시지에서 "API 키가 거부되었습니다(401). 채팅 창의 API 키 버튼에서 키를 다시 넣은 뒤 메시지를 다시 보내세요."가 보인다. 그 메시지는 대화 기록에서 뺀다(10.4절).
8. **터미널 명령과 env 파일 방식은 그대로 둔다.** 에이전트는 두 경우에 다음 메시지를 보내기 전에 세 출처를 다시 읽는다. 쓰는 키가 없을 때와 바로 앞 턴이 401로 끝났을 때다. 그래서 터미널이나 env 파일로 키를 넣거나 고친 뒤에도 장치를 다시 올리지 않는다. 그 밖의 경우(동작하는 키를 터미널에서 다른 키로 바꿈)에는 다시 읽지 않는다. 이때는 키 설정에서 저장하거나 장치를 다시 올린다.
9. 새 MCP 도구 없음(56 유지). Remote Script, MCP 서버, `policy.json` 변경 없음. 플러그인 버전은 `0.2.0` 그대로다(`docs/design/plugin.md` 12절).

### 10.2 바뀌는 파일

```
m4l/ClaudePanel/agent/src/keychain.ts     다시 씀: KeychainTarget, SecurityKeychain(read, write, remove), 형식 검사 (10.3)
m4l/ClaudePanel/agent/src/keys.ts         신규: KeyStore, handleKeyMessage() (10.4, 10.5)
m4l/ClaudePanel/agent/src/apiClient.ts    신규: SwappableClient (10.4)
m4l/ClaudePanel/agent/src/config.ts       Config에서 apiKey, keySource 제거. LoadOptions.keychain 제거. describeConfig(cfg, keySource)
m4l/ClaudePanel/agent/src/state.ts        stateEvent(cfg, key, s): keyStored, keyWritable 추가. keyHelp는 항상
m4l/ClaudePanel/agent/src/log.ts          looksLikeKey(text) 추가(KEY_PATTERN과 같은 모양, 뒤 16자 이상, g 플래그 없음)
m4l/ClaudePanel/agent/src/ui.ts           UiMessage와 parseUiMessage에 key_set, key_clear
m4l/ClaudePanel/agent/src/agent.ts        401 문구, 401일 때 user 메시지 빼기, prepare()의 키 모양 검사
m4l/ClaudePanel/agent/src/main.ts         다섯 곳 교체, key_set·key_clear 처리, 문구 (10.4)
m4l/ClaudePanel/ui/index.html             키 설정, 붙여넣기 경로 (10.6)
m4l/ClaudePanel/agent/test/               keychain.test.ts, keys.test.ts, apiClient.test.ts 신규. config, ui, page, agent 테스트 수정 (10.8)
문서                                       10.9절
```

바뀌지 않는 것: `Claude Panel.amxd`, `m4l/spec/claude_panel.py`, `scripts/install.sh`, `mcp_server/`, `remote_script/`, `.claude-plugin/`.

### 10.3 Keychain 접근 (`keychain.ts`)

```ts
export interface KeychainTarget { service: string; account: string; keychain?: string }
export interface KeychainLike {
  read(): Promise<string | null>;      // 없거나 실패하면 null
  write(value: string): Promise<void>; // 실패하면 reject. 오류 글에 값과 security 출력을 넣지 않는다
  remove(): Promise<boolean>;          // 항목 하나를 지웠으면 true
}
export const KEY_RE  = /^[A-Za-z0-9_-]{20,256}$/;
export const NAME_RE = /^[A-Za-z0-9._-]{1,64}$/;        // service, account
export const PATH_RE = /^\/[A-Za-z0-9._\/-]{1,512}$/;   // keychain 파일 경로
export const DEFAULT_SERVICE = "ableton-cc";
export function keychainTarget(env: NodeJS.ProcessEnv, username: string): KeychainTarget
export function isDefaultTarget(t: KeychainTarget): boolean   // service === DEFAULT_SERVICE이고 keychain이 없다
export function addLine(t: KeychainTarget, value: string): string
export class SecurityKeychain implements KeychainLike {
  constructor(target: KeychainTarget, opts?: { timeoutMs?: number; spawn?: typeof spawn; execFile?: typeof execFile })
}
```

- `keychainTarget`: `service = env.ABLETON_CC_KEYCHAIN_SERVICE ?? "ableton-cc"`, `keychain = env.ABLETON_CC_KEYCHAIN_PATH`. 형식이 틀리면 throw한다(시작 실패). `account`는 `username`이 `NAME_RE`에 맞으면 그 값이고, 아니면 `"ableton-cc"`다. `main.ts`만 이 함수를 `os.userInfo().username`으로 부른다. `SecurityKeychain`의 `target`에는 기본값이 없다.
- `addLine`: `add-generic-password -U -s <service> -a <account> -w <value>` 뒤에 `keychain`이 있으면 ` <keychain>`을 붙인다. 따옴표를 쓰지 않는다. 네 값이 각각 `NAME_RE`, `NAME_RE`, `KEY_RE`, `PATH_RE`에 맞지 않으면 throw한다. `-i`는 한 줄이 명령 하나이므로 이 검사가 다른 명령이 끼어드는 것을 막는다.
- 아래에서 `...keychain`은 `keychain`이 있을 때만 그 경로를 마지막 인자로 붙인다는 뜻이다.
- `read`: `execFile("/usr/bin/security", ["find-generic-password", "-s", service, "-w", ...keychain])`. 결과를 trim한다. 계정으로 찾지 않는다(터미널 명령으로 만든 항목과 같은 방식으로 읽는다).
- `write`: `spawn("/usr/bin/security", ["-i"], {stdio: ["pipe", "ignore", "ignore"]})`. 표준 입력에 `addLine(target, value) + "\n"`을 쓰고 닫는다. 표준 출력과 오류는 버린다(`security`가 받은 줄을 되풀이해 찍을 수 있다). 종료 코드가 0이 아니면 reject `"security exit <n>"`. 시간 한도(기본 5 s)를 넘으면 프로세스를 죽이고 reject `"security timed out"`. 성공 여부는 종료 코드가 아니라 `KeyStore`가 다시 읽어서 판단한다.
- `write`의 경로 검사(구현에서 더함): `target.keychain`이 있으면 `security`를 실행하기 전에 그 파일의 첫 4바이트가 `kych`인지 본다. 아니면 실행하지 않고 reject한다. 화면에는 `keychain_failed`로 나온다. 이유: `add-generic-password`에 없는 Keychain 경로를 주면 종료 코드 0으로 끝나고 항목이 로그인 Keychain에 만들어진다. `ABLETON_CC_KEYCHAIN_PATH`가 틀리고 서비스가 기본값이면 실제 키를 덮어쓸 수 있었다.
- `remove`: `execFile("/usr/bin/security", ["delete-generic-password", "-s", service, ...keychain])`. 출력은 버린다. 종료 코드 0이면 true다.
- **테스트 보호:** `process.env.NODE_TEST_CONTEXT`가 있고 `isDefaultTarget(target)`이면 `write`와 `remove`는 아무것도 실행하지 않고 reject한다. `read`도 실행하지 않고 null을 돌려준다(구현에서 더함). `node --test` 아래에서는 실제 `ableton-cc` 항목을 읽지도 쓰지도 못한다.
- 개발용 환경 변수 둘은 프로세스 환경에서만 읽는다. 읽기, 쓰기, 지우기에 똑같이 적용된다.

### 10.4 키 보관과 교체 (`keys.ts`, `apiClient.ts`, `main.ts`, `agent.ts`)

```ts
export type KeySource = "env" | "keychain" | "file" | "missing";
export type KeyError = "invalid_format" | "write_disabled" | "busy" | "keychain_failed" | "keychain_mismatch";
export interface KeyOpResult { ok: boolean; error?: KeyError; keySource: KeySource; keyStored: boolean }
export class KeyStore {
  constructor(opts: { env: NodeJS.ProcessEnv; confDir: string; keychain: KeychainLike; writable: boolean });
  get apiKey(): string | null;   // 쓰는 키
  get source(): KeySource;
  get stored(): boolean;         // keychain.read()가 값을 돌려줬다
  get writable(): boolean;
  get secrets(): string[];       // 가림 목록. 언제나 같은 배열이다
  reload(): Promise<void>;
  save(raw: string): Promise<KeyOpResult>;
  clear(): Promise<KeyOpResult>;
}
// key_set은 keys.save, key_clear는 busy면 "busy"로 거부하고 아니면 keys.clear. 10.5의 문구를 붙여 돌려준다
export function handleKeyMessage(
  keys: KeyStore,
  msg: { type: "key_set"; id: string; key: string } | { type: "key_clear"; id: string },
  ctx: { busy: boolean },
): Promise<KeyResultEvent>
```

- 키와 가림 목록은 `#` private 필드에 둔다. `JSON.stringify(keys)`, `util.inspect(keys)`, `Object.keys(keys)`에 키가 나오지 않는다.
- `reload()`: 환경 변수, `keychain.read()`, env 파일(`confDir/env`를 다시 읽어 `parseEnvFile`)을 모두 읽는다. `stored = keychain 값이 있다`. 쓰는 키는 env → keychain → file 순서로 고른다. 읽은 값 셋을 모두 가림 목록에 넣는다(가려진 키도 로그에서 가린다).
- `save(raw)` 순서:
  1. `key = raw.trim()`. 길이가 8 이상이면 먼저 가림 목록에 넣는다(형식이 틀린 입력도 가린다).
  2. `KEY_RE`에 안 맞으면 `invalid_format`.
  3. `writable`이 false면 `write_disabled`.
  4. `keychain.write(key)`가 reject하면 `keychain_failed`.
  5. `keychain.read()`가 null이면 `keychain_failed`, `key`와 다르면 `keychain_mismatch`(계정이 다른 옛 항목이 먼저 읽히는 경우다).
  6. 어느 경우든 끝에 `reload()`를 하고 `keySource`, `keyStored`를 결과에 싣는다.
- `clear()`: `writable`이 false면 `write_disabled`. `keychain.remove()` 뒤 `keychain.read()`가 null이 될 때까지 최대 5번 되풀이한다(계정이 다른 항목이 여럿일 수 있다). `reload()` 뒤 `stored`가 false면 ok, 아니면 `keychain_failed`. `busy`는 `handleKeyMessage`가 판단한다.
- `save`, `clear`, `reload`는 한 번에 하나씩 차례로 실행한다(promise 사슬).
- 가림 목록은 지우지 않고 쌓는다. 바꾸기 전의 키도 계속 가린다. 64개를 넘으면 가장 오래된 것부터 뺀다(쓰는 키는 남긴다).

```ts
// apiClient.ts
export const NO_KEY = "API 키가 없습니다. 채팅 창의 API 키 버튼에서 키를 넣으세요.";
export class SwappableClient implements AnthropicLike {
  constructor(make: (apiKey: string) => AnthropicLike);
  setKey(apiKey: string | null): void;   // 같은 키면 아무것도 안 한다. 다르면 make()로 새로 만든다. null이면 비운다
  readonly messages: { stream(params, options): StreamLike };  // 비어 있으면 Error(NO_KEY)를 throw한다
}
```

`Agent`는 `client`를 한 번만 받는다. `SwappableClient`가 호출 때마다 지금의 클라이언트를 쓰므로 `Agent`를 다시 만들지 않는다. 대화 기록이 남는다. 이미 시작한 stream은 건드리지 않는다.

`main.ts`의 다섯 곳:

| # | 지금 | 바꿈 |
|---|---|---|
| 1 | `cfg.apiKey`(쓸 수 없는 속성) | `Config`에서 뺀다. `keys = new KeyStore({env: process.env, confDir: cfg.confDir, keychain: new SecurityKeychain(target), writable: !(stub && isDefaultTarget(target))})` 뒤 `await keys.reload()` |
| 2 | `new FileLogger(cfg.logDir, [cfg.apiKey])` | `new FileLogger(cfg.logDir, keys.secrets)`. `FileLogger`는 받은 배열을 그대로 쥐므로 나중에 더해진 키도 가린다 |
| 3 | `redact(…, [cfg.apiKey])` 두 곳 | `redact(…, keys.secrets)`. `uiEvents.emit`은 `error` 이벤트의 `message`를 broadcast하기 전에도 같은 `redact`를 건다. 다시 접속한 페이지에 보내는 `history`의 오류 글에도 건다(`historyItems()`, 구현에서 더함) |
| 4 | `connect()` 안의 `if (!agent && cfg.apiKey)`와 `new Anthropic` | `client = new SwappableClient((k) => <지금의 beta stream 래퍼>(new Anthropic({apiKey: k, maxRetries: 10})))`를 `connect()` 밖에서 한 번 만든다. `Agent`는 키가 없어도 MCP가 연결되면 만든다(`if (!agent)`) |
| 5 | `submit()`의 `if (!cfg.apiKey)`, `stateEvent(cfg, …)`, `statusText()`, `describeConfig(cfg)` | `keys.apiKey`, `keys.source`를 그때그때 읽는다. `stateEvent(cfg, {source, stored, writable}, s)`, `describeConfig(cfg, keys.source)` |

- `applyKey()`: `client.setKey(keys.apiKey); publishState();`. 시작할 때, `key_set`·`key_clear` 처리 끝, `submit()`의 다시 읽기 뒤에 부른다. 상태 줄(`key keychain` 등)과 Max outlet `status`가 여기서 바뀐다.
- `submit()`: busy면 지금처럼 `agent.submit`. 아니면 `!keys.apiKey || reloadOnSubmit`일 때 `reloadOnSubmit = false; await keys.reload(); applyKey();`를 한 번 한다. 그래도 키가 없으면 `error` 이벤트 `NO_KEY`를 보내고 끝낸다.
- `reloadOnSubmit`: `AgentHooks`에 `onAuthError?: () => void`를 더한다. `Agent.runOne`의 catch가 상태 401에서 부른다. `main.ts`는 이 hook에서 `reloadOnSubmit = true`로 둔다. `key_set`·`key_clear`를 처리하면 false로 되돌린다.
- `ui.onMessage((msg, ws) => …)`에 `key_set`, `key_clear` case를 더한다. 둘 다 같은 순서다.
  - `ev = await handleKeyMessage(keys, msg, {busy: agent?.isBusy ?? false})` → `applyKey()` → `ui.send(ws, ev)`. 예외가 나면 `postError`로 알린다.
  - 로그는 `key_set ok source keychain`, `key_set failed keychain_mismatch`, `key_clear ok source missing` 꼴이다. 키, 키 길이, `security` 출력은 적지 않는다.
- 시작할 때 키가 없으면 지금처럼 `postError`를 한 번 한다. 문구는 `NO_KEY`다. 184행과 264행의 "터미널에서 … 장치를 다시 올리세요" 문구는 없앤다.

`agent.ts`:

- `apiErrorMessage`의 401 문구를 10.1의 7번 문구로 바꾼다.
- `runOne`의 catch: 상태가 401이면 `hooks.onAuthError?.()`를 부른다. 그리고 이 턴에서 user 메시지만 더해졌으면(`messages.length === turnStart + 1`) 그 메시지를 `messages`에서 뺀다. 키를 고친 뒤 같은 메시지를 다시 보내도 두 번 들어가지 않는다. 화면의 말풍선과 오류 줄은 남는다.
- `prepare()`: `looksLikeKey(text)`면 `error` 이벤트 "메시지에 API 키로 보이는 글이 있어 보내지 않았습니다. 키는 채팅 창의 API 키 버튼에서 넣습니다."를 내고 null을 돌려준다. `user_message` 이벤트를 내지 않으므로 그 글은 대화 기록에도 API에도 가지 않는다. 로그에는 `user message rejected: looks like a key`만 적는다.
- 턴이 진행 중일 때 키가 바뀌면: 진행 중인 요청은 그대로 끝나고, 같은 턴의 다음 요청은 새 키로 간다. 새 키가 틀리면 그 요청에서 401로 턴이 끝난다. 도구 결과는 이미 기록에 닫혀 있으므로 다음 메시지가 정상으로 시작한다.

### 10.5 메시지 규약

UI → agent:

| 메시지 | 검사(`parseUiMessage`) |
|---|---|
| `{type:"key_set", id, key}` | `isId(id)`, `key`가 문자열이고 길이 1024 이하. 아니면 null(버린다). 형식 검사는 `KeyStore.save`가 하고 답을 보낸다 |
| `{type:"key_clear", id}` | `isId(id)` |

agent → UI:

- `{type:"key_result", id, op:"set"|"clear", ok, error?, message, keySource, keyStored}`. 요청한 소켓에만 보낸다. broadcast하지 않는다. 키는 싣지 않는다.
- `{type:"state", …, keySource, keyStored, keyWritable, keyHelp}`. `key_result` 앞에 모든 소켓으로 간다(`applyKey()`). `keyHelp`는 터미널 명령이고 항상 실린다.
- 키 처리는 `AgentEvent`가 아니다. `history`와 `transcript`에 들어가지 않는다.

`message`(고정 문구. 입력값과 `security` 출력을 넣지 않는다):

| 조건 | 문구 |
|---|---|
| `set` ok, `keySource`가 `keychain` | 저장했습니다. 다음 메시지부터 이 키를 씁니다. |
| `set` ok, `keySource`가 `env` | 저장했습니다. 지금은 환경 변수 ANTHROPIC_API_KEY의 키를 씁니다. |
| `clear` ok | 저장한 키를 지웠습니다. |
| `invalid_format` | 키 형식이 아닙니다. 키만 넣었는지 확인하세요(영문, 숫자, _, -). |
| `write_disabled` | 개발 실행에서는 키를 저장하지 않습니다. ABLETON_CC_KEYCHAIN_PATH를 주고 다시 실행하세요. |
| `busy` | 작업이 끝난 뒤에 지우세요. |
| `keychain_failed` | Keychain에 쓰지 못했습니다. 터미널 명령이나 env 파일로 키를 넣으세요. |
| `keychain_mismatch` | 새 키가 Keychain에서 읽히지 않습니다. 쓰는 키는 바뀌지 않았습니다. Keychain 접근 앱에서 ableton-cc 항목이 둘 이상인지 확인하세요. |

문구는 화면에 글자 그대로 보인다. 그래서 문구에 백틱을 넣지 않는다.

`keychain_mismatch`의 원인은 계정이 다른 옛 항목이다. `add -U`는 계정이 다르면 둘째 항목을 만들고, `find-generic-password -s`는 먼저 만든 항목을 돌려준다(10.10절에서 확인). 쓰기가 실패하면 `security -i`가 0이 아닌 코드로 끝나므로 `keychain_failed`가 된다. 문구는 지우기를 권하지 않는다. 옛 항목은 사용자가 쓰고 있는 키일 수 있고, 지우기는 먼저 만든 항목부터 지운다.

### 10.6 페이지 (`ui/index.html`)

- 머리줄 `.controls`에 `<button id="keyBtn">API 키</button>`. 누르면 `#keyPanel`을 열고 닫는다. 열 때 `#keyInput`에 초점을 준다(사용자가 누른 것이다).
- `#banner` 아래에 `<div id="keyPanel" hidden>`. 안에 순서대로 `#keyStatus`, `<input type="password" id="keyInput" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="1024" placeholder="API 키">`, `<button id="keyPaste" class="mini">붙여넣기</button>`, `<button id="keySave" class="primary">저장</button>`, `<button id="keyClear" class="mini danger">저장한 키 지우기</button>`, `#keyMsg`, `#keyAlt`.
- `<form>`을 쓰지 않는다(CSP `form-action 'none'`). 페이지 소스에 키 접두사 글자를 그대로 적지 않는다(9절 4번의 grep에 걸린다). placeholder에도 키 모양 글을 넣지 않는다. 키를 `localStorage`, `sessionStorage`, URL, `console`에 넣지 않는다.
- `#keyStatus` 글:

| `keySource` | `keyStored` | 글 |
|---|---|---|
| `missing` | false | 쓰는 키가 없습니다. |
| `keychain` | true | Keychain에 저장한 키를 씁니다. |
| `env` | false | 환경 변수 ANTHROPIC_API_KEY의 키를 씁니다. |
| `env` | true | 환경 변수 ANTHROPIC_API_KEY의 키를 씁니다. Keychain에 저장한 키는 가려져서 쓰이지 않습니다. |
| `file` | false | env 파일의 키를 씁니다. 여기서 저장하면 Keychain의 키를 대신 씁니다. |

- `keyWritable`이 false면 `#keySave`, `#keyClear`를 끄고 `write_disabled` 문구를 `#keyMsg`에 보여 준다. `#keyClear`는 `keyStored`가 true일 때만 보인다. `#keyAlt`는 "터미널에서 넣으려면 `<keyHelp>`. 넣은 뒤 메시지를 보내면 다시 읽습니다."다.
- 자동으로 열기: `keySource`가 `missing`으로 바뀐 때(첫 `state` 포함)에만 `#keyPanel`을 연다. 이때는 초점을 옮기지 않는다. 배너 글은 "API 키가 없습니다. 아래 키 설정에 키를 넣으세요."로 바꾼다(터미널 명령은 `#keyAlt`로 옮긴다).
- 최상위 함수(이름 고정, `page.test`가 찾는다):
  - `renderKeyPanel(s)`: 위 표와 버튼 상태.
  - `saveKey()`: `var v = keyInput.value.trim(); keyInput.value = "";`를 가장 먼저 한다. `v`가 `/^[A-Za-z0-9_-]{20,256}$/`에 안 맞으면 `invalid_format` 문구를 보여 주고 끝낸다. 맞으면 `send({type: "key_set", id: <새 id>, key: v})`. 보내지 못해도 값을 입력란에 되돌리지 않는다. `#keySave` 클릭과 `#keyInput`의 Enter(IME 조합 중 제외)가 부른다.
  - `clearKey()`: 첫 클릭은 버튼 글을 `정말 지우기`로 바꾸고 `취소` 버튼을 보인다. 5초 안에 다시 누르면 `send({type: "key_clear", id})`. 첫 클릭 뒤 700 ms 안의 클릭은 무시한다(`keyClearArmedAt`, 구현에서 더함). 더블클릭 한 번으로 지워지지 않게 하려는 것이다. 5초가 지나거나 `취소`를 누르면 원래대로 돌아간다. 이 함수는 초점을 옮기지 않는다(체크 4a와 같은 이유).
  - `insertKeyText(text)`: 첫 줄만 trim해서 `keyInput.value`에 넣는다. `input`(채팅 입력창)을 건드리지 않는다.
  - `pasteFromNode(toKey)`: `toKey`가 true면 `ev.text`만 `insertKeyText`로 넣는다. 이미지와 hint는 무시한다. false면 지금과 같다.
- 붙여넣기 경로(지금은 모두 채팅 입력창으로 간다. 고치지 않으면 붙여 넣은 키가 채팅 입력창에 들어간다):
  - Cmd+V keydown: `pasteFromNode(document.activeElement === keyInput)`.
  - `#keyPaste`: `pasteFromNode(true)`. `#pasteBtn`: `pasteFromNode(false)`.
  - `paste` 이벤트: `e.target === keyInput`이면 파일은 `preventDefault`만 하고, 글은 브라우저가 넣게 둔다. `insertText`를 부르지 않는다.
  - Cmd+C, Cmd+X: `document.activeElement === keyInput`이면 `clipboard_write`를 보내지 않는다. Cmd+A는 `keyInput.select()`.
  - `drop`: `e.target === keyInput`이면 `preventDefault`만 한다.
- `key_result`를 받으면 `#keyMsg`에 `message`를 보여 준다. 저장에 성공했을 때(`op`이 `set`이고 `ok`가 참이며 마지막으로 보낸 저장 요청의 응답일 때)만 키 설정을 닫는다. 이때 `message`는 입력란 아래 안내 줄에 보여 주고 초점을 메시지 입력란으로 돌린다. 저장 실패와 지우기는 키 설정을 닫지 않는다(2027-01-01 사용자 결정. 그전에는 닫지 않았다).
- `submit()`(채팅 보내기): 글이 `/sk-[a]nt-[A-Za-z0-9_-]{16,}/`에 맞으면 보내지 않고 hint로 알린다. 입력창은 그대로 둔다. 에이전트의 `prepare()` 검사가 두 번째 막이다.

### 10.7 안전 규칙

- 키가 지나가는 길은 페이지 → WebSocket(127.0.0.1, nonce) → `KeyStore` → `security -i`의 표준 입력 → Keychain, 그리고 `KeyStore` → `Anthropic` 클라이언트뿐이다.
- 클립보드에서 읽은 키는 `clipboard` 답으로 요청한 소켓에만 간다. 로그에는 지금처럼 크기만 적는다.
- 에이전트는 키를 broadcast하지 않고, `history`에 넣지 않고, 로그와 Max 콘솔에 쓰지 않는다. 형식이 틀려 버린 입력도 가림 목록에 넣는다.
- 개발 실행(`node dist/agent.js`, `max-api` 없음)에서 대상이 기본값이면 `keyWritable`이 false다. 실제 `ableton-cc` 항목은 Max 안에서만 바뀐다.

### 10.8 테스트 (`agent/test/`, `node --test`)

막는 조건: 어떤 테스트도 실제 Keychain의 서비스 `ableton-cc`에 쓰거나 지우지 않는다. 가짜 키는 `config.test.ts`의 `PREFIX`, `FAKE_KEY`처럼 조각을 이어 붙여 만든다(`helpers.ts`로 옮겨 같이 쓴다). 키 모양 글을 소스에 그대로 적지 않는다.

- `keychain.test`
  - `addLine`: 기본 대상과 `keychain`이 있는 대상의 줄이 기대한 글과 같다. 값에 공백, 줄바꿈, 따옴표, `;`가 있으면 throw한다. service, account, keychain도 같다.
  - `keychainTarget`: 환경 변수가 없으면 `ableton-cc`. 두 변수를 주면 그 값. 형식이 틀리면 throw. 사용자 이름이 `NAME_RE`에 안 맞으면 account가 `ableton-cc`.
  - 가짜 `spawn`을 넣은 `write`: 인자가 `["-i"]`뿐이다. 표준 입력이 `addLine(…) + "\n"`이다. 인자 어디에도 키가 없다.
  - 보호: `process.env.NODE_TEST_CONTEXT`가 있다(이 가정이 틀리면 여기서 실패한다). 기본 대상의 `write`, `remove`가 가짜 `spawn`·`execFile`을 한 번도 부르지 않고 reject한다. `read`는 부르지 않고 null을 돌려준다.
  - 경로 검사: `target.keychain`이 Keychain 파일이 아니면 `write`가 가짜 `spawn`을 부르지 않고 reject한다.
  - 임시 Keychain 파일 왕복(macOS에서만. `security create-keychain`이 실패하거나 경로가 `PATH_RE`에 안 맞으면 skip): `mkdtemp` 아래에 `t.keychain-db`를 만든다. 대상은 `{service: "ableton-cc-test-<pid>", account: "tester", keychain: <경로>}`다. `read` null → `write(a)` → `read === a` → `write(b)` → `read === b` → `remove` true → `read` null → `remove` false. `finally`에서 `security delete-keychain <경로>`와 폴더 삭제. 앞뒤의 `security list-keychains` 출력이 같다.
- `keys.test`(가짜 `KeychainLike`: 메모리 값 하나, 호출 기록, 실패·불일치 모드)
  - 순서: env → keychain → file → missing. `stored`가 keychain 값과 같이 움직인다. env가 있어도 `stored`가 true일 수 있다.
  - `save`: 정상이면 `write` 1회, `source === "keychain"`, `apiKey === 새 키`. 앞뒤 공백과 줄바꿈은 trim된다. 형식 오류면 `write` 0회. `writable: false`면 `write` 0회. `write`가 reject하면 `keychain_failed`이고 쓰는 키가 그대로다. 다시 읽은 값이 다르면 `keychain_mismatch`. env가 있으면 ok이고 `keySource === "env"`, `keyStored === true`.
  - `clear`: 항목이 둘인 가짜에서 `remove` 2회 뒤 ok. 지운 뒤 file 키가 있으면 `source === "file"`.
  - 가림: 옛 키, 새 키, 형식 오류 입력이 모두 `secrets`에 있다. `FileLogger`를 먼저 만들고 `save`한 뒤 그 키를 로그에 써도 파일에 키가 없다.
  - `JSON.stringify(keys)`, `inspect(keys)`, `handleKeyMessage`가 돌려준 이벤트, `stateEvent(…)`의 글에 키와 `PREFIX`가 없다.
  - `save` 둘을 동시에 불러도 `write`가 겹치지 않는다.
  - `handleKeyMessage`: `key_set` 정상과 오류 다섯 가지의 `ok`, `error`, `message`, `id`, `op`. `key_clear`는 `busy: true`면 `remove` 0회이고 `error === "busy"`.
- `apiClient.test`: 키 없이 `stream`을 부르면 `NO_KEY`를 throw한다. `setKey(a)` 뒤 `make`가 `a`로 1회 불린다. 같은 키로 다시 `setKey`해도 `make`는 1회다. `setKey(b)` 뒤의 `stream`은 새 클라이언트로 간다. 바꾸기 전에 받은 stream 객체는 그대로다. `Agent`에 `SwappableClient`(안쪽은 `FakeClient`)를 넣은 시나리오 둘: 키 없이 시작 → `setKey` → 턴이 정상으로 끝난다. 턴 둘 사이에 `setKey(b)`를 해도 `messages`가 이어진다(앞 턴의 내용이 둘째 요청에 있다).
- `config.test`: 키 순서 테스트를 `keys.test`로 옮긴다. `Config`에 `apiKey`, `keySource`가 없다.
- `ui.test`: `parseUiMessage`가 `key_set`(id 없음, key가 문자열 아님, 1025자 → null), `key_clear`를 검사한다. 소켓 둘을 붙이고 `onMessage`에서 `ui.send(ws, …)`로 답하면 보낸 소켓만 받는다.
- `agent.test` 또는 `stop_reason.test`: 상태 401 오류에서 `error` 이벤트가 10.1의 7번 문구이고 `messages` 길이가 턴 전과 같고 `onAuthError`가 1회 불린다. 키 모양 글을 `submit`하면 요청 0회, `user_message` 이벤트 0회, `history()`에 그 글이 없다.
- `page.test`(소스 검사): `#keyInput`이 `type="password"`이고 `autocomplete="off"`다. `<form`이 없다. `PREFIX`가 페이지에 없다. `saveKey`에서 `keyInput.value = ""`가 `send(`보다 앞에 있고 `insertText(`, `localStorage`, `console.`이 없다. `clearKey`에 `focus`가 없고, 700 ms 검사 줄이 `send(`보다 앞에 있다. `insertKeyText`에 `input.`이 없다. `pasteFromNode`에 `insertKeyText`가 있다.

통과 기준: `npm --prefix m4l/ClaudePanel/agent test`와 `run typecheck`가 통과한다. 기존 테스트 수(91)가 줄지 않는다(구현 뒤 125개 통과). `uv run --python 3.11 m4l/gen/build.py --check`가 깨끗하다(`.amxd` 불변). `cd mcp_server && uv run pytest`가 통과한다(README를 고친 뒤).

구현자의 수동 확인(Live 없이, 실제 `ableton-cc` 항목을 건드리지 않는다): 스크래치 폴더에 `security create-keychain -p <아무 글> <경로>/dev.keychain-db`로 파일을 만든다. `ABLETON_CC_KEYCHAIN_PATH=<경로>/dev.keychain-db ABLETON_CC_KEYCHAIN_SERVICE=ableton-cc-dev ABLETON_CC_SPAWN=0 node m4l/ClaudePanel/dist/agent.js`로 띄워 브라우저에서 연다. 아무 영문자 30자를 저장해 `key keychain`으로 바뀌는지, 메시지를 보내면 401 문구가 나오는지, 지우기가 두 단계인지 본다. `panel.log`에 그 30자가 없는지 본다. 끝나면 `security delete-keychain <경로>/dev.keychain-db`. 두 변수 없이 띄우면 저장이 `write_disabled`로 거부되는 것도 본다.

### 10.9 구현 때 고칠 문서

- `docs/panel-setup.md`
  - 머리말에 한 줄: 패널은 선택 사항이다. Live 밖의 Claude Code로 쓸 때는 API 키가 필요 없다.
  - 1절: 키를 넣는 방법을 셋으로 적는다. 첫째가 채팅 창의 `API 키` 버튼이다. 터미널 명령과 env 파일은 그대로 둔다. "키는 … UI에 저장되지 않는다"는 "키는 Keychain에만 저장된다. 레포, 장치, Live 세트, 로그에는 남지 않는다"로 고친다. 환경 변수가 있으면 저장한 키가 가려진다는 것을 적는다.
  - 2절 체크리스트: 1번 줄에 "키를 아직 넣지 않았으면 `key missing`"을 더한다. 6.4절의 9~14번을 더한다. 적을 것에 "Keychain에 쓸 때 대화상자가 떴는지, jweb에서 타자와 붙여넣기가 됐는지"를 더한다.
  - 3절 `key missing` 줄: "채팅 창의 `API 키`에서 넣는다. 터미널로 넣었으면 메시지를 다시 보낸다. 장치를 다시 올리지 않는다"로 고친다. 동작하는 키를 터미널에서 다른 키로 바꾼 경우는 키 설정에서 저장하거나 장치를 다시 올린다고 적는다(10.1의 8번). "키는 장치가 시작할 때 한 번만 읽으므로" 문장을 지운다. 줄 둘을 더한다: `API 키가 거부되었습니다(401)`(키 설정에서 다시 넣는다), `Keychain에 쓰지 못했습니다`(터미널 명령이나 env 파일).
- `m4l/ClaudePanel/agent/README.md`: 34행의 키 문장, 구성 표(`keys.ts`, `apiClient.ts`), 메시지 규약에 `key_set`·`key_clear`·`key_result`, "Max 없이 실행"에 개발용 환경 변수 둘과 `write_disabled`.
- `KEY_HELP`: 값은 그대로다(터미널 명령). 쓰는 곳은 `state.keyHelp`와 `#keyAlt`뿐이다.
- `README.md`, `README.ko.md`, `README.ja.md`: 문장만 고친다. 코드 블록과 `##`·`###` 제목을 더하지 않는다(`test_readme_translations`). `http`가 든 글을 넣지 않는다(`test_readme`). 고칠 곳은 `docs/design/plugin.md` 7절 3번과 9번에 적었다.
- `docs/progress.md`: Phase 5 아래에 "키 입력(2026-12-31)" 항목. 바뀐 파일, 테스트 수, 사용자가 확인하지 않은 체크 번호를 적는다.
- `docs/api-findings.md`: 사용자가 9~14번을 확인한 뒤 Phase 5 절에 결과를 적는다(10.10절 항목마다).
- `CLAUDE.md`는 고치지 않는다.

### 10.10 미검증 항목

| 항목 | 검증 | 실패할 때 |
|---|---|---|
| jweb의 password 입력란에 타자가 되는지, Cmd+V keydown이 페이지에 오는지 | 체크 11 | `#keyPaste` 버튼이 경로다. 타자도 버튼도 안 되면 `Browser` 버튼으로 연 페이지에서 넣는다 |
| Live의 자식 프로세스에서 `security -i`의 `add-generic-password -U`가 대화상자 없이 쓰는지. 터미널 명령으로 만든 항목을 고칠 때도 같은지 | 체크 11, 13 | 대화상자가 뜨면 허용을 누르면 된다고 `panel-setup.md`에 적는다. 5 s 안에 끝나지 않으면 `keychain_failed`가 나온다. 이때는 시간 한도를 30 s로 올리는 것을 planner에게 돌려보낸다 |
| `os.userInfo().username`이 터미널의 `$USER`와 같은지 | 체크 13의 다시 저장 | `keychain_mismatch`가 나오면 지우기 뒤 다시 저장한다 |
| 다른 조직의 키로 바꾼 뒤 앞 대화(thinking 블록 포함)를 API가 받는지 | 사용자가 키 둘을 가졌을 때만 볼 수 있다 | 400이 나오면 지금의 문구가 `New chat`을 안내한다. 설계는 바꾸지 않는다 |
| 프롬프트 캐시는 조직 단위라서 키를 바꾸면 한 번 다시 쓴다 | 비용 툴팁 | 없음(비용만) |

확인된 것(2026-12-31, 구현자가 임시 Keychain 파일로 확인. 자세한 내용은 `docs/api-findings.md`). 위 표에서 뺐다.

- `security -i`는 마지막 명령의 종료 코드를 돌려준다. `-U` 없이 같은 항목을 두 번 더하면 45다. 예외는 없는 Keychain 경로다. 이때는 0으로 끝나고 항목이 로그인 Keychain에 만들어진다(10.3절의 경로 검사가 막는다).
- 서비스가 같고 계정이 다른 항목이 둘이면 `add -U`가 둘째 항목을 만든다. `find-generic-password -s`는 먼저 만든 항목을 돌려준다. `delete-generic-password -s`는 먼저 만든 것부터 하나씩 지운다.
- `security create-keychain <경로>`는 사용자의 검색 목록을 바꾸지 않았다. 앞뒤 `list-keychains` 출력이 같았다.
- `node --test`는 `NODE_TEST_CONTEXT`를 준다. 보호 테스트가 통과했다.

Max 밖에서 확인된 것(2026-12-31, 브라우저, `node dist/agent.js`, 임시 Keychain 파일, 가짜 키). Live 안의 확인을 대신하지 않는다.

- 키가 없으면 키 설정이 스스로 열리고 초점은 채팅 입력창에 남는다.
- 형식 오류 문구가 나오고 입력란이 비워진다. 저장하면 `key keychain`으로 바뀐다.
- 키 모양 글은 채팅으로 보내지지 않는다. 틀린 키로 메시지를 보내면 401 문구가 나온다.
- 더블클릭으로는 지워지지 않는다. 1초 뒤 다시 누르면 지워지고 `key missing`이 된다.
- 가짜 키는 에이전트 출력과 `panel.log`에 없다.

### 10.11 구현 순서와 완료 기준

순서:

1. `keychain.ts`(대상, 형식 검사, 테스트 보호)와 `keychain.test`. 이 단계가 끝나기 전에는 쓰기 코드를 실행하지 않는다. 임시 Keychain 파일로 10.10절의 `security` 항목 둘을 확인해 `api-findings.md`에 적는다.
2. `keys.ts`와 `keys.test`. `config.ts`에서 키를 빼고 `config.test`를 고친다. `state.ts`.
3. `apiClient.ts`와 `apiClient.test`. `log.ts`의 `looksLikeKey`. `agent.ts`의 세 곳과 테스트.
4. `ui.ts`의 메시지 둘과 `ui.test`.
5. `main.ts`의 다섯 곳과 메시지 처리. `rg "cfg\.apiKey|cfg\.keySource" m4l/ClaudePanel/agent/src`가 빈 결과다.
6. `ui/index.html`과 `page.test`.
7. `npm run build`, 전체 테스트, 10.8의 수동 확인.
8. 10.9의 문서, `plugin.md` 7절대로 README 세 파일, `cd mcp_server && uv run pytest tests/test_plugin.py`.
9. `bash scripts/install.sh`(새 `agent.js` 복사) 뒤 사용자에게 체크 9~14를 넘긴다.

완료 기준:

1. 10.8의 통과 기준을 모두 만족한다.
2. `grep -r --exclude-dir=node_modules "sk-ant" m4l ~/Library/Logs/ableton-cc`가 빈 결과다(`dist/agent.js`, `dist-test/` 포함). `docs/`는 이 문서와 `panel-setup.md`가 그 글자를 설명에 쓰므로 뺀다.
3. `git status`에서 `Claude Panel.amxd`, `m4l/spec/`, `scripts/install.sh`, `mcp_server/src/`, `remote_script/`가 바뀌지 않았다. 버전은 `0.2.0`이다.
4. 구현자가 실제 Keychain의 `ableton-cc` 항목에 쓰거나 지우지 않았다. 끝 보고에 그렇게 적는다.
5. 끝 보고에 사용자가 확인할 체크 9~14와 10.10절의 미검증 항목을 그대로 적는다.
