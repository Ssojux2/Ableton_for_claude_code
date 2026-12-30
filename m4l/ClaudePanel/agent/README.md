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

Ctrl+C로 끝내면 UI 서버를 닫고, 에이전트가 띄운 MCP HTTP 서버도 stdin이 닫혀 같이 끝난다. 메시지를 보내면 실제 Anthropic API를 호출하므로 비용이 든다.

설정은 `~/.config/ableton-cc/env`(`KEY=value`)나 환경 변수로 준다: `ABLETON_CC_MODEL`(기본 `claude-opus-5-5`), `ABLETON_CC_EFFORT`(기본 `high`), `ABLETON_CC_HTTP_PORT`(8765), `ABLETON_CC_ROOT`, `ABLETON_CC_UV`, `ABLETON_CC_MAX_ITER`(0, 한도 없음), `ABLETON_CC_FALLBACKS`(1), `ABLETON_CC_SPAWN`(1). API 키는 `ANTHROPIC_API_KEY` 환경 변수 → Keychain(`security add-generic-password -s ableton-cc -a "$USER" -w`) → env 파일 순서로 읽는다. 키는 로그·UI·Max 콘솔에 나오지 않는다.

## 구성

| 파일 | 역할 |
|---|---|
| `src/main.ts` | max-api 핸들러(`new`, `abort`, `browser`), outlet `url`/`status`/`cost`, 연결 순서 |
| `src/agent.ts` | 에이전트 루프(스트리밍, stop_reason, 병렬 도구, 확인, 중단) |
| `src/ui.ts` + `../ui/index.html` | 127.0.0.1 임시 포트 HTTP + WebSocket(`?k=<nonce>` 필요) |
| `src/clipboard.ts` | 클립보드 브리지: 읽기 `pbpaste` + `osascript`(PNGf/TIFF, Finder에서 복사한 이미지 파일) → `sips`로 1568 px 이하 PNG, 쓰기 `pbcopy` |
| `src/mcp.ts`, `src/serverLauncher.ts` | MCP streamable HTTP 클라이언트(Bearer 토큰), `/health` 확인과 서버 spawn |
| `src/tools.ts`, `src/policy.ts`, `src/skills.ts`, `src/prompt.ts` | 도구 변환·확인 정책·`read_skill`·시스템 프롬프트 |
| `src/config.ts`, `src/keychain.ts`, `src/cost.ts`, `src/log.ts`, `src/state.ts` | 설정·키·비용·로그·상태 이벤트 |

## 입력창·클립보드·이미지

Live 안의 jweb(CEF) 창에는 Cmd+V/C/X가 안 들어오거나(Max·Live 메뉴가 가져감) async Clipboard API가 없을 수 있어서, 페이지는 네이티브 클립보드에 기대지 않고 WebSocket으로 node에 맡긴다. 브라우저(Browser 버튼)에서도 같은 경로가 돈다.

- WS 메시지(4.6에 추가): UI→agent `{type:"clipboard_read", id}` → agent→UI `{type:"clipboard", id, text?, image?: {media_type, data, width?, height?}}` 또는 `{type:"clipboard", id, error}`. UI→agent `{type:"clipboard_write", text, id?}`(id가 있으면 `{type:"clipboard", id, ok:true}` 또는 `error`로 답한다). `HttpUi`가 직접 처리하고 에이전트로 넘기지 않는다.
- `{type:"user", text, images?: [{media_type, data, thumb?}]}`: user 턴 content는 `[snapshot, ...image 블록, text]`. 형식 png/jpeg/gif/webp, 5장, 장당 base64 3.5 MB를 에이전트도 검사한다(넘으면 `error` 이벤트, 요청 안 보냄). `thumb`(페이지가 만든 160 px JPEG data URL, 48 KB 이하)는 기록 재전송용으로만 남고 API에는 안 간다. 이미지 없는 메시지는 예전과 똑같은 요청이다. 로그에는 장수와 크기만 적는다. WS 최대 메시지는 24 MiB.
- 페이지: Cmd+V(가로채서 node로 읽기, 텍스트는 커서 위치에, 이미지는 첨부), Cmd+C/X(선택을 `pbcopy`로도 보냄, 네이티브 복사는 막지 않음), 입력창 안 Cmd+A, 네이티브 `paste` 이벤트(이미지 파일→첨부, 한 번만 삽입), **붙여넣기**·**이미지** 버튼, 이미지·`.txt`·`.md` 끌어다 놓기, 첨부 썸네일과 ×, 브라우저 쪽 이미지는 canvas로 1568 px 이하(PNG, 1 MB 넘는 JPEG는 JPEG q0.9), 답변·도구 칩의 **복사** 버튼, IME 조합 중 Enter는 전송 안 함, 입력창 8줄까지 늘어남.
- Live 안에서만 확인할 수 있는 것: jweb에 Cmd+V/C/X keydown이 들어오는지(안 들어오면 **붙여넣기** 버튼이 경로다), jweb에서 파일 선택 대화상자와 Finder 끌어다 놓기가 되는지.
