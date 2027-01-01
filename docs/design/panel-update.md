# 설계: Claude Panel의 Update 버튼

작성: fable-planner, 2027-01-01. 구현: Opus 5.6(high). 기준: Live 12.4.17, 패널 에이전트(Node 22.18.0, `@watch 0`), `scripts/install.sh`, MCP 도구 56개.
산출물: 장치 화면의 `Update` 버튼과 업데이트 줄, 에이전트 모듈 `update.ts`, 패치의 재시작 경로, 채팅 창의 업데이트 상자, 테스트, 문서.
목표: 사용자가 장치의 `Update`를 한 번 누르면 레포가 `origin/main`까지 fast-forward되고, 패널이 새 에이전트로 다시 시작하고, 무엇이 바뀌었는지와 직접 할 일이 보인다.

개정: 2027-01-02, 장치 화면을 다시 설계했다. 2절의 좌표와 "넷째 줄", `route` 글은 옛것이다. 지금 기준은 `m4l/spec/claude_panel.py`다. `Update` 버튼이 업데이트를 시작하는 유일한 길이라는 것과 재시작 배선은 그대로다. "`live.*` 상자를 더하지 않는다"는 "Live 파라미터가 되는 상자를 더하지 않는다"로 읽는다. 구분선 `live.line`은 파라미터가 아니다. 장치의 업데이트 줄에 나오는 글도 바꿨다(`Latest version · <7자>`, `Updated to <7자>`, `Not updated: <까닭>`, `Update failed: <단계>`, `Fetching…` 등). 4.1절과 8.3절이 인용한 옛 글(`up to date`, `stopped: …`, `failed: …`)은 `update.ts`의 것으로 읽는다.

Live에서 확인해야 하는 것은 [미검증]으로 적고 10절에 모았다. 버튼 클릭은 화면 조작이므로 Live 확인은 사용자가 한다.

## 0. 핵심 결정

설계에서 정한 것.

1. 업데이트를 시작하는 길은 하나다. 장치의 `textbutton`이 Max 메시지 `update`를 `node.script`로 보낸다. MCP 도구, `tools.ts`, `live.*` 파라미터, 채팅 창의 WebSocket 메시지에는 넣지 않는다. 도구는 56개 그대로다.
2. 채팅 창은 진행과 결과를 보여 주기만 한다. `parseUiMessage`에 `update`를 더하지 않는다.
3. 실행하는 명령은 6절의 표가 전부다. 셸을 쓰지 않는다. 인자는 코드에 적힌 값과, `git rev-parse`가 돌려준 40자 커밋뿐이다.
4. 브랜치 이름은 `main`으로 고정한다. 원격은 `origin`으로 고정한다. 버튼은 origin의 주소를 읽지도 바꾸지도 않는다.
5. 레포에는 fetch와 fast-forward만 한다. `reset`, `stash`, `checkout`, `switch`, `clean`, `pull`, `rebase`는 부르지 않는다.
6. 사용자의 git hook은 실행하지 않는다(`-c core.hooksPath=/dev/null`). 버튼이 실행하는 것을 6절의 표로 한정하려는 것이다.
7. 모든 단계는 디스크 상태로 "해야 하는가"를 정한다(3.3절). 중간에 실패해도 다시 누르면 남은 단계부터 이어진다. `__BUILD__`는 빌드 시각이라 빌드할 때마다 달라진다. 그래서 "빌드해 보고 비교"는 쓰지 않는다.
8. `build.mjs`가 빌드한 커밋을 남긴다. 번들 안의 `__COMMIT__`과 `dist/agent.json`이다.
9. 이미 최신이면 아무것도 하지 않는다. "최신"의 뜻은 넷이 모두 참인 것이다: HEAD가 `origin/main`과 같거나 앞서 있다, `dist/agent.json`의 커밋이 HEAD다, 설치된 `agent.js`가 `dist/agent.js`와 같다, 설치된 `agent.js` 안에 지금 도는 `__BUILD__`가 있다. 하나라도 아니면 남은 단계를 한다.
10. 의존성 설치는 `npm ci --ignore-scripts`다. `package-lock.json`을 고치지 않는다. 의존성의 설치 스크립트를 실행하지 않는다.
11. `.amxd`는 레포에 커밋된 것을 쓴다. 버튼은 `m4l/gen/build.py`를 실행하지 않는다.
12. `install.sh`는 인자 없이 부른다. Remote Script의 symlink가 다른 폴더를 가리키거나 복사로 설치돼 있으면 시작 전에 멈춘다(3.1절 P9). `install.sh`는 바꾸지 않는다.
13. 재시작은 패치가 한다. 에이전트가 `restart`를 보내면 패치가 `script stop` → 3000 ms → `script start`를 한다. 에이전트는 `restart`를 보내기 전에 정리를 끝내 두고, 멈추라는 신호를 받으면 바로 끝난다(5.3절). [미검증] `@watch 0`에서 `script start`가 새 `agent.js`를 읽는지(10절 1번).
14. 재시작하면 대화, 세션 비용, 채팅 주소가 사라진다. 그래서 옛 에이전트가 결과를 `~/.config/ableton-cc/update-handoff.json`에 적고, 새 에이전트가 읽어 보여 준 뒤 지운다.
15. 새 에이전트는 자기 `__BUILD__`가 인계 파일의 옛 `__BUILD__`와 같으면 "옛 에이전트가 읽혔다"고 알린다. 13번의 미검증 항목이 실패하면 이 문구가 뜬다.
16. 업데이트하는 동안 새 메시지를 받지 않는다. 대화 턴이 도는 중이면 업데이트를 시작하지 않는다.
17. 장치 줄에는 고정된 영어 낱말과 7자 커밋만 보낸다. 커밋 제목과 파일 이름은 채팅 창에만 보낸다. 모델에게는 아무것도 보내지 않는다.

사용자가 정할 것. 권장안대로 설계했다.

| 번호 | 정할 것 | 권장 |
|---|---|---|
| U1 | 대화가 있을 때 한 번 더 누르게 할지 | 하지 않는다. 요청이 "누르면 바로 업데이트"다. 버튼을 다른 버튼과 다른 줄에 둔다. 바꾸면 3.1절에 P2b(5초 안에 다시 누르기)를 더한다 |
| U2 | 채팅 창에도 `Update` 버튼을 둘지 | 두지 않는다(결정 1, 2). 두면 페이지의 결함이 업데이트를 시작하는 길이 된다 |
| U3 | Remote Script를 복사로 설치한 checkout | 버튼이 멈추고 명령을 보여 준다. 대안은 `install.sh --copy`를 부르는 것이다. 그러면 버튼이 설치된 폴더를 지우고 다시 복사한다 |
| U4 | `install.sh`가 `ABLETON_CC_NODE`, `ABLETON_CC_NPM`을 env 파일에 적게 할지 | 지금은 하지 않는다. 사용자가 손으로 적을 수 있다(5.4절). 하게 되면 `scripts/tests/test_shell_scripts.sh`의 env 단언 다섯을 함께 고친다 |
| U5 | 플러그인 버전 | 올리지 않는다. 패널 키 입력 때와 같다(`docs/progress.md`) |

## 1. 파일

