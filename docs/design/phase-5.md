# Phase 5 상세 설계 — Live 패널 (Claude Panel)

작성: fable-planner, 2026-10-23. 구현: Opus 5.5(high). 기준: `docs/PLAN.md` 4절·Phase 5, `docs/design/av-1.md` 5절(생성 파이프라인), `docs/api-findings.md` AV 절(`.amxd` 직접 생성, symlink 미지원, shortname), 현재 코드(MCP 도구 56개, mcp 2.3.0, `m4l/gen/build.py`·`maxpat.py`, `scripts/install.sh`).
산출물: (1) MCP 서버 HTTP 모드, (2) M4L 장치 `Claude Panel`(`m4l/ClaudePanel/`, AV 파이프라인으로 생성), (3) node.script 에이전트(TypeScript, esbuild 단일 번들), (4) 채팅 UI(HTML 한 파일), (5) 테스트(pytest·node --test)와 Live 체크리스트, (6) `docs/panel-setup.md`.

목표: **Live 안에서 "템포 100으로 바꿔줘"를 치면 Opus 5.5가 같은 56개 MCP 도구로 세트를 바꾸고, 파괴 도구는 패널에서 확인 버튼을 눌러야 실행되며, 턴·세션 비용이 보인다.** Claude Code는 계속 stdio를 쓴다. Remote Script는 바꾸지 않는다.

## 0. 핵심 결정

1. **도구는 MCP 서버 한 곳.** 같은 `create_server()` 객체를 `--http`로 띄워 127.0.0.1:8765 `/mcp`에서 streamable HTTP로 낸다. 패널은 MCP 클라이언트로 붙어 `tools/list`를 Claude 도구 정의로 바꾼다. 패널 전용 로컬 도구는 `read_skill` 하나뿐이다.
2. **HTTP 인증은 bridge 토큰 재사용.** 모든 요청에 `Authorization: Bearer <~/.config/ableton-cc/token>`을 요구한다(없거나 틀리면 401). 바인딩은 127.0.0.1 고정이고 `--host`는 loopback 외 값을 거부한다. 다른 로컬 앱은 토큰 파일(0600)을 읽지 못하므로 Live를 조종할 수 없다.
3. **HTTP 서버는 패널이 필요할 때 띄운다.** 에이전트가 `GET /health`로 확인하고 없으면 `uv run --directory $ABLETON_CC_ROOT/mcp_server ableton-cc-mcp --http --exit-with-stdin`을 spawn한다. 서버는 stdin이 닫히면(장치 제거·Live 종료) 스스로 끝난다. launchd는 쓰지 않는다. 수동 실행용 `scripts/panel_server.sh`를 둔다.
4. **UI 경로: jweb ↔ node.script는 Max 메시지가 아니라 WebSocket이다.** node.script가 127.0.0.1의 임시 포트에서 `index.html`을 서빙하고 같은 포트로 WebSocket을 연다. Max 메시지로는 URL 한 개(`url http://127.0.0.1:<port>/?k=<nonce>`)와 상태·비용 숫자만 오간다. 이유: Max 메시지는 공백·쉼표·세미콜론·`$`를 토큰으로 해석해 채팅 텍스트를 깨뜨린다. WebSocket은 핸드셰이크에 nonce를 요구해 다른 로컬 앱이 붙지 못한다.
5. **채팅 창은 subpatcher 플로팅 창.** 장치 뷰(169 px)에는 상태 두 줄과 버튼 4개(`Open chat`, `Browser`, `New chat`, `Stop`)만 두고, `[p claude_chat]` 안의 `jweb`을 `pcontrol open`으로 띄운다. [미검증] Live 안에서 subpatcher 창이 열리는지. 실패하면 `Browser` 버튼(node가 `open <url>`)으로 같은 UI를 기본 브라우저에서 쓴다. UI는 어차피 웹 페이지라 두 경로가 동일하다.
6. **런타임 파일은 `agent.js` 하나.** esbuild가 SDK·`ws`·UI HTML·스킬 MD까지 `dist/agent.js`(CJS)에 넣는다. 장치 폴더에서 `npm install`은 하지 않는다. `.amxd`는 `m4l/gen/build.py`가 생성한다(Max에서 저장하지 않는다).
7. **안전 정책은 `.claude/settings.json`을 거울처럼 따른다.** `policy.json`의 `confirm` 목록(= settings `ask` 7개)과 `destructiveHint`가 true인 도구는 확인 버튼, `readOnlyHint`는 자유, 나머지 쓰기는 자유(UI 체크박스 "모든 쓰기 확인"을 켜면 확인). pytest가 `policy.json == settings ask`를 고정한다.
8. **모델 호출 규칙(Opus 5.5)**: `thinking` 키를 보내지 않는다(비활성화 불가). `output_config.effort`는 항상 명시(기본 `high`). `tool_choice: {type: "auto"}`만. 스트리밍 + `finalMessage()`. `stop_reason`을 먼저 본다. `fallbacks: "default"` + 베타 헤더 `server-side-fallback-2026-07-01` 기본 켬. 기록은 덧붙이기만 하고 thinking 블록은 그대로 돌려보낸다. 병렬 tool_use의 결과는 user 메시지 하나에 담는다. **SDK 필드명·이벤트명은 코딩 전에 claude-api 스킬의 `typescript/` 문서로 확인한다**(7절).
9. API 키는 Keychain(`security find-generic-password -s ableton-cc -w`) → `~/.config/ableton-cc/env`의 `ANTHROPIC_API_KEY` 순서로 읽는다. 키는 메모리에만 있고 로그·UI·Max 콘솔·`.amxd`·레포에 나오지 않는다(UI는 "key: keychain|env|missing"만).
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

