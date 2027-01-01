# Claude Panel agent

node.script 에이전트(TypeScript)다. 설계는 `docs/design/phase-5.md` 4절. 런타임 파일은 `../dist/agent.js` 하나이고(SDK, `ws`, `../ui/index.html`, `../policy.json`, 스킬 6개 포함), `max-api`만 외부 모듈이다.

## 빌드

```bash
npm --prefix m4l/ClaudePanel/agent install      # 버전은 package.json에 고정, package-lock.json 커밋
npm --prefix m4l/ClaudePanel/agent run build    # -> m4l/ClaudePanel/dist/agent.js
npm --prefix m4l/ClaudePanel/agent run typecheck
```

## 테스트

```bash
npm --prefix m4l/ClaudePanel/agent test         # test/*.test.ts -> dist-test/ 번들 -> node --test
```

가짜 Anthropic 클라이언트와 가짜 MCP를 주입한다. 실제 API나 Live에는 연결하지 않는다.

## Max 없이 실행 (개발)

`max-api`가 없으면 stub으로 떨어지고, outlet 메시지는 stdout에, 로그는 stderr와 `~/Library/Logs/ableton-cc/panel.log`에 나온다.

```bash
cd m4l/ClaudePanel/dist
node agent.js                          # "ClaudePanel UI: http://127.0.0.1:<port>/?k=<nonce>" 를 브라우저로 연다
ABLETON_CC_SPAWN=0 node agent.js       # MCP HTTP 서버를 띄우지 않는다(이미 떠 있는 것만 쓴다)
ABLETON_CC_HTTP_PORT=18765 node agent.js
```

키를 저장하고 지우는 것을 시험할 때는 임시 Keychain 파일을 쓴다. 아래 두 변수는 프로세스 환경에서만 읽는다. env 파일에 적으면 무시된다.

```bash
security create-keychain -p test /tmp/dev.keychain-db
ABLETON_CC_KEYCHAIN_PATH=/tmp/dev.keychain-db ABLETON_CC_KEYCHAIN_SERVICE=ableton-cc-dev node agent.js
security delete-keychain /tmp/dev.keychain-db   # 끝난 뒤
```

두 변수가 없으면 에이전트는 사용자의 실제 `ableton-cc` 항목을 읽는다. 이때 저장과 지우기는 `write_disabled`로 거부된다. 실제 항목은 Max 안에서만 바뀐다. `ABLETON_CC_KEYCHAIN_PATH`의 파일이 없거나 Keychain 파일이 아니면 저장이 `keychain_failed`로 끝난다.

Ctrl+C로 끝내면 UI 서버를 닫고, 에이전트가 띄운 MCP HTTP 서버도 stdin이 닫혀 같이 끝난다. 메시지를 보내면 실제 Anthropic API를 호출하므로 비용이 든다.

설정은 `~/.config/ableton-cc/env`(`KEY=value`)나 환경 변수로 준다: `ABLETON_CC_MODEL`(기본 `claude-opus-5-6`), `ABLETON_CC_EFFORT`(기본 `high`), `ABLETON_CC_HTTP_PORT`(8765), `ABLETON_CC_ROOT`, `ABLETON_CC_UV`, `ABLETON_CC_MAX_ITER`(0, 한도 없음), `ABLETON_CC_FALLBACKS`(1), `ABLETON_CC_SPAWN`(1).

`claude-opus-5-6`은 30일 데이터 보존이 필요하다. 보존을 끈 조직(ZDR)은 Anthropic이 허용한 경우가 아니면 400을 받는다. 그때는 `ABLETON_CC_MODEL=claude-opus-5-5`로 이전 모델을 쓴다.

이 모델은 앞선 대화가 바뀐 채로 thinking 블록이 돌아오면 400을 낸다. 그래서 `system`, `tools`, 이미 응답을 받은 메시지는 고치지 않고 `messages` 끝에 붙이기만 한다.

API 키는 `ANTHROPIC_API_KEY` 환경 변수 → Keychain의 서비스 `ableton-cc` 항목 → env 파일 순서로 읽는다. Keychain에는 채팅 창의 `API 키` 버튼이나 터미널 명령(`security add-generic-password -s ableton-cc -a "$USER" -w`)으로 넣는다. 실행 중에 키를 바꿔도 대화는 이어진다. 다른 조직의 키로 바꾸면 앞선 응답의 추론(thinking)은 모델에 전달되지 않는다. 에이전트는 키를 페이지로 돌려보내지 않는다. 키는 로그와 Max 콘솔에 나오지 않는다.

Anthropic SDK는 프로세스 환경의 `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`도 읽는다. `ANTHROPIC_BASE_URL`이 있으면 요청과 키가 그 주소로 간다. Claude Code 세션의 셸에는 이 변수가 있을 수 있으므로, 그 셸에서 `node agent.js`로 띄워 본 결과는 Anthropic API의 결과가 아닐 수 있다.

## 구성