```
m4l/spec/claude_panel.py                    변경: Update 버튼, 업데이트 줄, route, 재시작 경로 (2절)
m4l/ClaudePanel/Claude Panel.amxd, .maxpat  재생성: uv run --python 3.11 m4l/gen/build.py
m4l/ClaudePanel/agent/build.mjs             변경: __COMMIT__, dist/agent.json (5.1절)
m4l/ClaudePanel/agent/src/globals.d.ts      변경: declare const __COMMIT__: string
m4l/ClaudePanel/agent/src/update.ts         신규 (5.2절)
m4l/ClaudePanel/agent/src/config.ts         변경: node, npm (5.4절)
m4l/ClaudePanel/agent/src/serverLauncher.ts 변경: spawnedServerAlive() (5.3절)
m4l/ClaudePanel/agent/src/state.ts          변경: commit 필드
m4l/ClaudePanel/agent/src/main.ts           변경: update 핸들러, 인계 파일, 재시작, submit 막기 (5.3절)
m4l/ClaudePanel/ui/index.html               변경: 업데이트 상자, restarting 처리 (5.5절)
m4l/ClaudePanel/agent/test/update.test.ts   신규 (8.1절)
m4l/ClaudePanel/agent/test/ui.test.ts, page.test.ts, config.test.ts   변경 (8.1절)
m4l/tests/test_panel_build.py               변경 (8.2절)
docs/panel-setup.md                         변경: 4절 "업데이트", 체크 15~22, 설정 표, 문제 해결 (9절)
README.md, README.ko.md, README.ja.md       변경: 업데이트 절 A에 문장 하나씩 (9절)
docs/PLAN.md                                변경: Phase 5 요약에 한 줄 (9절)
docs/api-findings.md, docs/progress.md      변경: 확인 결과, 진행 기록
```

바꾸지 않는 것: `scripts/install.sh`, MCP 서버, Remote Script, `tools.ts`, `policy.json`, 허락 목록 세 곳, `ui.ts`.

## 2. 패치 (`m4l/spec/claude_panel.py`)

장치 화면. 지금 줄은 그대로 둔다. 넷째 줄을 더한다.

| 줄 | 내용 | presentation |
|---|---|---|
| 1 | 상태 줄(지금과 같다) | `(8, 4, 284, 18)` |
| 2 | 비용 줄(지금과 같다) | `(8, 24, 284, 18)` |
| 3 | `Open chat`, `Browser`, `New chat`, `Stop`(지금과 같다) | y 50 |
| 4 | `textbutton` `Update` | `(8, 76, 66, 20)` |
| 4 | `comment` 업데이트 줄. 처음 글은 `version …` | `(80, 77, 212, 18)` |

선.

- `Update` 버튼 → `message` `update` → `node.script`. 지금 버튼과 같은 방식이다. `buttons` 목록 밖에서 따로 만든다(줄이 다르다).
- `route url status cost`를 `route url status cost update restart`로 바꾼다.
- `route` outlet 3 → `prepend set` → 업데이트 줄.
- `route` outlet 4 → `t b b`. 오른쪽 outlet → `message` `script stop` → `node.script`. 왼쪽 outlet → `delay 3000` → 지금 있는 `message` `script start`.
- `script start` 메시지 상자는 하나다. `live.thisdevice` 쪽과 `delay 3000` 쪽이 같은 상자로 들어간다.
- 3000 ms의 까닭: 옛 프로세스가 끝나기 전에 `script start`가 오면 무시될 수 있다. 지금 `shutdown()`은 길게는 2000 ms를 기다린다. 5.3절이 이 기다림을 없애지만 여유를 둔다.

지킬 것.

- `live.*` 상자를 더하지 않는다. `parameters`는 빈 dict다.
- `receive`, `r`, `udpreceive` 같은 받는 상자를 두지 않는다. Phase 7c의 `max_send`는 `[receive claude.<이름>]`으로만 보낸다. 이 패치에 그 상자가 없으면 모델이 `update`를 보낼 길이 없다.
- `node.script agent.js @watch 0`은 그대로다.

에이전트와 패치 사이의 메시지.

| 방향 | 메시지 | 뜻 |
|---|---|---|
| 패치 → 에이전트 | `update` | 버튼을 눌렀다. 인자는 버린다 |
| 에이전트 → 패치 | `update <낱말…>` | 업데이트 줄의 글(4.1절) |
| 에이전트 → 패치 | `restart` | 에이전트를 멈췄다가 다시 시작한다 |

## 3. 동작 순서

### 3.1 사전 확인

아무것도 바꾸지 않는다. 하나라도 걸리면 멈추고 4.2절의 문구를 보여 준다. 위에서부터 본다.

| 번호 | 확인 | 방법 | 걸리면 |
|---|---|---|---|
| P1 | 업데이트가 이미 도는 중 | 에이전트의 `updating` | 무시한다. 글도 바꾸지 않는다 |
| P2 | 대화 턴이 도는 중 | `agent?.isBusy` | `busy` |
| P3 | 레포 위치를 모른다 | `cfg.root`가 `null` | `no_root` |
| P4 | checkout이 아니다 | `<root>/.git`이 없다 | `not_checkout` |
| P5 | `git`을 찾지 못했다 | 5.4절 | `no_git` |
| P6 | 다른 저장소의 하위 폴더다 | `git rev-parse --show-toplevel`의 실제 경로가 `<root>`의 실제 경로와 다르다 | `not_checkout` |
| P7 | `main`이 아니다 | `git symbolic-ref --quiet --short HEAD`의 출력이 `main`이 아니다. 종료 코드 1은 브랜치가 아닌 커밋이다 | `not_main` |
| P8 | 추적 파일에 고친 것이 있다 | `git status --porcelain --untracked-files=no`의 출력이 비어 있지 않다 | `dirty` |
| P9 | Remote Script 설치가 이 레포의 symlink가 아니다 | `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`를 `lstat`한다. symlink인데 실제 경로가 `<root>/remote_script/ClaudeBridge`와 다르면 `other_link`. symlink가 아닌 폴더면 `copy_install`. 없거나 맞는 symlink면 통과 | `other_link`, `copy_install` |

P9의 까닭: `install.sh`는 다른 폴더를 가리키는 symlink를 지우고 이 레포로 다시 건다. 복사로 설치한 폴더가 있으면 장치를 복사하기 전에 오류로 끝난다.

### 3.2 단계

모든 `git` 명령은 `git -C <root>`로 부르고 `cwd`도 `<root>`다. 표의 `NOHOOK`은 `-c core.hooksPath=/dev/null`이다.

| 번호 | 단계 | 명령(인자 그대로) | 타임아웃 | 실패하면 |
|---|---|---|---|---|
| S1 | fetch | `git NOHOOK fetch --no-tags --no-recurse-submodules origin +refs/heads/main:refs/remotes/origin/main` | 60 s | `fetch`. 레포는 그대로다 |
| S2 | 비교 | `git rev-parse HEAD` → `ORIG`. `git rev-parse refs/remotes/origin/main` → `REMOTE`. 둘 다 `/^[0-9a-f]{40}$/`여야 한다. `git merge-base --is-ancestor ORIG REMOTE`, 필요하면 `git merge-base --is-ancestor REMOTE ORIG` | 각 10 s | 아래 표 |
| S3 | fast-forward | `git NOHOOK merge --ff-only REMOTE`(40자 커밋). 뒤에 `git rev-parse HEAD`가 `REMOTE`인지 본다 | 60 s | `merge`. 레포는 그대로다 |
| S4 | 계획 | 3.3절. 명령은 `git cat-file -e <base>^{commit}`, `git diff --name-only -z <base> HEAD` | 각 10 s | 값을 모르는 것으로 본다 |
| S5 | 의존성 | `<npm> ci --ignore-scripts --no-audit --no-fund`. `cwd`는 `<root>/m4l/ClaudePanel/agent` | 300 s | `npm` |
| S6 | 빌드 | `<node> build.mjs`. `cwd`는 같다. 환경 변수 `ABLETON_CC_BUILD_COMMIT=<HEAD>`. 이어서 `<process.execPath> --check <root>/m4l/ClaudePanel/dist/agent.js`(새 번들을 읽을 바로 그 Node로 문법을 본다). 뒤에 `dist/agent.json`의 `commit`이 HEAD인지 본다 | 120 s, 30 s | `build` |
| S7 | 설치 | `/bin/bash scripts/install.sh`. `cwd`는 `<root>`. `uv`가 있는데 stdout에 `synced  mcp_server`가 없으면 보고에 줄을 더한다(4.3절). `install.sh`는 `uv sync`가 실패해도 0으로 끝나기 때문이다 | 180 s | `install` |
| S8 | 설치 확인 | 지금 도는 `agent.js`(`__filename`)와 `<root>/m4l/ClaudePanel/dist/agent.js`의 바이트를 비교한다 | - | `verify` |
| S9 | 재시작 | 인계 파일을 쓴다 → MCP 서버를 정리한다(5.3절) → `update restarting` → `restart` | 10 s | `restart` |
| S10 | 보고 | 새 에이전트가 인계 파일을 읽어 보여 준다(4.3절) | - | - |