### 4.7 설정·키·로그
- `~/.config/ableton-cc/env`(`KEY=value` 줄, `#` 주석): `ANTHROPIC_API_KEY`(선택), `ABLETON_CC_MODEL`, `ABLETON_CC_EFFORT`, `ABLETON_CC_HTTP_PORT`, `ABLETON_CC_ROOT`, `ABLETON_CC_UV`, `ABLETON_CC_MAX_ITER`, `ABLETON_CC_FALLBACKS`. `install.sh`가 ROOT·UV만 쓴다.
- 키 순서: `process.env.ANTHROPIC_API_KEY` → Keychain → env 파일. 없으면 상태 `key missing`과 UI 안내(`security add-generic-password -s ableton-cc -a "$USER" -w`). [미검증] Live 자식 프로세스에서 `security`가 대화상자 없이 읽는지(CLI로 만든 항목은 보통 프롬프트 없음). 실패 시 env 파일.
- 로그: `~/Library/Logs/ableton-cc/panel.log`(에이전트, 요청 요약·도구 호출·오류. 키·헤더·본문 전체는 안 적음), `mcp-http.log`(spawn한 서버 stderr). `maxApi.post`는 시작·오류 한 줄만.

## 5. 안전·오류 처리

- 네트워크 경계: MCP HTTP(127.0.0.1:8765, Bearer 토큰), UI HTTP/WS(127.0.0.1 임시 포트, URL nonce). 둘 다 비로컬 주소는 바인딩하지 않는다. Anthropic API 외 외부 연결 없음.
- 파괴 도구 7개 + `destructiveHint`는 확인 필수(기본값으로 끌 수 없다). 확인 카드에는 args 전체를 보여 준다. 거부도 모델에 `is_error`로 전달한다.
- 폭주 방지: 요청 600 s, Stop 버튼, 출력 한도 자동 이어 쓰기 턴당 3회, 선택적 `ABLETON_CC_MAX_ITER`. 2026-10-28에 Claude Code 동작에 맞춰 도구 반복 30·`pause_turn` 3 한도와 150k 거부를 없앴다(대신 compaction).
- 서버 생명주기: 패널이 띄운 HTTP 서버는 stdin으로 묶여 장치 제거·Live 종료 때 끝난다. 다른 패널이 그 서버를 쓰고 있었다면 다음 호출에서 재연결·재spawn한다. 포트 충돌(bind 실패)은 "already running"으로 보고 연결만 시도한다.
- Claude Code와 동시 사용: bridge는 다중 클라이언트를 받는다. 두 쪽이 동시에 쓰면 undo 단계가 섞일 수 있으니 `panel-setup.md`에 "한 번에 한 쪽"을 적는다.
- 장애 메시지는 사용자 행동으로 끝낸다: bridge 미연결(Live Control Surface 선택), 서버 없음(`scripts/panel_server.sh`), 키 없음(Keychain 명령), Node 버전.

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
- `config.test`: env 파일 파싱(따옴표·주석·빈 줄), `state` 이벤트와 로그 문자열에 키 문자열이 없음.
- `ui.test`: 임시 포트에 HttpUi 시작, `GET /`이 HTML, nonce 없는 WS는 거부, 맞는 nonce는 `state` 이벤트 수신.

### 6.3 `m4l/tests/test_panel_build.py` (pytest, 기존 `m4l/tests`와 같이 실행)
- spec 빌드 성공, `.amxd` 타입 `audio_effect`, `parameters` 빈 dict, `node.script agent.js` 박스 1개, `textbutton` 4개가 presentation 안(≤169 px), `route url status cost`·`pcontrol`·`p claude_chat` 존재.
- 중첩 patcher: `inlet` 1개·`jweb` 1개, 중첩 lines의 id·inlet/outlet 범위 유효(`test_ids_unique_and_lines_valid` 로직을 함수로 빼서 재사용).
- `policy.json`의 `confirm`이 모두 `TOOLS` 이름.

### 6.4 Live 체크리스트 (`docs/panel-setup.md`, 사용자가 직접)
준비: `npm --prefix m4l/ClaudePanel/agent install && npm --prefix m4l/ClaudePanel/agent run build` → `uv run --python 3.11 m4l/gen/build.py` → `bash scripts/install.sh` → `security add-generic-password -s ableton-cc -a "$USER" -w`. Live는 ClaudeBridge가 선택된 상태.