| 파일 | 역할 |
|---|---|
| `src/main.ts` | max-api 핸들러(`new`, `abort`, `browser`, `update`), outlet `url`/`state`/`label`/`status`/`cost`/`update`/`restart`, 연결 순서 |
| `src/agent.ts` | 에이전트 루프(스트리밍, stop_reason, 병렬 도구, 확인, 중단) |
| `src/ui.ts` + `../ui/index.html` | 127.0.0.1 임시 포트 HTTP + WebSocket(`?k=<nonce>` 필요) |
| `src/clipboard.ts` | 클립보드 브리지: 읽기 `pbpaste` + `osascript`(PNGf/TIFF, Finder에서 복사한 이미지 파일) → `sips`로 1568 px 이하 PNG, 쓰기 `pbcopy` |
| `src/mcp.ts`, `src/serverLauncher.ts` | MCP streamable HTTP 클라이언트(Bearer 토큰), `/health` 확인과 서버 spawn |
| `src/tools.ts`, `src/policy.ts`, `src/skills.ts`, `src/prompt.ts` | 도구 변환·확인 정책·`read_skill`·시스템 프롬프트 |
| `src/keys.ts`, `src/keychain.ts` | 쓰는 키와 출처, 저장·지우기, 로그에서 가릴 글 목록(`KeyStore`), `/usr/bin/security` 호출 |
| `src/update.ts` | 장치의 `Update` 버튼이 하는 일(`docs/design/panel-update.md`): 사전 확인, `git fetch`와 fast-forward, 빌드, `scripts/install.sh`, 재시작 인계 파일. 셸 없이 고정된 명령만 실행한다 |
| `src/apiClient.ts` | 실행 중에 키를 바꾸는 API 클라이언트(`SwappableClient`) |
| `src/config.ts`, `src/cost.ts`, `src/log.ts`, `src/state.ts` | 설정·비용·로그·상태. `state.ts`는 페이지로 가는 상태 이벤트와 장치 화면에 보일 점, 상태 글, 모델 줄을 정한다(`deviceState`) |

## 키 메시지

- UI→agent `{type:"key_set", id, key}`, `{type:"key_clear", id}`. `key`는 1024자까지 받는다. 형식은 `KeyStore.save`가 검사한다(영문, 숫자, `_`, `-`, 20~256자).
- agent→UI `{type:"key_result", id, op:"set"|"clear", ok, error?, message, keySource, keyStored}`. 요청한 소켓에만 보낸다. 키는 싣지 않는다. `error`는 `invalid_format`, `write_disabled`, `busy`, `keychain_failed`, `keychain_mismatch` 가운데 하나다.
- `state` 이벤트의 `keySource`, `keyStored`, `keyWritable`, `keyHelp`가 키의 상태다. `key_result`보다 먼저 모든 소켓에 간다.
- 키 메시지는 대화 기록에 들어가지 않는다. 채팅 메시지에 키로 보이는 글이 있으면 에이전트가 보내지 않는다.

## 입력창·클립보드·이미지

Live 안의 jweb(CEF) 창에는 Cmd+V/C/X가 안 들어오거나(Max·Live 메뉴가 가져감) async Clipboard API가 없을 수 있어서, 페이지는 네이티브 클립보드에 기대지 않고 WebSocket으로 node에 맡긴다. 브라우저(Browser 버튼)에서도 같은 경로가 돈다.

- WS 메시지(4.6에 추가): UI→agent `{type:"clipboard_read", id}` → agent→UI `{type:"clipboard", id, text?, image?: {media_type, data, width?, height?}}` 또는 `{type:"clipboard", id, error}`. UI→agent `{type:"clipboard_write", text, id?}`(id가 있으면 `{type:"clipboard", id, ok:true}` 또는 `error`로 답한다). `HttpUi`가 직접 처리하고 에이전트로 넘기지 않는다.
- `{type:"user", text, images?: [{media_type, data, thumb?}]}`: user 턴 content는 `[snapshot, ...image 블록, text]`. 형식 png/jpeg/gif/webp, 5장, 장당 base64 3.5 MB를 에이전트도 검사한다(넘으면 `error` 이벤트, 요청 안 보냄). `thumb`(페이지가 만든 160 px JPEG data URL, 48 KB 이하)는 기록 재전송용으로만 남고 API에는 안 간다. 이미지 없는 메시지는 예전과 똑같은 요청이다. 로그에는 장수와 크기만 적는다. WS 최대 메시지는 24 MiB.
- 페이지: Cmd+V(가로채서 node로 읽기, 텍스트는 커서 위치에, 이미지는 첨부), Cmd+C/X(선택을 `pbcopy`로도 보냄, 네이티브 복사는 막지 않음), 입력창 안 Cmd+A, 네이티브 `paste` 이벤트(이미지 파일→첨부, 한 번만 삽입), **붙여넣기**·**이미지** 버튼, 이미지·`.txt`·`.md` 끌어다 놓기, 첨부 썸네일과 ×, 브라우저 쪽 이미지는 canvas로 1568 px 이하(PNG, 1 MB 넘는 JPEG는 JPEG q0.9), 답변·도구 칩의 **복사** 버튼, IME 조합 중 Enter는 전송 안 함, 입력창 8줄까지 늘어남.
- Live 안에서만 확인할 수 있는 것: jweb에 Cmd+V/C/X keydown이 들어오는지(안 들어오면 **붙여넣기** 버튼이 경로다), jweb에서 파일 선택 대화상자와 Finder 끌어다 놓기가 되는지.