S2의 갈래.

| 조건 | 뜻 | 다음 |
|---|---|---|
| `ORIG`와 `REMOTE`가 같다 | 같다 | S4 |
| 첫 `is-ancestor`가 0 | 뒤처졌다 | S3 |
| 둘째 `is-ancestor`가 0 | 로컬이 앞서 있다. 받을 것이 없다 | S4. 보고에 "로컬 커밋 N개가 origin에 없습니다"를 넣는다 |
| 둘 다 1 | 갈라졌다 | `diverged`. 레포는 그대로다 |
| 종료 코드가 0과 1이 아니다 | 오류 | `fetch` |

N은 `git rev-list --count REMOTE..ORIG`다.

S8의 까닭: `install.sh`는 `agent.js`가 없으면 `skipped`를 찍고 0으로 끝난다. User Library가 기본 위치가 아니면 다른 곳에 복사한다. 그래서 종료 코드가 아니라 바이트로 확인한다.

S5 뒤와 S7 뒤에는 추적 파일이 그대로인지 본다(`git status --porcelain --untracked-files=no`). 바뀌었으면 보고에 그 파일을 적는다. 되돌리지는 않는다.

### 3.3 무엇을 할지 정하기

`base`는 `dist/agent.json`의 `commit`이다. 40자 커밋이고 `git cat-file -e`가 0일 때만 쓴다. 아니면 `null`이다.

| 값 | 참인 조건 |
|---|---|
| `buildNeeded` | `dist/agent.js`가 없다. 또는 `base`가 HEAD가 아니다 |
| `depsNeeded` | `buildNeeded`가 참이고, 다음 중 하나다: `node_modules/esbuild/package.json`이 없다, `base`가 `null`이다, `base`와 HEAD 사이에 `m4l/ClaudePanel/agent/package-lock.json`이나 `package.json`이 바뀌었다 |
| `installed` | 지금 도는 `agent.js`와 `dist/agent.js`의 바이트가 같다 |
| `running` | 지금 도는 `agent.js` 파일의 글에 `__BUILD__` 값이 들어 있다 |
| `current` | HEAD가 S3에서 움직이지 않았다, `buildNeeded`가 거짓이다, `installed`와 `running`이 참이다 |

- `current`면 "이미 최신"으로 끝낸다. S5~S9를 하지 않는다.
- 아니면 S5(`depsNeeded`일 때), S6(`buildNeeded`일 때), S7(늘), S8(늘), S9(`running`을 다시 보아 거짓일 때)를 한다.
- 이 규칙이 다루는 경우: 터미널에서 `git pull`만 한 경우(`base`가 HEAD가 아니다), 빌드하고 설치하지 않은 경우(`installed`가 거짓), 설치하고 재시작하지 못한 경우(`running`이 거짓), 앞의 업데이트가 중간에 실패한 경우.
- 보고의 비교 기준 `from`은 `base`다. `base`가 `null`이면 `ORIG`다(HEAD가 움직였을 때). 둘 다 아니면 없다.

### 3.4 업데이트하는 동안

- `submit`은 보내지 않고 "업데이트 중입니다. 끝난 뒤 다시 보내세요."를 오류로 보여 준다.
- `New chat`, `Stop`, 키 설정은 그대로 된다.
- 개발 실행(`node dist/agent.js`, `max-api` 없음)에서는 S9를 하지 않는다. "에이전트를 다시 실행하세요."로 끝낸다.

## 4. 표시

### 4.1 장치의 업데이트 줄

영어 낱말과 7자 커밋만 쓴다. `maxWords`를 거친다. 35자를 넘기지 않는다.

| 때 | 글 |
|---|---|
| 에이전트 시작 | `version <7자>`. 커밋을 모르면 `version unknown` |
| 단계 | `checking`, `fetching`, `merging`, `installing deps`, `building`, `installing`, `restarting` |
| 이미 최신 | `up to date <7자>` |
| 재시작 뒤 성공 | `updated <7자>`. 직접 할 일이 있으면 `updated <7자> see chat` |
| 멈춤 | `stopped: <까닭>`. 까닭은 `turn running`, `no repo path`, `git not found`, `not a git checkout`, `not on main`, `local changes`, `other checkout linked`, `copy install`, `diverged` |
| 실패 | `failed: <단계>`. 단계는 `fetch`, `merge`, `npm`, `build`, `install`, `verify`, `restart` |
| 옛 에이전트가 읽혔다 | `failed: reload device` |

### 4.2 채팅 창의 문구

채팅 창의 업데이트 상자에 줄 단위로 보인다. 표의 `/`는 줄을 나누는 자리다. Max 콘솔에는 장치 줄의 글만 `ClaudePanel update: …`로 찍는다. `<…>`는 채우는 값이다. `<출력>`은 그 명령의 stderr 마지막 3줄이다(`scrub`을 거친다). 타임아웃이면 `시간 초과 <n>초`다.

단계가 도는 동안에는 한 줄만 보인다: "확인하는 중…", "origin에서 받는 중…", "fast-forward하는 중…", "의존성을 설치하는 중…(몇 분 걸릴 수 있습니다)", "빌드하는 중…", "설치하는 중…", "다시 시작합니다.".

| 키 | 문구 |
|---|---|
| `busy` | 대화가 진행 중입니다. 끝나거나 Stop을 누른 뒤 Update를 다시 누르세요. 바뀐 것은 없습니다. |
| `no_root` | 레포 위치를 모릅니다. 레포 폴더에서 `bash scripts/install.sh`를 실행한 뒤 장치를 다시 올리세요. 바뀐 것은 없습니다. |
| `no_git` | git을 찾지 못했습니다. 터미널에서 `xcode-select --install`을 실행하세요. 바뀐 것은 없습니다. |
| `not_checkout` | 이 폴더는 git으로 받은 레포가 아닙니다. 버튼으로 업데이트할 수 없습니다. 바뀐 것은 없습니다. / 플러그인으로 설치했다면 터미널에서 아래 둘을 실행하세요. / `claude plugin marketplace update ableton-cc` / `claude plugin update ableton-cc@ableton-cc` / 그다음 Claude Code에서 `/ableton-cc:setup`을 다시 실행하세요. |
| `not_main` | 지금 브랜치는 `<이름>`입니다. 버튼은 `main`에서만 동작합니다. 터미널에서 `git switch main`을 실행한 뒤 다시 누르세요. 바뀐 것은 없습니다. (브랜치가 아닌 커밋이면 첫 문장이 "지금 브랜치가 아닌 커밋에 있습니다."다) |
| `dirty` | 추적 파일에 고친 것이 있습니다. 버튼은 이 파일을 건드리지 않습니다. 커밋하거나 되돌린 뒤 다시 누르세요. 바뀐 것은 없습니다. / 파일 5개까지 한 줄씩 / 더 있으면 `외 <n>개` |
| `other_link` | Live의 Remote Script가 다른 폴더를 가리킵니다. 여기서 업데이트하면 그 연결이 이 레포로 바뀝니다. 이 레포를 쓰려면 레포 폴더에서 `bash scripts/install.sh`를 직접 실행한 뒤 다시 누르세요. 바뀐 것은 없습니다. |
| `copy_install` | Remote Script가 복사로 설치돼 있습니다. 버튼은 이 경우를 다루지 않습니다. 레포 폴더에서 아래 셋을 차례로 실행한 뒤 장치를 다시 올리세요. 바뀐 것은 없습니다. / `git pull` / `npm --prefix m4l/ClaudePanel/agent run build` / `bash scripts/install.sh --copy` |
| `diverged` | 이 레포의 main이 origin/main과 갈라져 있습니다. 버튼은 fast-forward만 합니다. 바뀐 것은 없습니다. / origin의 기록이 다시 쓰였고 로컬에 지킬 커밋이 없다면 터미널에서 아래 둘을 실행하세요. 로컬에만 있는 커밋 `<n>`개와 고친 추적 파일이 사라집니다. / `git fetch origin` / `git reset --hard origin/main` |
| `fetch` | origin에서 받지 못했습니다(`<출력>`). 레포는 바뀌지 않았습니다. 네트워크를 확인하고, 터미널에서 `git fetch origin`이 되는지 보세요. |
| `merge` | fast-forward하지 못했습니다(`<출력>`). 레포는 바뀌지 않았습니다. 터미널에서 `git merge --ff-only origin/main`의 출력을 확인하세요. |
| `npm`(npm이 없다) | 패널의 의존성이 바뀌었는데 npm을 찾지 못했습니다. 레포는 `<새 7자>`입니다. 패널은 옛 버전으로 돕니다. 레포 폴더에서 `npm --prefix m4l/ClaudePanel/agent ci`를 실행한 뒤 Update를 다시 누르세요. |
| `npm`, `build`, `install` | `<단계 이름>`이 실패했습니다(`<출력>`). 레포는 `<새 7자>`입니다. 패널은 옛 버전으로 돕니다. 고친 뒤 Update를 다시 누르면 이 단계부터 이어서 합니다. 손으로 하려면 `docs/panel-setup.md` 4절을 보세요. |
| `verify` | 새 에이전트가 이 장치의 폴더에 들어가지 않았습니다. User Library가 기본 위치가 아니거나 장치를 다른 폴더에서 올린 경우입니다. `m4l/ClaudePanel/dist/agent.js`를 이 장치의 `.amxd`가 있는 폴더에 복사한 뒤 장치를 다시 올리세요. |
| `restart` | 설치는 끝났지만 에이전트가 다시 시작되지 않았습니다. 장치를 지우고 브라우저에서 다시 올리세요. |
| `reloaded_old` | 다시 시작했지만 옛 에이전트가 읽혔습니다. 장치를 지우고 브라우저에서 다시 올리세요. |
| `current` | 이미 최신입니다(`<7자>`). (로컬이 앞서 있으면 뒤에 "로컬 커밋 `<n>`개가 origin에 없습니다.") |