| # | 단계 | 통과 기준 |
|---|---|---|
| 1 | 빈 세트, 브라우저 User Library > … > Max Audio Effect > Claude Panel을 아무 트랙에 올린다 | 3 s 안에 상태가 `ready 56 tools claude-opus-5-5 high key keychain`. Max Console에 "can't find agent.js" 없음, `node vXX` 줄이 18 이상 |
| 2 | `Open chat` | 플로팅 창에 채팅 UI. 안 열리면 `Browser`로 열리는지 적는다 |
| 3 | "템포 100으로 바꿔줘" | 도구 칩 `set_session_state {tempo: 100}` → Live 템포 100 → 답변 한두 줄. 상단 비용 `turn > 0`, 두 번째 메시지부터 `cache_read > 0`(툴팁) |
| 4 | "Drums라는 MIDI 트랙 만들어줘" → "Drums 트랙 지워줘" | 생성은 확인 없이. 삭제는 확인 카드. **거부** → 모델이 거부를 알림, 트랙 남음. 다시 요청 → **실행** → 삭제, Cmd+Z 1번에 복구 |
| 5 | "92 BPM 붐뱁 8마디 비트 스케치해줘" 중 `Stop` | 턴이 멈추고 다음 입력이 된다. 세션 비용이 계속 누적된다 |
| 6 | 장치를 지운다 | 5 s 안에 `pgrep -f "ableton-cc-mcp --http"`가 비어 있다 |
| 7 | 패널을 다시 올린 채 Claude Code에서 `bridge_status` | 양쪽 모두 응답(stdio 불변) |
| 8 | `ps`·`panel.log`·Max Console·`Log.txt` | 키 문자열(`sk-ant`) 없음, 빨간 오류 없음 |

사용자만 확인할 수 있는 것: 1(검색 경로), 2(subpatcher 창·jweb), 3의 캐시 적중·실제 요금, 4의 확인 UX, 6의 프로세스 종료, Keychain 프롬프트 유무. Opus는 끝 보고에 이 목록을 그대로 적는다.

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
| Keychain 무프롬프트 | 체크 1·3 | env 파일 |
| 프롬프트 캐시 적중(`cache_read_input_tokens > 0`) | 체크 3 | tools/system 직렬화 안정성 점검(정렬·고정 문자열) |
| pydantic 스키마(`$defs`)를 Claude tools가 받는지 | 체크 3 첫 요청 | 4.3의 도구 제외 재시도, 필요 시 서버에서 스키마 인라인 |
| `textbutton`·`jweb`·`node.script` inlet/outlet 수 | `extract_objects.py` 재생성, `test_every_object_is_known` | `_layout` 규칙 |

## 8. 구현 순서

1. `http.py` + `server.py` argparse + `test_http_mode.py`(fake bridge) → `scripts/panel_server.sh`로 실제 서버 띄워 `curl -H "Authorization: Bearer $(cat ~/.config/ableton-cc/token)" http://127.0.0.1:8765/health` 확인.
2. `agent/`: cost·policy·tools·config → Agent 루프 + 가짜 테스트 → ui.ts + index.html → main.ts(max-api) → `npm run build`로 `dist/agent.js`.
3. 터미널에서 번들을 먼저 돌려본다: `node dist/agent.js`는 `max-api`가 없으면 stub(로그만)으로 떨어지게 해서(`try { require("max-api") } catch`), 브라우저로 `http://127.0.0.1:<port>/?k=…`를 열어 체크 3·4를 Live 없이 bridge만 켜고 시연한다.
4. `extract_objects.py`·`maxpat.py` 추가 → `claude_panel.py` → `build.py` → `test_panel_build.py` + 기존 `m4l/tests` 통과.
5. `install.sh` 추가분, `.gitignore`, `docs/panel-setup.md`, `progress.md` → 사용자 체크리스트 요청.

## 9. Phase 5 완료 기준

1. `cd mcp_server && uv run pytest` 전부 통과(HTTP 모드 테스트 포함, 도구 56개), `uv run --python 3.11 --with pytest pytest m4l/tests`, `npm --prefix m4l/ClaudePanel/agent test`, `node --test m4l/AVRender/js/`(AV 회귀) 모두 통과. `m4l/gen/build.py --check`가 깨끗하다.
2. `.mcp.json`과 Claude Code stdio 동작이 바뀌지 않았다(체크 7).
3. Live 체크리스트 1·3·4·6·7·8 통과. 2는 subpatcher 창 또는 Browser 중 하나로 통과하고 결과를 `api-findings.md`에 적는다.
4. 레포·`.amxd`·`dist/agent.js`·로그에 API 키가 없다(`grep -r "sk-ant" m4l docs ~/Library/Logs/ableton-cc` 빈 결과). `policy.json`과 settings `ask`가 테스트로 묶여 있다.
5. `api-findings.md`에 Phase 5 절(Node 버전, 검색 경로, 창, Keychain, 캐시 적중, 실제 턴 비용)을 적고, Opus의 끝 보고에 사용자만 확인할 수 있었던 항목과 결과가 있다.
