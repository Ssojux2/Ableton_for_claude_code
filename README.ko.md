# Ableton for Claude Code

[English](README.md) | **한국어** | [日本語](README.ja.md)

Claude Code가 Ableton Live 12를 제어하게 하는 Claude Code 플러그인(`ableton-cc`)이다. 하고 싶은 일을 문장으로 말하면 Claude가 Live 세트에 클립을 만들고, 장치를 싣고, 레벨을 맞추고, 곡을 배치한다.

공식 Live API만 쓴다. UI 자동화와 `.als` 파일 편집은 하지 않는다.

개인 프로젝트다. Ableton, Anthropic과 관계가 없다.

## 데모

https://github.com/user-attachments/assets/8f1f248d-1953-4478-8940-0c5f51e7a64c

영상에는 소리가 있고 길이는 45초다. 음악은 루프를 재생하는 0:19쯤부터 나온다. 위에 재생기가 보이지 않으면 같은 영상인 [assets/demo.mp4](assets/demo.mp4)를 내려받아 본다.

영상에서 Claude Code는 새 Live 세트에 짧은 하우스 루프를 만든다.

1. 템포를 124 BPM으로 맞춘다.
2. 드럼, 베이스, 코드의 MIDI 클립을 쓴다.
3. Live 라이브러리에서 드럼 킷, 베이스, 오르간을 싣는다.
4. 레벨을 맞추고, 코드에 로우컷을 걸고, 리버브와 딜레이 센드를 준다.
5. 루프를 재생해 미터를 읽고, 코드를 내린 뒤 다시 잰다.

단계 사이의 대기 시간은 잘라 냈다. 소리는 Live의 출력을 화면과 함께 녹음한 것이다. 영상 왼쪽의 패널은 나중에 넣은 것이고 Live의 브라우저를 가린다.

## 플러그인 구성

| 구성 | 하는 일 |
|---|---|
| Remote Script `ClaudeBridge` | Live 안에서 돌면서 요청을 받는다. 접속은 127.0.0.1에서만 받고 토큰을 확인한다. |
| MCP 서버 `ableton` | Claude Code와 `ClaudeBridge`를 잇는다. 도구는 56개다. |
| 스킬 8개 | 작업 절차와 음악 지식이다. 비트 스케치, 믹스 점검, 곡 배치, 작곡, 사운드 디자인, 장치 문서, 믹싱, 설치를 다룬다. |
| 에이전트 1개 | `session-auditor`가 세트를 읽고 상태를 보고한다. 읽기 도구만 쓴다. |
| hook 1개 | 도구가 무언가를 지우거나 Live API를 직접 부르기 전에 확인을 묻는다. |
| Max for Live 장치 | `AV Render`와 `AV Send`(소리에 반응하는 영상), `Claude Panel`(Live 안 채팅 패널, 빌드 필요). 선택 사항이다. |

## 필요한 것

- macOS. Windows는 지원하지 않는다.
- Ableton Live 12 Suite. 12.4.6에서 개발했고 12.4.7에서 확인했다.
- 기본 위치(`~/Music/Ableton/User Library`)에 있는 User Library
- `uv`. MCP 서버를 이것으로 실행한다.
- Claude Code. 2.1.358에서 확인했다. 확인 hook이 실패할 때 도구 호출을 막는 기능은 2.1.295 이상에서 동작한다.
- Anthropic API 키는 필요 없다. 플러그인은 Claude Code 안에서 돌고 Claude Code의 로그인을 그대로 쓴다. 선택 장치인 Claude Panel만 본인의 API 키를 쓴다.
- `git`. 권장 설치 방법에 쓴다.

## 설치

네 단계다. 1, 2, 4단계는 터미널이나 Claude Code에서 한다. 3단계는 Live에서 직접 한다.

### 1단계. Claude Code에 플러그인 추가

두 방법 가운데 하나를 고른다. 한 번에 하나만 쓴다. 두 방법 모두 `ableton-cc`라는 이름으로 마켓플레이스를 등록한다.

**A. 레포를 받아서 설치 (권장)**

```
git clone https://github.com/Ssojux2/Ableton_for_claude_code.git
claude plugin marketplace add ./Ableton_for_claude_code
claude plugin install ableton-cc@ableton-cc
```