### 4.3 성공 보고

재시작 뒤 새 에이전트가 보여 준다. 줄의 순서는 아래와 같다. 해당하지 않는 줄은 뺀다.

```
업데이트했습니다: <from 7자> → <새 7자> (커밋 <n>개)
- <7자> <커밋 제목, 72자까지>          최대 5줄. 더 있으면 "외 <n>개"
직접 할 일:
- 패널 장치가 바뀌었습니다. 이 장치를 지우고 브라우저에서 다시 올리세요.
- AV 장치나 Claude MIDI가 바뀌었습니다. 세트에 올린 그 장치를 다시 올리세요.
- Remote Script의 config.py가 바뀌었습니다. Live를 다시 시작하세요.
- Remote Script가 바뀌었습니다. Live에서 새 세트를 여세요.
- 패널이 띄우지 않은 MCP 서버가 돌고 있습니다. 그 서버를 끄고 다시 띄우세요.
- Claude Code를 쓰고 있으면 /reload-plugins를 실행하세요.
- MCP 서버의 Python 환경을 맞추지 못했습니다. 레포 폴더에서 bash scripts/install.sh를 실행해 출력을 확인하세요.
- 추적 파일이 바뀌었습니다: <파일>. 다음 업데이트 전에 터미널에서 확인하세요.
대화와 세션 비용 표시는 다시 시작하면서 지워졌습니다.
```

- `from`이 없으면 첫 줄은 `업데이트했습니다: <새 7자>`다. 커밋 줄 대신 "무엇이 바뀌었는지 알 수 없습니다. 패널 장치를 다시 올리고 Live에서 새 세트를 여는 것이 안전합니다."를 넣는다.
- 커밋 수는 `git rev-list --count <from>..HEAD`, 제목은 `git log --format=%h%x09%s -n 5 <from>..HEAD`다.
- "직접 할 일"은 `git diff --name-only -z <from> HEAD`의 경로로 정한다.

| 줄 | 경로 조건 |
|---|---|
| 패널 장치 | `m4l/ClaudePanel/Claude Panel.amxd` |
| AV 장치나 Claude MIDI | `m4l/` 아래의 다른 `.amxd` |
| `config.py` | `remote_script/ClaudeBridge/config.py`. 이 줄이 있으면 "새 세트" 줄은 뺀다 |
| Remote Script | `remote_script/ClaudeBridge/` 아래 |
| 패널이 띄우지 않은 MCP 서버 | `mcp_server/`나 `catalog/` 아래가 바뀌었고 `foreignServer()`가 참이다(5.3절) |
| Claude Code | `mcp_server/`, `skills/`, `.claude/`, `.claude-plugin/`, `hooks/`, `agents/`, `catalog/` 아래, 또는 `.mcp.json` |

버튼이 해 주지 못하는 것은 이 목록이 전부다: 장치 다시 올리기, 새 세트 열기, Live 재시작, 패널이 띄우지 않은 MCP 서버, 열려 있는 Claude Code 세션, 같은 세트의 다른 Claude Panel 장치.

## 5. 에이전트

### 5.1 `build.mjs`

- `commit()`: 환경 변수 `ABLETON_CC_BUILD_COMMIT`이 `/^[0-9a-f]{40}$/`면 그 값이다. 아니면 `execFileSync("git", ["-C", here, "rev-parse", "HEAD"])`의 출력이다. `git status --porcelain --untracked-files=no`의 출력이 있으면 뒤에 `-dirty`를 붙인다. 실패하면 `"unknown"`이다. 타임아웃은 각 5초다.
- `define`에 `__COMMIT__`을 더한다. 테스트 번들에도 넣는다.
- 에이전트 빌드가 끝나면 `../dist/agent.json`을 쓴다: `{"commit": "<값>", "build": "<__BUILD__ 값>"}`. `dist/`는 gitignore돼 있다.

### 5.2 `update.ts`

명령 실행을 주입받는다. `keychain.ts`와 같은 방식이다.

```ts
export interface RunResult { code: number | null; stdout: string; stderr: string; timedOut: boolean }
export type Run = (file: string, args: readonly string[],
                   opts: { cwd: string; env: Record<string, string>; timeoutMs: number }) => Promise<RunResult>;
export const spawnRun: Run;   // 기본 구현
export function killActive(): void;   // spawnRun이 돌리는 중인 프로세스 그룹을 끝낸다

export interface Tools { git: string | null; bash: string; node: string; npm: string | null }
export function findTools(cfg: { node: string | null; npm: string | null }, home: string, execPath: string): Tools;
export function childEnv(home: string, tools: Tools, uv: string, from: NodeJS.ProcessEnv): Record<string, string>;

export type Phase = "checking" | "fetching" | "merging" | "installing deps" | "building" | "installing";
export type StopKey = "busy" | "no_root" | "no_git" | "not_checkout" | "not_main" | "dirty" | "other_link" | "copy_install" | "diverged";
export type FailKey = "fetch" | "merge" | "npm" | "build" | "install" | "verify";
export type Outcome =
  | { kind: "stopped"; key: StopKey; device: string; lines: string[] }
  | { kind: "failed"; key: FailKey; device: string; lines: string[] }
  | { kind: "current"; commit: string; device: string; lines: string[] }
  | { kind: "ready"; from: string | null; to: string; restart: boolean; device: string; lines: string[] };

export interface UpdateDeps {
  root: string | null; bundlePath: string; runningBuild: string; home: string;
  tools: Tools; env: Record<string, string>; run: Run;
  busy: () => boolean; foreignServer: () => Promise<boolean>;
  progress: (phase: Phase) => void; log: Logger; secrets: Array<string | null | undefined>;
}
export async function runUpdate(d: UpdateDeps): Promise<Outcome>;   // P2~S8. 던지지 않는다

export interface UpdateEvent { type: "update"; running: boolean; restarting: boolean; lines: string[] }

export function classify(paths: string[]): { panelPatch: boolean; otherDevices: boolean; bridgeConfig: boolean; bridge: boolean; server: boolean; claudeCode: boolean };
export function scrub(text: string, secrets?: Array<string | null | undefined>): string;
export interface Handoff { v: 1; at: string; oldBuild: string; commit: string; device: string; lines: string[] }
export function writeHandoff(confDir: string, h: Handoff): void;          // 권한 600
export function readHandoff(confDir: string, build: string, now: Date): { device: string; lines: string[] } | null;
```

- `ready`는 S8까지 끝난 상태다. `restart`가 참이면 `main.ts`가 S9를 한다. 거짓이면 `lines`를 바로 보여 준다.
- `spawnRun`: `spawn(file, args, {cwd, env, stdio: ["ignore", "pipe", "pipe"], detached: true})`. `shell`을 주지 않는다. stdout과 stderr는 마지막 64 KiB만 둔다. 타임아웃이면 `process.kill(-pid, "SIGKILL")`로 프로세스 그룹을 끝낸다. `npm`과 `install.sh`가 자식을 띄우기 때문이다. 도는 중인 자식의 pid를 모듈에 둔다. `killActive()`가 그 그룹을 같은 방식으로 끝낸다. `detached`라서 에이전트가 끝나도 자식이 남기 때문이다. `NODE_TEST_CONTEXT`가 있고 `file`이 `/bin/bash`면 던진다. 테스트가 실제 `install.sh`를 돌리지 못하게 하는 것이다.
- `childEnv`: 부모의 환경을 물려주지 않는다. 넣는 것은 `HOME`, `USER`, `LOGNAME`, `TMPDIR`, `SSH_AUTH_SOCK`(있을 때), `PATH`, `LC_ALL=C`, `GIT_TERMINAL_PROMPT=0`, `SSH_ASKPASS_REQUIRE=never`뿐이다. `ANTHROPIC_API_KEY`는 들어가지 않는다. `PATH`는 `node`, `npm`, `uv`, `git`이 있는 폴더 뒤에 `/usr/bin:/bin:/usr/sbin:/sbin`을 붙인 것이다. `uv`의 폴더가 있어야 `install.sh`가 `uv sync`를 건너뛰지 않는다.
- `readHandoff`: 파일을 읽고 바로 지운다. `v`가 1이 아니거나, `at`이 1시간보다 오래됐거나, 모양이 다르면 `null`이다. `lines`는 40줄, 줄마다 300자로 자른다. `oldBuild`가 `build`와 같으면 `device`를 `failed: reload device`로 바꾸고 `lines` 앞에 `reloaded_old` 문구를 넣는다.
- `scrub`: `redact()`를 거친 뒤 `://<글>@`를 `://[redacted]@`로 바꾼다. `git fetch`의 오류에 origin 주소가 나올 수 있기 때문이다.
- 커밋 제목은 제어 문자를 지우고 72자로 자른다.

### 5.3 `main.ts`, `serverLauncher.ts`, `state.ts`

- `serverLauncher.ts`: `export function spawnedServerAlive(): boolean`. 모듈의 `child`가 있고 끝나지 않았으면 참이다.
- `foreignServer()`: `spawnedServerAlive()`가 거짓이고 `checkHealth`가 `ok`면 참이다. 다른 곳에서 띄운 서버가 돌고 있다는 뜻이다.
- `state.ts`: `StateEvent`에 `commit: string`(`__COMMIT__`)을 더한다.
- `main.ts`의 상태: `let updating = false`, `let updateView: UpdateEvent | null`.
- 시작할 때: `readHandoff(cfg.confDir, __BUILD__, new Date())`. 있으면 `updateView = {type: "update", running: false, restarting: false, lines}`로 두고 `max.outlet("update", …device)`를 보낸다. 없으면 `max.outlet("update", "version", <7자>)`를 보낸다. `url`을 보내기 전에 한다.
- `ui.onConnect`: `history` 뒤에 `updateView`가 있으면 보낸다.
- `max.addHandler("update", …)`: `updating`이면 돌아간다. 아니면 `updating = true` → `runUpdate(...)` → 결과 처리 → `finally`에서 `updating = false`.
- `progress(phase)`: `max.outlet("update", …)`, `updateView`를 `{running: true, lines: [<단계 글>]}`로 바꿔 broadcast한다.
- 결과 처리: `stopped`, `failed`, `current`, `restart`가 거짓인 `ready`는 장치 줄과 `updateView`(`running: false`)를 바꾸고 끝낸다. `restart`가 참인 `ready`는 아래 순서다.
  1. `writeHandoff`.
  2. `updateView`를 `{running: true, restarting: true, lines: ["다시 시작합니다."]}`로 broadcast한다.
  3. `await bridgeClient.close()` → `stopSpawnedServer()` → `checkHealth`가 `down`이 될 때까지 250 ms 간격으로 3초까지 기다린다. 패널이 띄운 서버가 없으면 기다리지 않는다.
  4. `fastExit = true`로 둔다.
  5. `max.outlet("update", "restarting")` → `max.outlet("restart")`.
  6. 10초 뒤에도 살아 있으면 `fastExit = false`로 돌리고 `restart` 문구를 `{running: false, restarting: false}`로 broadcast한다. 인계 파일은 둔다. 다음 메시지에서 `connect()`가 서버를 다시 띄운다.
- `shutdown()`: 맨 앞에서 `killActive()`를 부른다. 장치를 지우거나 Live를 끝낼 때 도는 중인 `npm`이나 `install.sh`가 남지 않게 한다. `fastExit`가 참이면 기다리지 않고 `process.exit(0)`을 한다. 3번에서 정리가 끝났기 때문이다.
- `submit`: `updating`이면 3.4절의 오류를 보내고 돌아간다.
- 3번의 까닭: 옛 서버가 끝나는 중에 새 에이전트가 health를 보면 `ok`로 읽고 붙었다가 끊긴다. `McpBridge`가 다시 붙기는 하지만 첫 호출이 헛돈다.
- 4번의 까닭: 옛 프로세스가 `script start`보다 먼저 끝나야 한다(2절).

### 5.4 `config.ts`와 도구 찾기

- `Config`에 `node: string | null`, `npm: string | null`을 더한다. `ABLETON_CC_NODE`, `ABLETON_CC_NPM`에서 읽는다. `/`로 시작하고 파일이 있을 때만 쓴다.
- `findTools`가 보는 순서. 처음 있는 것을 쓴다.

| 도구 | 순서 |
|---|---|
| `git` | `/usr/bin/git`, `/opt/homebrew/bin/git`, `/usr/local/bin/git`. 없으면 `null` |
| `bash` | `/bin/bash` |
| `node` | `cfg.node`, `/opt/homebrew/bin/node`, `/usr/local/bin/node`, `~/.volta/bin/node`, `process.execPath` |
| `npm` | `cfg.npm`, `node`와 같은 폴더의 `npm`, `/opt/homebrew/bin/npm`, `/usr/local/bin/npm`, `~/.volta/bin/npm`. 없으면 `null` |

- `uv`는 `cfg.uv`다. 명령으로 부르지 않는다. `PATH`에 그 폴더를 넣을 뿐이다.
- `nvm`처럼 버전마다 경로가 다른 설치는 목록에 없다. `node`는 `process.execPath`로 간다. `npm`은 사용자가 env 파일에 `ABLETON_CC_NPM`을 적는다(U4).

### 5.5 페이지 (`ui/index.html`)