세 명령을 같은 폴더에서 실행한다. 이 README에서 `./Ableton_for_claude_code`가 든 명령은 모두 그 폴더를 기준으로 적었다. 다른 폴더에서는 그 자리에 받은 폴더의 경로를 적는다. 경로는 `/`, `./`, `../`, `~/` 가운데 하나로 시작해야 한다. 폴더 이름만 쓰면 경로로 읽히지 않는다.

Claude Code는 받은 폴더에서 플러그인을 읽는다. 설치한 뒤에 폴더를 옮기거나 지우지 않는다.

**B. GitHub에서 바로 설치 (빠른 방법)**

```
claude plugin marketplace add Ssojux2/Ableton_for_claude_code
claude plugin install ableton-cc@ableton-cc
```

Claude Code가 플러그인을 자기 캐시 폴더(`~/.claude/plugins/cache/`)에 복사한다. `CLAUDE_CONFIG_DIR`로 Claude Code 설정 폴더를 다른 곳에 두고 쓴다면 방법 A로 설치한다.

두 방법의 차이는 아래와 같다.

| | A. 레포를 받아서 설치 | B. GitHub에서 바로 설치 |
|---|---|---|
| Claude Code가 플러그인을 읽는 곳 | 받은 폴더 | Claude Code의 캐시 폴더 |
| Live의 Remote Script | 받은 폴더를 가리키는 symlink | 복사본 |
| 새 버전 받기 | `git pull` | 플러그인 업데이트 명령 뒤 setup을 다시 실행 |
| 내 라이브러리로 카탈로그 다시 만들기 | 된다 | 하기 어렵다 |
| Claude Panel 빌드 | 된다 | 안 된다 |

설치하지 않고 한 세션에서만 써 보려면 레포를 받은 뒤 Claude Code를 이렇게 연다.

```
claude --plugin-dir ./Ableton_for_claude_code
```

### 2단계. Live에 Remote Script 설치

아무 폴더에서 Claude Code를 열고 세션에서 이 명령을 실행한다.

```
/ableton-cc:setup
```

Claude가 설치 스크립트를 실행해도 되는지 묻는다. 스크립트가 하는 일은 다음과 같다.

- `ClaudeBridge`를 `~/Music/Ableton/User Library/Remote Scripts/`에 넣는다.
- Max for Live 장치를 `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/`에 복사한다. `Claude Panel`은 에이전트를 빌드한 뒤에만 복사한다.
- 토큰을 `~/.config/ableton-cc/token`에 만든다. Remote Script와 MCP 서버가 함께 읽는다.
- `uv`로 MCP 서버의 Python 환경을 준비한다.

레포를 받았다면 스크립트를 직접 실행해도 된다.

```
bash ./Ableton_for_claude_code/scripts/install.sh
```

### 3단계. Live에서 ClaudeBridge 켜기

직접 한다. Claude가 대신 할 수 없다.

1. Live를 재시작한다. Live는 시작할 때만 Remote Script 목록을 읽는다.
2. Settings > Link, Tempo & MIDI를 연다. Control Surface에서 `ClaudeBridge`를 고른다. Input과 Output은 None으로 둔다.
3. 세트를 연다. 처음에는 빈 세트를 쓴다.

### 4단계. 연결 확인

Claude Code에 "Ableton 연결 상태 알려줘"처럼 요청한다. Claude가 `bridge_status` 도구를 불러 bridge가 응답하는지 알려 준다.