- `#banner` 아래에 `<div id="update" hidden><div id="updateLines"></div><button id="updateClose" class="mini">닫기</button></div>`를 둔다.
- `renderUpdate(ev)`: `#updateLines`를 비우고 `ev.lines`를 줄마다 `div`의 `textContent`로 넣는다. `innerHTML`을 쓰지 않는다. `ev.running`이면 `닫기`를 숨긴다. `restarting = !!ev.restarting`으로 둔다. 재시작이 실패해 `restarting: false`가 오면 페이지가 다시 붙을 수 있어야 한다.
- `닫기`는 상자를 숨기기만 한다. 에이전트로 아무것도 보내지 않는다.
- `ws.onclose`: `restarting`이면 다시 붙지 않는다. 상태 글을 "패널이 다시 시작했습니다. 장치의 Open chat이나 Browser를 다시 누르세요."로 바꾼다. 기본 브라우저의 탭은 옛 주소라서 다시 열어야 한다. jweb 창은 새 `url`을 받아 다시 읽는다.
- `#meta`에 ` · ` 뒤로 `s.commit`의 앞 7자를 더한다.
- `ws.onmessage`에 `case "update": renderUpdate(ev); break;`를 더한다.
- 페이지는 `type: "update"`를 보내지 않는다.

## 6. 보안

실행하는 것. 이 표가 전부다.

| 실행 파일 | 인자 | 어디서 온 코드인가 |
|---|---|---|
| `git` | `rev-parse`, `symbolic-ref`, `status`, `fetch`, `merge-base`, `merge --ff-only`, `cat-file -e`, `diff --name-only`, `rev-list --count`, `log`(3.2, 4.3절의 인자) | 사용자 컴퓨터의 git |
| `npm` | `ci --ignore-scripts --no-audit --no-fund` | 사용자 컴퓨터의 npm. 패키지는 레포의 lockfile이 정한 것을 받는다 |
| `node` | `build.mjs`, `--check <dist/agent.js>` | 레포의 빌드 스크립트. `--check`는 실행하지 않고 문법만 본다 |
| `/bin/bash` | `scripts/install.sh` | 레포의 설치 스크립트 |

- 인자에 들어가는 바뀌는 값은 셋이다: `<root>`(env 파일이나 `agent.js` 위치), `git rev-parse`가 준 40자 커밋, `dist/agent.json`의 40자 커밋. 커밋은 정규식으로 검사한다. 채팅 창, 모델, 도구 결과에서 온 글은 들어가지 않는다.
- 실행하지 않는 것: 셸 문자열, `reset`·`stash`·`checkout`·`switch`·`clean`·`pull`·`rebase`·`push`, 사용자의 git hook, 의존성의 설치 스크립트, `m4l/gen/build.py`, `install.sh --copy`, `install.sh --uninstall`.
- **네트워크에서 받은 코드를 실행한다.** fast-forward 뒤에 도는 `build.mjs`, `install.sh`, 새 `agent.js`는 방금 origin에서 받은 것이다. `npm ci`가 받은 esbuild도 빌드에서 실행된다. 범위는 "이 checkout의 `origin`의 `main`에 쓸 수 있는 사람이 이 컴퓨터에서 사용자 권한으로 코드를 실행할 수 있다"이다. 손으로 `git pull` 뒤 `install.sh`를 실행하는 것과 같은 신뢰다. 다른 점은 검토 없이 한 번의 클릭으로 일어난다는 것이다. `docs/panel-setup.md` 4절에 이 문장을 적는다.
- 그래서 시작하는 길을 사용자의 클릭 하나로 둔다(결정 1). 모델의 도구가 부를 수 있으면 프롬프트 주입이 코드 실행으로 이어진다.
- git은 사용자의 git 설정이 정한 프로그램(인증 도우미, ssh)을 스스로 실행한다. 이것은 사용자의 설정이고 origin에서 오지 않는다.
- 자식 프로세스의 환경에는 API 키가 없다(5.2절 `childEnv`). Keychain은 그대로 사용자 권한으로 읽힌다. 이것은 막지 못한다.
- origin에서 온 글(커밋 제목, `git fetch`의 오류 출력)은 페이지에서 `textContent`로만 쓴다. 장치 줄, Max 콘솔, 모델의 입력에는 넣지 않는다.
- 로그(`panel.log`)에 남기는 것: 시작과 끝, 단계 이름·종료 코드·걸린 시간, 옛 커밋과 새 커밋, 실패한 단계의 stderr 마지막 줄(`scrub`을 거친다), `install.sh`의 출력. 남기지 않는 것: 주소에 든 인증 정보, 환경 변수, 키. git의 오류 출력에 origin 주소가 나올 수 있다. 인증 정보만 가린다.
- 인계 파일은 권한 600이고 읽으면 지운다. 들어가는 것은 커밋, 보고 줄, 옛 `__BUILD__`다.

## 7. 처음 한 번

지금 설치된 패치에는 버튼이 없다. 첫 업데이트는 손으로 한다. `docs/panel-setup.md` 4절에 적는다.

1. 레포 폴더에서 `git pull`. 2027-01-01 전에 받은 clone은 origin과 갈라져 있어 실패한다. 그때는 `git fetch origin`과 `git reset --hard origin/main`을 쓴다. 로컬에만 있는 커밋과 고친 추적 파일이 사라진다.
2. `npm --prefix m4l/ClaudePanel/agent ci`
3. `npm --prefix m4l/ClaudePanel/agent run build`
4. `bash scripts/install.sh`
5. Live에서 Claude Panel 장치를 지우고 브라우저에서 다시 올린다. `Update` 버튼과 `version <7자>`가 보이면 된다.

## 8. 테스트

### 8.1 에이전트 (`agent/test/`, `node --test`)

`update.test.ts`. 임시 폴더에 bare 저장소 `origin.git`, 그 clone, 가짜 HOME을 만든다. `git`은 실제 것을 `spawnRun`으로 돌린다. `npm`, `node`, `/bin/bash`는 가짜 `Run`이 받는다. 가짜는 호출을 적어 두고 결과를 흉내 낸다: 빌드는 `dist/agent.js`와 `dist/agent.json`을 쓰고, 설치는 `dist/agent.js`를 `bundlePath`로 복사한다. 실제 `install.sh`는 임시 clone에서도 돌리지 않는다. Remote Script의 symlink를 바꿀 수 있기 때문이다. 테스트용 커밋은 `-c user.name`, `-c user.email`과 `GIT_CONFIG_GLOBAL=/dev/null`로 만든다.

| 번호 | 경우 | 통과 기준 |
|---|---|---|
| T1 | origin이 커밋 하나 앞서 있다 | `ready`, `restart: true`. HEAD가 origin과 같다. 가짜가 받은 호출이 `node build.mjs`, `node --check …`, `bash scripts/install.sh` 순서다. `npm`은 없다. 빌드 호출의 환경에 `ABLETON_CC_BUILD_COMMIT`이 새 HEAD다 |
| T2 | T1에서 `package-lock.json`이 바뀌었다 | `npm ci --ignore-scripts --no-audit --no-fund`가 빌드 앞에 있다 |
| T3 | `node_modules/esbuild`가 없다. `base`가 `null`이다 | 각각 `npm ci`가 있다 |
| T4 | 모두 같다 | `current`. 가짜가 받은 호출이 없다. `git` 호출에 `merge`가 없다 |
| T5 | HEAD는 origin과 같고 `dist/agent.json`이 옛 커밋이다 | 빌드, 설치를 한다. `restart: true`. `from`이 그 옛 커밋이다 |
| T6 | 빌드 커밋은 HEAD고 설치된 파일이 다르다 | 빌드는 없다. 설치는 있다 |
| T7 | 설치된 파일에 `runningBuild`가 없다 | `restart: true`. 있으면 `restart: false` |
| T8 | `busy`가 참 | `stopped busy`. `git` 호출이 하나도 없다 |
| T9 | `root`가 `null`, `.git`이 없는 폴더, 다른 저장소의 하위 폴더 | `no_root`, `not_checkout`, `not_checkout`. `fetch`가 없다 |
| T10 | 브랜치 `work`, 브랜치가 아닌 커밋 | `not_main`. `fetch`가 없다 |
| T11 | 추적 파일을 고쳤다. 추적하지 않는 파일만 있다 | 앞은 `dirty`이고 그 파일이 `lines`에 있다. 뒤는 통과한다 |
| T12 | Remote Script 자리가 다른 폴더의 symlink, 실제 폴더, 없음, 맞는 symlink | `other_link`, `copy_install`, 통과, 통과 |
| T13 | 로컬과 origin이 서로 다른 커밋을 가졌다 | `diverged`. HEAD가 그대로다. `lines`에 `git reset --hard origin/main`과 로컬 커밋 수가 있다 |
| T14 | origin의 기록을 다시 썼다(강제 push) | `diverged`. HEAD와 작업 폴더가 그대로다 |
| T15 | 로컬이 앞서 있다 | `merge`가 없다. `lines`에 `reset`이 없고 "origin에 없습니다"가 있다 |
| T16 | origin 폴더를 지웠다. 가짜 `Run`이 `fetch`에 `timedOut`을 돌려준다 | 둘 다 `failed fetch`. HEAD가 그대로다. 뒤의 것은 `lines`에 `시간 초과 60초`가 있다 |
| T17 | 빌드가 1로 끝난다. 다시 돌리면 성공한다 | 처음은 `failed build`이고 HEAD는 새 커밋이다. 둘째는 `fetch` 뒤 `merge` 없이 빌드부터 하고 `ready`다 |
| T18 | 설치가 0으로 끝나지만 파일을 복사하지 않는다 | `failed verify` |
| T19 | T1이 끝난 뒤 clone에서 `git status --porcelain --untracked-files=no` | 비어 있다 |
| T20 | 모든 `Run` 호출 | `file`이 `tools`의 값이다. `env`에 `ANTHROPIC_API_KEY`가 없고 `GIT_TERMINAL_PROMPT`가 `0`이다. 인자에 `reset`, `stash`, `checkout`, `switch`, `clean`, `pull`, `--copy`가 없다. `fetch`와 `merge`에 `core.hooksPath=/dev/null`이 있다 |
| T21 | `classify` | 4.3절 표의 경로마다 맞는 키가 참이다. `config.py`는 `bridgeConfig`와 `bridge`가 모두 참이다 |
| T22 | `scrub` | `https://user:secret@host/x`에서 `secret`이 빠진다. 키 모양 글이 빠진다 |
| T23 | `writeHandoff` → `readHandoff` | 같은 `lines`. 파일 권한이 600이다. 읽은 뒤 파일이 없다. `oldBuild`가 같으면 `failed: reload device`와 `reloaded_old` 문구다. 1시간이 지났으면 `null`이고 파일이 없다 |
| T24 | `spawnRun`: `sleep 30`을 자식으로 띄우는 `/bin/sh -c`를 타임아웃 200 ms로 | `timedOut`이 참이다. 자식 `sleep`도 끝났다 |
| T25 | `findTools` | env 값이 없는 파일이면 목록으로 넘어간다. `node`의 마지막은 `execPath`다 |
| T26 | `spawnRun`으로 T24의 명령을 타임아웃 30초로 띄우고 100 ms 뒤 `killActive()` | 1초 안에 끝난다. `code`가 `null`이다. 자식 `sleep`도 끝났다. 도는 것이 없을 때 `killActive()`는 아무 일도 하지 않는다 |
| T27 | 설치의 stdout에 `synced  mcp_server`가 없다 | `ready`다. `lines`에 "Python 환경을 맞추지 못했습니다"가 있다 |

고칠 테스트.

| 파일 | 바꿀 것 |
|---|---|
| `ui.test.ts` | `parseUiMessage('{"type":"update"}')`가 `null`이다 |
| `page.test.ts` | `renderUpdate`에 `innerHTML`이 없다. 페이지에 `type: "update"`를 보내는 `send(`가 없다. `ws.onclose`의 처리를 `function socketClosed()`로 뺀다. 그 안에서 `restarting` 검사가 `setTimeout(connect`보다 앞에 있다 |
| `config.test.ts` | `ABLETON_CC_NODE`, `ABLETON_CC_NPM`: 있는 파일이면 그 값, 없는 파일이나 상대 경로면 `null` |

### 8.2 M4L (`m4l/tests/test_panel_build.py`)

| 확인 | 통과 기준 |
|---|---|
| 버튼 | `textbutton`의 글이 `Browser`, `New chat`, `Open chat`, `Stop`, `Update`다. 모두 169 px 안이다. `Update`의 y가 다른 넷보다 크다 |
| route | 글이 `route url status cost update restart`인 상자가 하나다 |
| 시작하는 길 | `Update` 버튼 → `message` `update` → `node.script`로 선이 이어진다 |
| 재시작 | `route` outlet 4 → `t b b`. outlet 1 → `script stop` → `node.script`. outlet 0 → `delay 3000` → `script start` → `node.script`. `script start` 상자는 하나다 |
| 막는 것 | `parameters`가 빈 dict다. `maxclass`가 `live.`로 시작하는 상자가 없다. 글이 `r `, `receive`, `udpreceive`로 시작하는 상자가 없다. `node.script`의 글에 `@watch 0`이 있다 |

`uv run --python 3.11 m4l/gen/build.py --check`가 깨끗해야 한다.

### 8.3 Live 확인 (사용자)

준비. 이 가지에서는 버튼이 `not on main`으로 멈춘다. 그래서 순서가 있다.

1. 이 작업을 `main`에 합치고 push한다.
2. 패널이 쓰는 checkout(`ABLETON_CC_ROOT`)을 `main`에 두고 7절의 "처음 한 번"을 한다.
3. 시험용 clone을 `ABLETON_CC_ROOT`로 쓰지 않는다. `install.sh`가 Remote Script의 symlink를 그 clone으로 바꾼다.

`docs/panel-setup.md` 2절에 체크 15~22로 넣는다.

| # | 할 일 | 통과 기준 |
|---|---|---|
| 15 | 장치를 다시 올린다 | 넷째 줄에 `Update` 버튼과 `version <7자>`가 보인다. 7자가 `git rev-parse --short=7 HEAD`와 같다 |
| 16 | `Update`를 누른다(받을 것이 없는 상태) | 몇 초 안에 `up to date <7자>`. 대화가 그대로 있다. `panel.log`에 빌드와 설치 기록이 없다 |
| 17 | 다른 clone이나 GitHub에서 에이전트 소스(`m4l/ClaudePanel/agent/src/`)를 조금 고친 커밋을 `main`에 올린다. 패널에 메시지를 하나 보낸 뒤 `Update`를 누른다 | 줄이 `fetching` → … → `restarting`으로 바뀐다. 20초 안에 상태 줄이 `ready 56 tools …`가 되고 업데이트 줄이 `updated <새 7자>`다. 채팅 창이 다시 열리고 업데이트 상자에 옛 커밋, 새 커밋, 커밋 제목이 있다. 앞의 대화는 없다. 채팅 창 위쪽의 커밋이 새 것이다 |
| 18 | 17 뒤에 터미널에서 `git status --short`, `pgrep -f "ableton-cc-mcp --http"` | 추적 파일에 바뀐 것이 없다. 서버 프로세스가 하나다 |
| 19 | 긴 작업을 시키고 도는 중에 `Update`를 누른다 | `stopped: turn running`. 작업이 계속된다 |
| 20 | 터미널에서 `git switch -c tmp-check`를 한 뒤 누른다. `git switch main`과 `git branch -d tmp-check`로 되돌린다 | `stopped: not on main`. 채팅 창에 브랜치 이름과 명령이 보인다. HEAD가 그대로다 |
| 21 | 추적 파일 하나에 빈 줄을 더하고 누른다. 그 뒤 되돌린다 | `stopped: local changes`. 그 파일 이름이 보인다. 파일이 그대로다 |
| 22 | `panel.log`, Max Console을 본다 | 키 문자열과 인증 정보가 없다. `panel.log`에 단계마다 한 줄이 있다. Max Console에 커밋 제목이 없다 |