실패하면 [문제 해결](#문제-해결)을 본다.

## 쓰는 법

하고 싶은 일을 문장으로 요청한다.

- "90 BPM 로파이 8마디 비트 스케치해줘"
- "믹스 점검해줘"
- "verse 8마디, chorus 8마디로 Arrangement에 깔아줘"
- "새 트랙에 Rhodes 올리고 C 마이너 ii-V-I 넣어줘"
- "이 세트에 뭐가 있어?"

스킬은 이름으로 직접 부를 수도 있다.

| 스킬 | 하는 일 |
|---|---|
| `/ableton-cc:beat-sketch` | 아이디어 한 줄을 Session 루프로 만든다 |
| `/ableton-cc:mix-check` | 재생 중에 미터를 재고 밸런스를 고친다 |
| `/ableton-cc:arrange-song` | Session 클립을 곡 구조로 Arrangement에 배치한다 |
| `/ableton-cc:ableton-compose` | 코드, 드럼, 베이스, 멜로디를 만드는 절차와 장르 템플릿 |
| `/ableton-cc:ableton-sound-design` | 악기와 이펙트를 싣고 소리를 만지는 절차 |
| `/ableton-cc:ableton-instruments` | 내장 악기·오디오 이펙트·MIDI 이펙트마다 어느 파라미터가 무엇을 하는지 정리한 장치 문서 |
| `/ableton-cc:ableton-mix` | 게인, EQ, 컴프를 다루는 가이드 |
| `/ableton-cc:setup` | Remote Script를 설치하고 토큰을 만든다 |

`setup`은 직접 불러야만 실행된다.

에이전트 `ableton-cc:session-auditor`는 세트의 구조, 레벨, 장치를 정리해 보고한다. 읽기 도구만 쓴다.

스킬은 한국어로 쓰여 있다. Claude는 스킬을 읽고 보통 사용자가 쓴 언어로 답한다.

### Undo

쓰기 요청 하나가 Live의 undo 한 단계다. 여러 변경을 묶은 `batch`도 한 단계다. `load_browser_item`, `duplicate_track`, `duplicate_scene`은 `batch` 안에서도 단계를 따로 만든다. Claude가 작업을 되돌리려면 Cmd+Z를 몇 번 눌러야 하는지 알려 준다.

### 할 수 없는 것

Live API에 방법이 없다. Live에서 직접 한다.

- 세트 저장, 오디오 익스포트, 트랙 freeze, 트랙 그룹
- 드럼 패드에 샘플 넣기
- 자동화 녹음, Arrangement 클립 엔벨로프 편집. 자동화는 Session 클립 엔벨로프에만 쓴다.

## 권한

아래 도구 7개는 hook이 실행 전에 확인을 묻는다.

- 지우는 도구 5개: `delete_track`, `delete_scene`, `delete_clip`, `delete_device`, `remove_notes`
- Live API를 직접 부르는 도구 2개: `lom_set`, `lom_call`

읽기 도구 16개는 묻지 않고 실행하게 할 수 있다. `~/.claude/settings.json`에 아래 내용을 넣는다. 이 파일에 이미 `permissions`가 있으면 `allow` 목록에 이름만 더한다.

```json
{
  "permissions": {
    "allow": [
      "mcp__plugin_ableton-cc_ableton__bridge_status",
      "mcp__plugin_ableton-cc_ableton__get_session_overview",
      "mcp__plugin_ableton-cc_ableton__get_session_state",
      "mcp__plugin_ableton-cc_ableton__get_track",
      "mcp__plugin_ableton-cc_ableton__get_clip",
      "mcp__plugin_ableton-cc_ableton__get_notes",
      "mcp__plugin_ableton-cc_ableton__get_device",
      "mcp__plugin_ableton-cc_ableton__get_mixer_snapshot",
      "mcp__plugin_ableton-cc_ableton__get_meters",
      "mcp__plugin_ableton-cc_ableton__get_track_routing",
      "mcp__plugin_ableton-cc_ableton__get_automation",
      "mcp__plugin_ableton-cc_ableton__device_catalog",
      "mcp__plugin_ableton-cc_ableton__browser_search",
      "mcp__plugin_ableton-cc_ableton__lom_get",
      "mcp__plugin_ableton-cc_ableton__lom_describe",
      "mcp__plugin_ableton-cc_ableton__lom_children"
    ]
  }
}
```

MCP 서버 전체를 허용하지 않는다. 전체를 허용하면 쓰기 도구까지 묻지 않고 실행된다.

## 내 라이브러리로 검색하기

`browser_search`는 Live 브라우저의 인덱스에서 찾는다. 레포에 든 `catalog/browser_index.json`은 Live 12.4.17 Suite에서 만든 것이다(8,547개). User Library와 플러그인은 빼고 만들었다. 그래서 사용자의 것은 들어 있지 않고, 설치하지 않은 기본 콘텐츠가 나올 수 있다.

내 라이브러리의 인덱스를 만들려면 설치 방법 A를 쓴다. ClaudeBridge를 켠 채 Live를 열고 아래를 실행한다.

```
cd ./Ableton_for_claude_code
uv run --python 3.11 scripts/build_browser_index.py
```

스크립트는 Live 브라우저를 읽기만 한다. 결과는 레포 밖의 `~/.config/ableton-cc/browser_index.json`에 쓴다. 이 파일이 있으면 MCP 서버가 먼저 읽는다.

`catalog/devices.json`에는 Live 기본 장치의 파라미터가 들어 있다. Live 버전에 따라 장치가 다르지 않으면 다시 만들 필요가 없다.

## 업데이트

**A. 레포를 받아서 설치한 경우**

```
cd ./Ableton_for_claude_code
git pull
```

다음 Claude Code 세션부터 반영된다. 열려 있는 세션에서는 `/reload-plugins`를 실행한다. Remote Script가 바뀌었으면 Live에서 새 세트를 연다. `remote_script/ClaudeBridge/config.py`가 바뀌었으면 Live를 재시작한다. Claude Panel을 쓰면 장치의 `Update` 버튼이 같은 일을 하고 패널도 다시 빌드해 설치한다. 자세한 것은 `docs/panel-setup.md` 4절에 있다.

2027-01-01에 `main`의 히스토리를 다시 썼다. 그 전에 받은 레포에서는 `git pull`이 "divergent branches"로 멈춘다. 그때는 `git fetch origin`을 실행한 뒤 `git reset --hard origin/main`을 실행한다. 로컬에서 커밋하거나 고친 것은 사라진다.

**B. GitHub에서 바로 설치한 경우**

```
claude plugin marketplace update ableton-cc
claude plugin update ableton-cc@ableton-cc
```

그다음 `/ableton-cc:setup`을 다시 실행한다. 그래야 Live에 있는 Remote Script 복사본이 바뀐다. 이 방법은 플러그인의 버전 번호가 올라갔을 때만 새 버전을 받는다.

## 선택 장치

**AV Render와 AV Send.** setup이 Live 브라우저의 User Library > Presets > Audio Effects > Max Audio Effect에 복사한다. `AV Render`는 Main 트랙에, `AV Send`는 보고 싶은 트랙에 올린다. 확인 순서는 `docs/av-setup.md`에 있다.

**Claude Panel.** Live 안 채팅 패널이다. 선택 사항이다. Live 밖의 Claude Code로 같은 도구를 모두 쓸 수 있다. 패널은 Node.js로 빌드해야 한다. 그래서 설치 방법 A에서만 쓸 수 있다. 패널은 본인의 Anthropic API 키로 동작하고, 요금은 그 키에 청구된다. 키는 패널 채팅 창의 `API 키` 버튼에서 넣는다. 키는 macOS Keychain에 저장된다. 순서는 `docs/panel-setup.md`에 있다.

설치 방법 B로 setup을 실행한 적이 있는데 패널을 쓰려면 아래 순서로 방법 A로 옮긴다.

1. `claude plugin uninstall ableton-cc@ableton-cc`와 `claude plugin marketplace remove ableton-cc`를 실행한 뒤 방법 A의 세 명령을 실행한다.
2. `~/.config/ableton-cc/env`에서 `ABLETON_CC_ROOT=`로 시작하는 줄을 지운다. 다른 줄은 그대로 둔다. 패널은 이 줄로 레포 위치를 찾는다.
3. 복사로 설치된 폴더 `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`를 지운다.
4. 2단계의 설치 스크립트(받은 폴더의 `scripts/install.sh`)를 실행한다.

## 문제 해결

**Claude Code에 `ableton` 도구가 보이지 않는다.** `/mcp`를 실행해 `plugin:ableton-cc:ableton`을 다시 연결한다. 처음에는 `uv`가 의존성을 받느라 서버가 늦게 뜰 수 있다. `uv --version`으로 `uv`가 설치돼 있는지 확인한다.

**`bridge_status`가 연결 오류를 낸다.** 아래를 순서대로 확인한다.

1. Live가 실행 중이고 세트가 열려 있다.
2. Control Surface에서 `ClaudeBridge`를 골랐다(3단계).
3. setup을 실행한 뒤 Live를 재시작했다.
4. Live 로그에 스크립트가 시작된 기록이 있다. 설치 방법 A에서는 이렇게 본다.

```
grep -n ClaudeBridge "$(bash ./Ableton_for_claude_code/scripts/live_log.sh)" | tail -5
```

**Control Surface 목록에 `ClaudeBridge`가 없다.** Live가 Remote Script를 찾지 못한 것이다. `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`가 있는지 확인하고 Live를 재시작한다. User Library가 다른 위치에 있으면 설치 스크립트가 찾지 못한다. `remote_script/ClaudeBridge` 폴더를 User Library의 `Remote Scripts`에 직접 복사하면 될 것으로 보이지만 확인하지 않았다.

**Live를 업데이트한 뒤 동작하지 않는다.** Live는 설정을 버전마다 따로 둔다. Control Surface에서 `ClaudeBridge`를 다시 고른다.

**setup이 `error: ... already exists and is not a symlink`를 낸다.** 예전에 복사로 설치한 `ClaudeBridge`가 남아 있다. 그 폴더를 지우거나 스크립트에 `--copy`를 붙여 실행한다.

**도구와 스킬이 모두 두 번씩 보인다.** 플러그인을 설치한 채 받은 레포 자체를 프로젝트로 열면 생길 수 있다. 프로젝트가 같은 서버와 스킬을 읽기 때문이다. 그 폴더에서 플러그인을 끈다.

```
claude plugin disable ableton-cc@ableton-cc --scope local
```

## 제거

설치 방법 A에서는 Live에 넣은 파일을 먼저 지우고 플러그인을 지운다.

```
bash ./Ableton_for_claude_code/scripts/install.sh --uninstall
claude plugin uninstall ableton-cc@ableton-cc
claude plugin marketplace remove ableton-cc
```

설치 방법 B에서는 뒤의 두 명령을 실행한다. 그다음 `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`와 `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/`의 장치를 직접 지운다.

`~/.config/ableton-cc/`의 토큰은 남는다. 필요 없으면 그 폴더를 지운다.

## 플러그인에 들어 있지 않은 것

- Claude Panel의 에이전트 번들 `m4l/ClaudePanel/dist/agent.js`. 직접 빌드한다.
- 개발용 에이전트 `fable-planner`와 `fable-escalation`
- 프로젝트 설정의 모델과 `permissions`. 플러그인은 모델을 정하지 않는다.
- `CLAUDE.md`의 규칙. 핵심 규칙은 MCP 서버의 안내문으로 Claude에 전달된다.

## 확인한 것

- 두 설치 방법을 이 레포로, 별도의 Claude Code 설정에서 실행했다(2.1.358). 마켓플레이스 추가, 설치, 설치된 사본에서 MCP 서버 시작, 도구 56개 목록, 빈 홈 폴더를 대상으로 한 설치 스크립트 실행을 확인했다.
- 도구는 오프라인 테스트로 확인한다. 만든 사람은 레포를 프로젝트로 열어 Live 12.4.6과 12.4.7에서 쓴다.
- `AV Render`와 `AV Send`의 최근 변경은 아직 Live에서 확인하지 않았다.
- 플러그인으로 설치한 실제 세션에서 아직 확인하지 않은 것: setup 스킬, 확인 hook의 확인 창, 에이전트. 목록은 `docs/design/plugin.md` 11절에 있다.

## 개발

레포 루트에서 실행한다.

```
claude plugin validate .
(cd mcp_server && uv run pytest)
uv run --python 3.11 python -m unittest discover -s remote_script/tests -v
```

`claude plugin validate`에는 `--strict`를 붙이지 않는다. 루트의 `CLAUDE.md`에 대한 경고 때문에 실패한다.

`docs/`의 설계 문서, 설치 안내, API 기록은 한국어다.

## 후원

이 플러그인이 도움이 됐다면 [Buy Me a Coffee](https://www.buymeacoffee.com/ssojux2)에서 개발을 후원할 수 있다. QR 코드를 찍거나 링크를 누른다.

![Buy Me a Coffee QR 코드](assets/donate-qr.png)

## 라이선스

MIT 라이선스다. 전문은 `LICENSE`에 있다.

## 정해지지 않은 것

- 아이콘이 없다.
- 공개 플러그인 디렉터리에 올리지 않았다. 이 레포만 공개돼 있다.