17에서 업데이트 줄이 `failed: reload device`면 10절 1번이 실패한 것이다. 결과를 `docs/api-findings.md`에 적고 planner에게 돌려보낸다.
패처가 바뀐 업데이트(보고에 "패널 장치가 바뀌었습니다")는 다음에 패처를 고칠 때 확인한다. 이번에는 하지 않았다고 적는다.

## 9. 문서

- `docs/panel-setup.md`: 새 4절 "업데이트". 내용은 버튼이 하는 일(3.2절을 다섯 줄로), 하지 않는 일(4.3절 끝의 목록), 멈추는 경우와 할 일(4.2절), 6절의 "네트워크에서 받은 코드" 문장, 7절의 "처음 한 번", 재시작하면 대화가 지워진다는 것. 1절의 설정 표에 `ABLETON_CC_NODE`, `ABLETON_CC_NPM`(기본값 "자동")을 더한다. 2절에 체크 15~22를 더한다. 3절에 "업데이트 줄이 `restarting`에서 20초 넘게 멈춘다 → 장치를 지우고 다시 올린다"를 더한다.
- README 세 파일의 업데이트 절 A: 코드 블록 뒤 문단 끝에 문장 둘을 더한다. 코드 블록과 제목은 더하지 않는다(`test_readme_translations`가 셋을 같게 묶는다). 한국어: "Claude Panel을 쓰면 장치의 `Update` 버튼이 같은 일을 하고 패널도 다시 빌드해 설치한다. 자세한 것은 `docs/panel-setup.md` 4절에 있다." 영어와 일본어는 같은 뜻으로 쓴다.
- `docs/PLAN.md` Phase 5 요약에 한 줄: "패널 Update 버튼(`docs/design/panel-update.md`): 장치의 버튼이 레포를 `origin/main`까지 fast-forward하고 에이전트를 다시 빌드·설치·재시작한다. 모델의 도구가 아니다." 같은 문단의 "버튼 4개"는 "버튼 5개"로 고친다.
- `docs/design/phase-5.md`는 고치지 않는다. 어긋나는 곳: 결정 5와 3절의 "버튼 4개", 3절의 "node → patch: `url`, `status`, `cost`", 5절의 "Anthropic API 외 외부 연결 없음"(버튼을 누르면 origin과 npm 저장소에 연결한다).
- `docs/progress.md`: "패널 Update 버튼 (날짜)" 절. 바뀐 것, 자동 검증 수, 사용자가 확인하지 않은 체크 번호.

## 10. 미검증 항목

| 번호 | 항목 | 검증 | 실패하면 |
|---|---|---|---|
| 1 | `@watch 0`에서 `script stop` 뒤 `script start`가 디스크의 새 `agent.js`를 읽는지. Node for Max 문서로는 `script start`가 새 프로세스를 띄운다. Live에서 본 적은 없다 | 체크 17. 실패하면 `failed: reload device`가 뜬다(결정 15) | S9와 `restart` 경로를 빼고, 버튼은 설치까지만 한 뒤 "장치를 지우고 다시 올리세요"로 끝낸다 |
| 2 | `script stop`이 프로세스를 끝내는 방식과, 패널이 띄운 MCP 서버가 함께 끝나는지 | 체크 18의 `pgrep` | 5.3절의 3번이 이미 서버를 먼저 끝낸다. 남으면 planner에게 |
| 2a | 옛 프로세스가 끝나기 전에 온 `script start`가 무시되는지. 무시되면 에이전트가 없는 채로 남고 업데이트 줄이 `restarting`에서 멈춘다 | 체크 17. `panel.log`에서 `shutdown`과 다음 `start` 줄의 시각 차이를 본다 | `delay`를 늘린다. 그래도 안 되면 `node.script`의 오른쪽 outlet이 알리는 종료를 기다렸다가 시작하게 바꾼다(planner에게) |
| 3 | `route`가 인자 없는 `restart`에 bang을 내는지 | 체크 17 | `t b b` 앞을 `sel`로 바꾼다 |
| 4 | jweb 창이 열린 채 새 `url`을 받으면 새 페이지를 읽는지 | 체크 17 | 보고를 장치 줄의 `see chat`과 `Open chat`으로 안내한다 |
| 5 | Max 안의 환경에 `HOME`이 있고 `git fetch`가 사용자의 인증 설정으로 되는지. 공개 레포의 https는 인증이 필요 없다 | 체크 17 | `fetch` 문구가 뜬다. 인증이 필요한 origin은 터미널에서 업데이트한다 |
| 6 | `npm ci --ignore-scripts` 뒤에 esbuild 빌드가 되는지 | 구현자가 오프라인으로 확인한다: 그 명령 뒤 `npm --prefix m4l/ClaudePanel/agent run build`, `test` | `--ignore-scripts`를 빼고 6절에 "의존성의 설치 스크립트가 실행된다"를 적는다 |
| 7 | `.amxd`가 레포에 커밋돼 있는지 | `git ls-files m4l` | 커밋돼 있지 않으면 planner에게. `build.py`를 부르는 단계가 필요해진다 |
| 8 | `install.sh`의 `uv sync`와 서버를 띄우는 `uv run`이 `mcp_server/uv.lock`을 고치지 않는지. 고치면 다음 업데이트가 `local changes`로 멈춘다 | 체크 18의 `git status` | `install.sh`의 `uv sync`에 `--frozen`을 더한다(U4와 함께 planner에게) |
| 9 | `process.execPath`(Max에 든 Node)로 `build.mjs`가 도는지. 목록의 마지막 후보일 때만 쓰인다 | `node`가 목록에 없는 컴퓨터에서 체크 17 | `build` 문구가 뜬다. 사용자가 `ABLETON_CC_NODE`를 적는다 |
| 10 | 장치 화면 넷째 줄이 169 px 안에서 잘리지 않는지 | 체크 15 | 비용 줄과 합치거나 y를 줄인다 |

## 11. 구현 순서와 완료 기준

각 단계 뒤에 적힌 것이 통과해야 다음으로 간다.

1. **빌드 표시.** 5.1절, `globals.d.ts`, `state.ts`. → `npm --prefix m4l/ClaudePanel/agent run build`, `test`. `dist/agent.json`이 생긴다. 10절 6번과 7번을 여기서 확인한다.
2. **`update.ts`와 테스트.** 5.2, 5.4절, 8.1절의 T1~T25. → `npm --prefix m4l/ClaudePanel/agent test`.
3. **`main.ts`, 페이지.** 5.3, 5.5절과 8.1절의 고칠 테스트. → 같은 명령. 개발 실행(`node m4l/ClaudePanel/dist/agent.js`)에서 페이지가 뜨는지 본다.
4. **패치.** 2절, 8.2절. → `uv run --python 3.11 m4l/gen/build.py` → `uv run --python 3.11 --with pytest pytest m4l/tests`, `node --test m4l/ClaudePanel/js/`.
5. **문서.** 9절. → `cd mcp_server && uv run pytest tests/test_plugin.py`, `claude plugin validate .`.

완료 기준.

- 8.1, 8.2절의 테스트가 모두 통과한다. 도구는 56개, 허락 목록 세 곳과 `scripts/install.sh`는 그대로다.
- 구현 중에 실제 `install.sh`를 이 기능의 테스트로 돌리지 않았다.
- 체크 15~22를 사용자가 했거나, 하지 않은 번호가 `docs/progress.md`에 있다. 15~18이 끝나기 전에는 "버튼이 동작한다"고 쓰지 않는다.
- 10절의 항목마다 결과가 `docs/api-findings.md`에 있거나 하지 않았다고 적혀 있다.

## 12. 범위 밖

- 대화를 재시작 너머로 옮기기.
- `main`이 아닌 브랜치, 다른 원격, 태그나 버전을 골라 받기.
- 업데이트가 있는지 알아서 확인하기. 버튼을 누를 때만 origin에 연결한다.
- 같은 세트의 다른 Claude Panel 장치를 함께 다시 시작하기.
- 플러그인으로 설치한 경우의 업데이트. 명령을 보여 줄 뿐이다.
- AV 장치와 Claude MIDI에 같은 버튼을 두기.
