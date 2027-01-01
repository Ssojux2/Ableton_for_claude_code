# 플러그인 설계 — 이 레포를 Claude Code 플러그인 `ableton-cc`로 쓰기

작성: fable-planner, 2026-12-30. 구현: Opus 5.5(high). 기준: `docs/PLAN.md`, 현재 코드(MCP 도구 56개, bridge 0.3.0), Claude Code 2.1.358, 플러그인 문서(`code.claude.com/docs/en/plugins/*`, `hooks`, `skills`).
갱신: 2026-12-30. 사용자가 정한 것을 반영했다. 레포는 GitHub에 공개돼 있다(`https://github.com/Ssojux2/Ableton_for_claude_code`, 예전 이름 `Ableton_CC`). 라이선스는 MIT다. README는 세 언어다. GitHub에서 바로 설치하는 방법도 제공한다. 플러그인 id와 마켓플레이스 이름은 `ableton-cc` 그대로다. 작업 폴더 이름도 `Ableton_CC` 그대로다.
산출물: (1) 매니페스트와 마켓플레이스 파일, (2) 플러그인용 `session-auditor` 사본, (3) 삭제 확인 hook, (4) 설치 스킬 `setup`, (5) `README.md`·`README.ko.md`·`README.ja.md`, (6) `LICENSE`, (7) 테스트 `test_plugin.py`.

목표는 다른 폴더에서 연 Claude Code 세션에서도 같은 MCP 서버·스킬·에이전트를 쓰게 하는 것이다. 새 기능은 없다.

## 0. 핵심 결정

1. **레포 루트가 플러그인이다.** `.claude/`는 프로젝트 설정으로 그대로 두고, 플러그인은 `.claude/skills/`를 스킬 원본으로 읽는다. `.mcp.json`은 바꾸지 않는다. `plugin/` 하위 폴더를 두지 않는 이유: 플러그인 폴더 밖의 파일은 설치할 때 복사되지 않으므로 `mcp_server/`, `remote_script/`, `scripts/`, `catalog/`를 옮기거나 두 벌로 둬야 한다.
2. **마켓플레이스 파일을 넣는다.** 이름은 `ableton-cc`다(예약된 이름이 아니다). `claude plugin install`은 마켓플레이스가 있어야 동작하기 때문이다. 설치 id는 `ableton-cc@ableton-cc`다.
3. **`session-auditor`는 사본을 둔다.** `agents/session-auditor.md`는 `.claude/agents/session-auditor.md`에서 도구 접두사만 바꾼 파일이다. 테스트가 두 파일이 같은지 지킨다. 한 파일에 두 접두사를 적는 방법은 쓰지 않는다(모르는 도구 이름을 무시하는지 확인되지 않았고, 이미 검증된 프로젝트 에이전트를 건드려야 한다).
4. **삭제 확인은 hook으로 한다.** 플러그인은 `permissions.ask`를 실을 수 없다. `hooks/hooks.json`의 `PreToolUse` hook이 7개 도구에 `"ask"`를 돌려준다. hook이 실패하면 호출을 막는다(`onFailure: "block"`).
5. **설치는 사용자가 실행하는 스킬 `/ableton-cc:setup`이다.** `SessionStart` hook으로 Ableton 폴더에 쓰지 않는다. `scripts/install.sh`는 바꾸지 않는다.
6. **읽기 도구 허용 목록은 README 세 파일에 설정 조각으로만 적는다.** 정확한 이름 16개를 적고 서버 전체 허용은 적지 않는다(전체 허용은 쓰기 도구까지 풀어 준다).
7. **버전은 `0.3.1`이고 `mcp_server/pyproject.toml`과 같게 유지한다.** 테스트가 지킨다.
8. MCP 서버, Remote Script, `scripts/`, `.claude/`, `.mcp.json`은 바꾸지 않는다. LOM 호출과 JSON-RPC 메서드 변경이 없다. 도구는 56개 그대로다.
9. **라이선스는 MIT이고 레포는 공개다.** 루트에 `LICENSE`가 있고 `plugin.json`에 `"license": "MIT"`가 있다. 아이콘과 공개 마켓플레이스 등록은 정하지 않는다. 사용자가 정할 일이다.
10. **설치 경로는 두 가지다.** 권장은 레포를 받아 로컬 경로로 추가하는 것이다(받은 폴더에서 읽히고 Remote Script는 symlink다). 빠른 설치는 GitHub 주소로 추가하는 것이다(플러그인 캐시에 복사되고 Remote Script도 복사다). Live 채팅 패널은 권장 경로에서만 쓴다.

## 1. 파일 배치

```
.claude-plugin/plugin.json          신규 (2절)
.claude-plugin/marketplace.json     신규 (3절)
agents/session-auditor.md           신규, 사본 (4절)
hooks/hooks.json                    신규 (5절)
skills/setup/SKILL.md               신규 (6절)
README.md                           신규, 영어 (7절)
README.ko.md, README.ja.md          신규, 한국어와 일본어 (7절)
LICENSE                             신규, MIT
assets/donate-qr.png                신규, 후원 QR 이미지 (7절 13번)
assets/demo.mp4                     신규, 데모 영상의 레포 안 사본 (7절 2번)
mcp_server/tests/test_plugin.py     신규 (9절)
CLAUDE.md                           두 줄 추가 (8절). 다른 줄은 건드리지 않는다
docs/progress.md                    플러그인 항목 (구현자가 적는다)
docs/design/plugin.md               이 문서 (planner가 이미 씀)
docs/PLAN.md                        플러그인 항목과 "레포 구조" (planner가 이미 씀)
```

바꾸지 않는 파일: `.mcp.json`, `.claude/**`, `scripts/install.sh`, `mcp_server/src/**`, `remote_script/**`, `m4l/**`.

`assets/` 아래 파일은 README가 쓰는 문서용 파일이다. 플러그인은 이 파일을 읽지 않는다. `assets/demo.mp4`에는 비용이 두 가지 있다.

- **캐시 크기:** GitHub 주소로 설치하면 레포 전체가 플러그인 캐시에 복사되므로 이 파일(약 1.6 MB)도 복사된다. 설치한 뒤의 캐시 크기는 다시 재지 않았다.
- **디렉터리 심사:** Anthropic의 플러그인 디렉터리는 공개 문서 기준으로 이미지가 아닌 256 KiB 초과 파일을 심사 보류로 둔다. 이 파일이 여기에 해당한다. `catalog/*.json`과 같은 종류의 문제다. README의 데모 주소(7절)도 심사에서 볼 외부 주소가 하나 더 생긴 것이다. 디렉터리 포털의 검사기로 확인하지는 않았다. 공개 마켓플레이스 등록은 정해지지 않았으므로 지금은 고치지 않는다(11절 "범위 밖이고 정해지지 않은 것").

플러그인이 읽는 것과 프로젝트가 읽는 것:

| 항목 | 프로젝트로 열 때 | 플러그인으로 쓸 때 |
|---|---|---|
| MCP 서버 | `.mcp.json`의 `ableton`(상대 경로) | `plugin.json`의 `ableton`(`${CLAUDE_PLUGIN_ROOT}`). 화면 이름 `plugin:ableton-cc:ableton` |
| 도구 이름 | `mcp__ableton__<tool>` | `mcp__plugin_ableton-cc_ableton__<tool>` |
| 스킬 7개 | `.claude/skills/<name>` → `/<name>` | 같은 파일 → `/ableton-cc:<name>` |
| 설치 스킬 | 없음(`bash scripts/install.sh`) | `skills/setup` → `/ableton-cc:setup` |
| 에이전트 | `.claude/agents/*` 3개 | `agents/session-auditor.md` 1개 → `ableton-cc:session-auditor` |
| 삭제 확인 | `.claude/settings.json`의 `permissions.ask` | `hooks/hooks.json` |
| 조작 규칙 | `CLAUDE.md` | MCP 서버의 `INSTRUCTIONS` 8줄과 스킬. `CLAUDE.md`는 플러그인에서 읽히지 않는다 |
| 모델 설정 | `.claude/settings.json` | 없음. 사용자가 고른다 |

루트의 `skills/`, `agents/`, `hooks/`는 프로젝트로 열 때 읽히지 않는다. 그래서 프로젝트 쪽 동작은 바뀌지 않는다.

## 2. `.claude-plugin/plugin.json`

```json
{
  "name": "ableton-cc",
  "version": "0.3.1",
  "description": "Control Ableton Live 12 from Claude Code through the ClaudeBridge Remote Script.",
  "author": { "name": "ssojux2" },
  "license": "MIT",
  "skills": "./.claude/skills/",
  "agents": ["./agents/session-auditor.md"],
  "mcpServers": {
    "ableton": {
      "command": "uv",
      "args": ["run", "--directory", "${CLAUDE_PLUGIN_ROOT}/mcp_server", "ableton-cc-mcp"]
    }
  }
}
```

- `name`은 바꾸지 않는다. 가장 긴 도구 이름이 `mcp__plugin_ableton-cc_ableton__duplicate_clip_to_arrangement`로 61자다. 한도는 64자다.
- `skills`는 기본 폴더 `skills/`에 더해진다. 그래서 스킬은 8개가 된다.
- `agents`는 기본 폴더 `agents/`를 대신한다. 기본 폴더 안의 파일을 가리키면 경고가 나지 않는다. 목록에 없는 파일은 실리지 않는다.
- `hooks` 키는 두지 않는다. `hooks/hooks.json`은 기본 위치라서 읽힌다.
- 같은 이름의 서버는 `plugin.json` 쪽이 루트 `.mcp.json` 쪽을 대신한다(2.1.358에서 확인).
- `author`에는 `name`만 둔다. `license`는 `"MIT"`이고 루트의 `LICENSE`와 같아야 한다. `email`, `homepage`, `repository`, `icon`은 넣지 않는다.

## 3. `.claude-plugin/marketplace.json`

```json
{
  "name": "ableton-cc",
  "owner": { "name": "ssojux2" },
  "description": "Marketplace for the ableton-cc plugin. This repository is the plugin.",
  "plugins": [
    {
      "name": "ableton-cc",
      "source": "./",
      "description": "Control Ableton Live 12 from Claude Code through the ClaudeBridge Remote Script."
    }
  ]
}
```

- 항목에 `version`을 넣지 않는다(`plugin.json`과 겹치면 검사기가 경고한다).
- 항목에 `skills`, `agents`, `hooks`를 넣지 않는다. 루트를 가리키는 항목에 `skills`를 적으면 기본 `skills/`가 읽히지 않아 `setup`이 빠진다.
- 로컬 경로로 추가한 마켓플레이스의 상대 경로 플러그인은 받은 폴더에서 읽힌다(`readFromFolder`). 설치할 때 캐시에 사본도 한 벌 생기지만 그 사본은 읽히지 않는다(11절 확인 5번). 이때 `${CLAUDE_PLUGIN_ROOT}`는 받은 폴더 경로다. `version`으로 고정되지도 않는다.
- GitHub 주소(`Ssojux2/Ableton_for_claude_code`)로 추가한 마켓플레이스에서 플러그인을 설치하면 레포 전체가 `<설정 폴더>/plugins/cache/ableton-cc/ableton-cc/<버전>/`에 복사된다. 이때 `${CLAUDE_PLUGIN_ROOT}`는 그 캐시 경로이고, 받는 판은 `version`으로 정해진다(12절).
- `source`는 `"./"` 그대로다. 두 경로 모두 이 파일 하나로 동작한다(11절에서 확인).

## 4. `agents/session-auditor.md`

내용은 `.claude/agents/session-auditor.md`에서 문자열 `mcp__ableton__`를 `mcp__plugin_ableton-cc_ableton__`로 모두 바꾼 것이다. 다른 글자는 같다. 만드는 명령:

```
sed 's/mcp__ableton__/mcp__plugin_ableton-cc_ableton__/g' .claude/agents/session-auditor.md > agents/session-auditor.md
```

- 원본은 `.claude/agents/session-auditor.md`다. 사본을 직접 고치지 않는다. 원본을 고치면 위 명령을 다시 실행한다.
- `model: sonnet`, `effort: medium`, `tools:`는 플러그인 에이전트에서도 적용된다고 문서에 나와 있다.
- `fable-planner`, `fable-escalation`은 `.claude/agents/`에만 있으므로 실리지 않는다.

## 5. `hooks/hooks.json`

```json
{
  "description": "Ask before ableton-cc tools that delete from the Live set or call the Live API directly.",
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "mcp__plugin_ableton-cc_ableton__delete_track|mcp__plugin_ableton-cc_ableton__delete_scene|mcp__plugin_ableton-cc_ableton__delete_clip|mcp__plugin_ableton-cc_ableton__remove_notes|mcp__plugin_ableton-cc_ableton__lom_set|mcp__plugin_ableton-cc_ableton__lom_call|mcp__plugin_ableton-cc_ableton__delete_device",
        "hooks": [
          {
            "type": "command",
            "command": "printf '%s\\n' '{\"hookSpecificOutput\":{\"hookEventName\":\"PreToolUse\",\"permissionDecision\":\"ask\",\"permissionDecisionReason\":\"ableton-cc: this tool deletes from the Live set or calls the Live API directly. Confirm before it runs.\"}}'",
            "timeout": 10,
            "onFailure": "block"
          }
        ]
      }
    ]
  }
}
```

- **matcher:** 전체 도구 이름 7개를 `|`로 이었다. 글자가 영문·숫자·`_`·`-`·`|`뿐이면 정규식이 아니라 정확한 이름 목록으로 비교된다. 괄호나 `.*`를 쓰지 않는다. 목록은 `.claude/settings.json`의 `permissions.ask`와 같아야 한다.
- **명령:** `args`가 없으므로 `sh -c`로 실행된다. `printf`만 쓴다. `jq`, 파일, 환경 변수에 기대지 않는다. stdin은 읽지 않는다. 사유 문장에는 `'`, `"`, `\`, `$`를 넣지 않는다.
- **출력:** 종료 코드 0과 함께 아래 JSON 한 줄이다. 문서의 `PreToolUse` 결정 형식과 같다.
  ```json
  {"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"..."}}
  ```
  `"ask"`는 사용자에게 확인을 묻는다. 사유는 확인 창에 보일 수 있다.
- **실패할 때:** 시작 실패, 0·2가 아닌 종료 코드, 시간 초과, 잘못된 출력이 실패다. `onFailure: "block"`이 있으므로 그 도구 호출은 막힌다. 이 필드는 Claude Code 2.1.295 이상에서 동작한다. `claude plugin validate`가 이 필드를 오류로 보고하면 필드를 빼고 `docs/api-findings.md`에 적는다(그러면 실패 때 보통의 권한 흐름으로 넘어간다).
- 프로젝트로 열 때는 이 hook이 읽히지 않고, 읽혀도 접두사가 달라 걸리지 않는다.
- hook이 없어도 기본 권한 모드에서는 허용하지 않은 MCP 도구에 확인 창이 뜬다. hook은 사용자가 도구를 넓게 허용했거나 자동 모드를 쓸 때를 위한 것이다.

## 6. `skills/setup/SKILL.md`

파일 전체:

````markdown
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
````

- `allowed-tools`를 두지 않는다. 그래서 설치 명령은 사용자가 승인해야 실행된다.
- `disable-model-invocation: true`라서 설명이 컨텍스트에 실리지 않고, 모델이 스스로 부르지 못한다.
- `${CLAUDE_PLUGIN_ROOT}`는 플러그인 스킬 본문에서만 바뀐다. 그래서 이 스킬은 `.claude/skills/`가 아니라 루트 `skills/`에 둔다.
- **`install.sh`를 바꾸지 않는 이유:** 로컬 설치에서는 `${CLAUDE_PLUGIN_ROOT}`가 레포 경로라서 symlink와 `ABLETON_CC_ROOT`가 지금과 같다.
- **캐시 경로:** GitHub 주소로 받은 설치는 `<설정 폴더>/plugins/cache/ableton-cc/ableton-cc/<버전>/`에 복사되고, 이 경로는 버전마다 바뀐다. 설정 폴더의 기본값은 `~/.claude`다. 옛 버전 폴더는 약 14일 뒤 지워진다. symlink는 끊어지므로 스킬이 `--copy`를 고른다. 이 설치 방식은 빠른 설치로 제공한다(7절). 캐시 사본에서 `install.sh --copy`가 동작하는 것은 확인했다(11절).
- **이번에 바꾸지 않는 것:** 이 스킬 파일과 `install.sh`는 그대로 둔다. 남은 문제 세 가지(`ABLETON_CC_ROOT`에 캐시 경로가 적히는 것, 복사 설치에서 symlink 설치로 옮길 때의 오류, 설정 폴더가 기본값이 아닐 때의 경로 판별)는 11절에 적었다.

## 7. README 세 파일 (레포 루트)

파일은 `README.md`(영어, 기준), `README.ko.md`(한국어), `README.ja.md`(일본어)다. 세 파일은 절 순서와 내용이 같다. `##`와 `###` 제목의 수도 같다. 각 파일의 셋째 줄은 언어 전환 줄이다. 자기 언어 이름은 굵게 적고(`**English**`, `**한국어**`, `**日本語**`), 다른 두 파일로만 링크를 건다(상대 경로).

절 순서와 꼭 들어갈 내용이다. 문장은 구현자가 쓴다. 과장하지 않는다. 이메일을 넣지 않는다.

- **URL:** 적는 주소는 셋뿐이다. 레포 주소 `https://github.com/Ssojux2/Ableton_for_claude_code`, 후원 주소 `https://www.buymeacoffee.com/ssojux2`, 데모 주소 `https://github.com/user-attachments/assets/8f1f248d-1953-4478-8940-0c5f51e7a64c`다. 다른 `github.com` 주소와 다른 `http` 주소를 넣지 않는다. 데모 주소는 데모 절에만 적는다(2번).
- **코드 블록:** 세 파일의 코드 블록은 개수, 순서, 내용이 같다(9절 13번). 그래서 코드 블록에는 명령과 설정 조각만 넣는다. 번역되는 글(예시 요청, 설명 주석)은 코드 블록 밖에 둔다. 코드 블록 안의 레포 폴더는 `<레포>`가 아니라 `./Ableton_for_claude_code`로 적는다. 코드 블록의 여는 줄과 닫는 줄은 세 파일 모두 줄 맨 앞에서 시작한다(목록 안에서 들여 쓰지 않는다). 아래 4번의 들여 쓴 블록은 이 문서의 표기일 뿐이다.

1. **제목과 한 문단.** Claude Code가 Ableton Live 12를 공식 Live API로 제어한다. 구성은 Remote Script `ClaudeBridge`, MCP 서버(도구 56개), 스킬 8개, 에이전트 1개다. UI 자동화와 `.als` 편집은 하지 않는다.
2. **데모.** 소개 문단 바로 뒤, 플러그인 구성을 적는 절 앞에 둔다. 제목은 `## Demo`, `## 데모`, `## デモ`다. 사용자가 요청한 절이다(2026-12-30).
   - **형식:** 데모 주소만 한 줄에 적는다. 그 줄의 위와 아래는 빈 줄이다. GitHub는 이런 줄을 영상 재생기로 바꾼다. 주소를 문장 안에 넣으면 링크로 남으므로 그렇게 적지 않는다. 세 파일이 같은 주소를 쓴다.
   - **레포 안의 사본:** `assets/demo.mp4`는 같은 영상이다(45초, 1512x950, H.264와 AAC, 약 1.6 MB). 재생기가 보이지 않을 때 내려받아 보는 파일이다.
   - **주소 아래 글:** 순서대로 세 가지를 적는다. 첫째, 한 줄이다. 영상에 소리가 있고 길이가 45초라는 것, 음악은 루프를 재생하는 0:19쯤부터 나온다는 것, 재생기가 보이지 않으면 같은 영상인 `assets/demo.mp4`를 내려받아 본다는 것을 적는다. 앞의 19초는 세트를 만드는 구간이라 소리가 없으므로, 이 말이 없으면 소리가 고장 난 것으로 보일 수 있다. 파일 이름에는 상대 경로 링크를 건다(`](assets/demo.mp4)`). 둘째, 영상에 나오는 다섯 단계다. 템포를 124 BPM으로 맞춘다. 드럼, 베이스, 코드의 MIDI 클립을 쓴다. 드럼 킷, 베이스, 오르간을 싣는다. 레벨을 맞추고 코드에 로우컷을 걸고 리버브와 딜레이 센드를 준다. 재생해서 미터를 읽고 코드를 내린 뒤 다시 잰다. 셋째, 영상이 어떻게 만들어졌는지다. 단계 사이의 대기 시간은 잘라 냈다. 소리는 Live의 출력을 화면과 함께 녹음한 것이다. 왼쪽 패널은 나중에 넣은 것이고 Live의 브라우저를 가린다.
   - **GitHub 첨부 주소를 쓰는 이유:** GitHub는 README의 `<video>` 태그를 지운다(`gh api markdown`으로 확인했다). 레포에 든 mp4도 재생하지 않는다. 파일 화면에는 "View raw"만 나오고, raw 주소는 `application/octet-stream`으로 응답해서 브라우저가 내려받는다. 처음에는 GIF 미리보기에 mp4 링크를 거는 형태를 썼다. 재생되는 영상이 없어서 그 형태를 버렸고 GIF 파일도 지웠다.
   - **확인한 것:** 커밋 `c5f7297`을 푸시한 뒤, 로그인하지 않은 브라우저에서 README를 열었다. 재생기가 보이고 재생된다. 길이는 44.6초, 크기는 1512x950이고 오디오 트랙이 있다.
   - **영상을 바꿀 때:** 첨부는 레포 소유자의 GitHub 계정으로 이 레포의 새 이슈 입력란에 올린 것이다. 이슈는 만들지 않았다. 첨부는 GitHub 화면에서 지울 수 없다. 영상을 바꾸려면 새로 올려서 새 주소를 받는다. 그다음 `test_plugin.py`의 `DEMO_URL`, README 세 파일, 이 절의 주소, `assets/demo.mp4`를 함께 고친다. 올리는 일은 레포 소유자가 브라우저에서 직접 한다.
   - 코드 블록과 `###` 제목을 넣지 않는다. 다섯 단계는 번호 목록으로 적는다.
3. **필요한 것.** macOS. Ableton Live 12 Suite(12.4.6, 12.4.7에서 확인). `uv`. Claude Code(2.1.358에서 확인, 삭제 확인 hook의 실패 처리는 2.1.295 이상).
   - **API 키(2026-12-31):** 목록의 Claude Code 항목 바로 아래에 항목 하나를 더한다. 뜻은 셋이다. Anthropic API 키는 필요 없다. 플러그인은 Claude Code 안에서 돌고 Claude Code의 로그인을 그대로 쓴다. 선택 장치인 Claude Panel만 사용자 자신의 API 키를 쓴다. 목록 항목이므로 코드 블록과 제목 수는 바뀌지 않는다.
4. **설치.** 두 경로를 적는다. 한 번에 하나만 쓴다(마켓플레이스 이름이 둘 다 `ableton-cc`다).
   - **권장(레포를 받아서 설치):**
     ```
     git clone https://github.com/Ssojux2/Ableton_for_claude_code.git
     claude plugin marketplace add ./Ableton_for_claude_code
     claude plugin install ableton-cc@ableton-cc
     ```
     플러그인은 받은 폴더에서 읽힌다고 적는다. "복사되지 않는다"고는 적지 않는다(캐시에 사본이 생기지만 쓰이지 않는다). Remote Script는 symlink로 설치된다. 받은 폴더를 옮기거나 지우면 플러그인이 동작하지 않는다는 점을 적는다. 경로는 `/`, `./`, `../`, `~/` 가운데 하나로 시작하게 적어야 한다는 점도 적는다(폴더 이름만 쓰면 경로로 읽히지 않는다). 한 세션만 쓸 때는 `claude --plugin-dir ./Ableton_for_claude_code`다.
   - **빠른 설치(GitHub에서 바로):**
     ```
     claude plugin marketplace add Ssojux2/Ableton_for_claude_code
     claude plugin install ableton-cc@ableton-cc
     ```
     레포 전체가 플러그인 캐시에 복사된다. Remote Script와 AV 장치는 복사로 설치된다(설정 스킬이 `--copy`를 쓴다). 이 경로의 한계를 적는다. 플러그인을 업데이트할 때마다 `/ableton-cc:setup`을 다시 실행해야 한다. 버전이 오른 판만 받는다. Live 채팅 패널은 쓸 수 없다(번들이 git에 없다). `CLAUDE_CONFIG_DIR`로 설정 폴더를 바꿔 쓰는 사람은 권장 경로로 설치하라고 한 줄 적는다(11절).
5. **설정.** 세션에서 `/ableton-cc:setup`을 실행한다. 그다음 Live에서 직접 할 세 단계(재시작, Control Surface에서 ClaudeBridge 선택, 빈 세트)를 적는다. 확인은 "Ableton 연결 상태 알려줘"(`bridge_status`)다. 스킬이 경로를 바꿔 주지 않을 때를 위해 권장 경로의 직접 명령 `bash ./Ableton_for_claude_code/scripts/install.sh`도 적는다.
6. **쓰는 법.** 예시 요청 3개("90 BPM 로파이 8마디 비트 스케치해줘", "믹스 점검해줘", "verse 8마디, chorus 8마디로 Arrangement에 깔아줘"). 스킬 표(`/ableton-cc:beat-sketch`, `mix-check`, `arrange-song`, `ableton-compose`, `ableton-sound-design`, `ableton-instruments`, `ableton-mix`, `setup`). 에이전트 `ableton-cc:session-auditor`(읽기 전용). 쓰기 요청 하나가 undo 한 단계라는 점.
7. **권한.** 삭제 도구 5개와 `lom_set`, `lom_call`은 hook이 실행 전에 확인을 묻는다. 읽기 도구 16개를 묻지 않게 하려면 `~/.claude/settings.json`에 아래를 넣는다. 서버 전체를 허용하지 말라고 적는다.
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
8. **업데이트.** 경로마다 다르다.
   - 권장 경로: 받은 폴더에서 `git pull`을 한다. 다음 세션이나 `/reload-plugins`에서 반영된다. Remote Script는 symlink라서 Live에서 새 세트를 열면 다시 읽힌다(`config.py`는 Live 재시작).
   - 빠른 설치: `claude plugin marketplace update ableton-cc`, `claude plugin update ableton-cc@ableton-cc`를 실행하고 `/ableton-cc:setup`을 다시 실행한다. 버전이 오르지 않았으면 새 커밋을 받지 않는다(12절).
9. **플러그인에 들어 있지 않은 것.** Live 채팅 패널의 에이전트 번들(`m4l/ClaudePanel/dist/agent.js`, 빌드가 필요하다. `docs/panel-setup.md`). 개발용 에이전트 `fable-planner`, `fable-escalation`. 프로젝트 설정(모델, `permissions`). `CLAUDE.md`의 규칙(핵심은 MCP 서버 안내문으로 전달된다). 저장·익스포트·freeze·그룹은 API로 되지 않는다.
   - **패널을 쓰려면 권장 경로로 설치한다.** 빠른 설치에서 설정을 실행한 적이 있으면 옮기는 순서를 적는다(11절 "패널과 `ABLETON_CC_ROOT`"의 네 단계).
   - **선택 장치 절의 Claude Panel 문단(2026-12-31):** 문단 하나를 문장만 고친다. 코드 블록, 제목, 주소를 더하지 않는다. 아래 내용을 이 순서로 적는다.
     1. Live 안 채팅 패널이다. 선택 사항이다. Live 밖의 Claude Code로 같은 도구를 모두 쓸 수 있다.
     2. 패널은 Node.js로 빌드해야 한다. 그래서 설치 방법 A에서만 쓸 수 있다. 지금 문장은 API 키도 A에서만 쓰는 이유처럼 읽히므로 이유를 빌드 하나로 고친다.
     3. 패널은 사용자 자신의 Anthropic API 키로 동작한다. 요금은 그 키에 청구된다.
     4. 키는 패널 채팅 창의 `API 키` 버튼에서 넣는다. 키는 macOS Keychain에 저장된다.
     5. 순서는 `docs/panel-setup.md`에 있다.
10. **이 레포 안에서 작업할 때.** 프로젝트 설정이 같은 서버와 스킬을 이미 읽는다. 플러그인을 사용자 범위로 설치했다면 레포에서 한 번 `claude plugin disable ableton-cc@ableton-cc --scope local`을 실행해 겹치지 않게 한다.
11. **제거.** `claude plugin uninstall ableton-cc@ableton-cc`, `claude plugin marketplace remove ableton-cc`. Live 쪽 파일은 권장 경로에서 `bash ./Ableton_for_claude_code/scripts/install.sh --uninstall`로 지운다. 빠른 설치에서는 복사된 `ClaudeBridge` 폴더와 `.amxd` 파일을 사용자가 직접 지운다. 위치(`~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge`, `~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/`)를 적는다. 토큰(`~/.config/ableton-cc/`)은 남는다는 점도 적는다.
12. **검증 명령.** `claude plugin validate .`(`--strict` 없이), `cd mcp_server && uv run pytest`, `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v`.
13. **후원.** 라이선스 절 바로 앞에 둔다. 후원 주소로 가는 링크와 이미지 `assets/donate-qr.png`(350 px PNG, Markdown 이미지 문법)를 넣는다. 사용자가 요청한 절이다(2026-12-30).
14. **라이선스와 정해지지 않은 것.** 라이선스는 MIT다(`LICENSE`). 아이콘이 없다. 공개 마켓플레이스 목록에 올리지 않았다.

## 8. `CLAUDE.md`에 넣을 두 줄

"구성" 목록 끝에 한 줄:

```
- `.claude-plugin/`, `agents/`, `hooks/`, `skills/setup/`, `README.md`(영어), `README.ko.md`, `README.ja.md`: 이 레포를 Claude Code 플러그인 `ableton-cc`로 쓰기 위한 파일(`docs/design/plugin.md`). `agents/session-auditor.md`는 `.claude/agents/session-auditor.md`의 사본이므로 직접 고치지 않는다.
```

"검증 명령" 목록 끝에 한 줄:

```
- 플러그인: `claude plugin validate .`(`--strict`는 쓰지 않는다. 루트 `CLAUDE.md` 경고 때문에 실패한다), `cd mcp_server && uv run pytest tests/test_plugin.py`
```

## 9. 테스트 `mcp_server/tests/test_plugin.py`

파일 내용만 보는 테스트다. Claude Code CLI와 Live가 필요 없다. 비동기 표시를 쓰지 않는다.

공통 값(하드코딩하지 않고 파일에서 얻는다):

```
REPO = Path(__file__).resolve().parents[2]
MANIFEST = json(REPO/".claude-plugin/plugin.json")
SERVER = MANIFEST["mcpServers"]의 유일한 키
PLUGIN_PREFIX = f"mcp__plugin_{MANIFEST['name']}_{SERVER}__"
PROJECT_PREFIX = "mcp__ableton__"
SETTINGS = json(REPO/".claude/settings.json")
TOOLS = ableton_cc.tools.TOOLS
PROJECT_SKILLS = {"ableton-compose", "ableton-mix", "ableton-sound-design", "arrange-song", "beat-sketch", "mix-check"}
```

테스트 13개와 통과 기준:

1. `test_manifest_shape`
   - JSON으로 읽힌다. `name == "ableton-cc"`.
   - 키 집합이 `{name, version, description, author, license, skills, agents, mcpServers}`와 같다. `author`의 키는 `{"name"}`뿐이다.
   - `license == "MIT"`이고 루트 `LICENSE`가 `MIT License`로 시작한다.
   - `SERVER == "ableton"`이고 `mcpServers["ableton"] == {"command": "uv", "args": ["run", "--directory", "${CLAUDE_PLUGIN_ROOT}/mcp_server", "ableton-cc-mcp"]}`이다.
   - `mcp_server/pyproject.toml`의 `[project.scripts]`에 `ableton-cc-mcp`가 있다.
2. `test_manifest_paths_exist`
   - `skills`와 `agents`의 모든 경로가 `./`로 시작하고, `..`이 없고, 레포 안에 있다.
   - `skills`는 폴더이고 `agents`의 각 항목은 `.md` 파일이다.
3. `test_version_matches_server`
   - `MANIFEST["version"]`이 `tomllib`로 읽은 `mcp_server/pyproject.toml`의 `project.version`과 같다.
4. `test_skills`
   - `.claude/skills/` 아래에서 `SKILL.md`가 있는 폴더 이름 집합이 `PROJECT_SKILLS`와 같다.
   - 루트 `skills/` 아래의 같은 집합은 `{"setup"}`이다. 두 집합이 겹치지 않는다.
   - `MANIFEST["skills"] == "./.claude/skills/"`.
5. `test_setup_skill`
   - frontmatter에 `name: setup`과 `disable-model-invocation: true`가 있고 `allowed-tools`가 없다.
   - 본문에 `bash "${CLAUDE_PLUGIN_ROOT}/scripts/install.sh"`, `--copy`, `bridge_status`가 있다.
   - `scripts/install.sh`와 `scripts/live_log.sh`가 있다.
6. `test_only_auditor_ships`
   - `MANIFEST["agents"] == ["./agents/session-auditor.md"]`.
   - 루트 `agents/` 아래의 `.md` 파일은 `session-auditor.md` 하나다.
7. `test_auditor_is_a_copy`
   - `agents/session-auditor.md`의 글이 `.claude/agents/session-auditor.md`의 글에서 `PROJECT_PREFIX`를 `PLUGIN_PREFIX`로 바꾼 것과 같다. 사본에 `PROJECT_PREFIX`가 없다.
   - `tools:` 줄을 쉼표로 나눈 집합이 `{PLUGIN_PREFIX + n for n, spec in TOOLS.items() if spec.read_only}`와 같다(16개).
   - 실패 메시지에 4절의 `sed` 명령을 넣는다.
8. `test_hook_tools_match_settings_ask`
   - `hooks/hooks.json`의 최상위 키가 `description`과 `hooks`뿐이다. 이벤트는 `PreToolUse` 하나이고 matcher 묶음도 하나다.
   - matcher의 글자가 영문, 숫자, `_`, `-`, 세로줄뿐이다(정규식으로 풀리지 않게).
   - matcher를 세로줄로 나눈 목록에 중복이 없고, 그 집합이 `{s.replace(PROJECT_PREFIX, PLUGIN_PREFIX) for s in SETTINGS["permissions"]["ask"]}`와 같다.
9. `test_hook_command_prints_ask`
   - 핸들러가 하나이고 `type == "command"`, `args` 없음, `onFailure == "block"`, `timeout <= 10`이다.
   - `subprocess.run(["sh", "-c", command], input="", capture_output=True, text=True, timeout=5)`의 종료 코드가 0이고 stderr가 비어 있다.
   - `json.loads(stdout)`의 최상위 키는 `hookSpecificOutput` 하나다. 그 안의 키는 `hookEventName`, `permissionDecision`, `permissionDecisionReason` 셋뿐이고 값은 `"PreToolUse"`, `"ask"`, 비어 있지 않은 문자열이다.
   - 명령 문자열에 `${`, `jq`, `python`이 없다.
10. `test_tool_names_fit`
    - `max(len(PLUGIN_PREFIX + n) for n in TOOLS) <= 64`.
11. `test_marketplace`
    - JSON으로 읽힌다. `name == "ableton-cc"`이다.
    - `name`이 예약 이름(`claude-plugins-official`, `claude-code-plugins`, `claude-code-marketplace`, `anthropic-plugins`, `anthropic-marketplace`, `agent-skills`, `inline`, `builtin`, `skills-dir`, `synced`)이 아니고 `claude`나 `anthropic`으로 시작하지 않는다.
    - `owner`의 키는 `{"name"}`뿐이다. 최상위 `description`이 있다.
    - `plugins`는 하나다. 그 항목의 키는 `{name, source, description}`뿐이고 `name == MANIFEST["name"]`, `source == "./"`, `description == MANIFEST["description"]`이다.
12. `test_readme`
    - 값: `REPO_SLUG = "Ssojux2/Ableton_for_claude_code"`, `REPO_URL = f"https://github.com/{REPO_SLUG}"`, `READMES = {"README.md": "**English**", "README.ko.md": "**한국어**", "README.ja.md": "**日本語**"}`(파일 → 굵게 적은 자기 언어 이름), `DONATE_URL = "https://www.buymeacoffee.com/ssojux2"`, `DEMO_URL = "https://github.com/user-attachments/assets/8f1f248d-1953-4478-8940-0c5f51e7a64c"`.
    - 코드 블록은 `fenced(text)`로 얻는다. 줄 맨 앞에서 시작하는 블록의 `(언어 표시, 내용)` 목록이다.
    - `README.md`의 `json` 코드 블록 가운데 `"permissions"`가 든 첫 블록을 `json.loads`한다. 그 `permissions.allow`의 집합이 `{PLUGIN_PREFIX + n for n, spec in TOOLS.items() if spec.read_only}`와 같다.
    - 아래 문자열이 각각 `README.md`의 코드 블록 안에 있다: `git clone {REPO_URL}.git`, `claude plugin marketplace add ./Ableton_for_claude_code`, `claude plugin marketplace add {REPO_SLUG}`, `claude plugin install ableton-cc@ableton-cc`, `/ableton-cc:setup`, `bash ./Ableton_for_claude_code/scripts/install.sh --uninstall`, `claude plugin validate .`.
    - README 세 파일, `plugin.json`, `marketplace.json`에서 문자열 `ableton-cc@ableton-cc`, `REPO_URL`, `DONATE_URL`, `DEMO_URL`을 지운 글에 이메일 꼴(`[A-Za-z0-9.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.]+`), `github.com`, `http`가 없다.
13. `test_readme_translations`
    - 세 파일 각각의 `fenced(text)`가 `README.md`의 것과 같다(개수, 순서, 언어 표시, 내용).
    - `##`와 `###` 제목의 수가 `README.md`와 같다.
    - 셋째 줄에 `READMES`의 자기 값이 있다. 그 줄에 다른 두 파일로 가는 링크(`](파일 이름)`)가 있고 자기 파일로 가는 링크는 없다.
    - `assets/donate-qr.png`가 있다. 세 파일 각각에 `DONATE_URL`로 가는 링크와 `assets/donate-qr.png` 이미지 참조가 있다.
    - `assets/demo.mp4`의 다섯째부터 여덟째 바이트(`[4:8]`)가 `ftyp`다.
    - 세 파일 각각에 `f"\n\n{DEMO_URL}\n\n"`이 있다. 데모 주소가 빈 줄 사이에 혼자 있다는 뜻이다. 세 파일 각각에 `](assets/demo.mp4)`도 있다.

실행: `cd mcp_server && uv run pytest`(전체), `uv run pytest tests/test_plugin.py`(이 파일만). 기존 테스트 수는 줄지 않는다.

## 10. 수동 확인

구현자가 실행한다(사용자 설정을 바꾸지 않는 명령만).

| # | 명령 | 통과 기준 |
|---|---|---|
| 1 | 레포 루트에서 `claude plugin validate .` | 종료 코드 0. 마켓플레이스와 플러그인이 모두 검사된다. 스킬 8개(`ableton-cc:setup` 포함), 에이전트 `ableton-cc:session-auditor` 하나. 경고는 "CLAUDE.md at the plugin root is not loaded as project context"뿐이다. `agents/` 폴더 무시 경고가 없다. 아이콘에 대한 디렉터리 점검 항목은 종료 코드를 바꾸지 않는다 |
| 2 | 다른 폴더에서 `claude --plugin-dir <레포> mcp list` | 서버가 `plugin:ableton-cc:ableton` 하나이고 경로가 `<레포>/mcp_server`다 |
| 3 | `cd mcp_server && uv run pytest` | 전부 통과 |
| 4 | `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v`, `npm --prefix m4l/ClaudePanel/agent test` | 전부 통과(이 설계로 바뀌는 것이 없음을 확인) |

2.1.358에서 미리 확인된 것은 2절의 매니페스트에서 `agents`만 `./.claude/agents/session-auditor.md`였던 형태다. 이 설계는 `agents` 경로가 다르고 `marketplace.json`, `hooks/hooks.json`, `skills/setup`이 더해졌다. 그래서 1번과 2번의 통과 기준은 예상이고, 다시 실행해서 확인한다. 1번에서 다른 경고나 오류가 나오면 `docs/api-findings.md`에 적고, 매니페스트 구조를 바꿔야 하면 planner에게 돌려보낸다.

`claude plugin marketplace add`와 `claude plugin install`은 설정 폴더에 쓴다. 구현자는 사용자의 `~/.claude`에 대고 실행하지 않는다. 확인이 필요하면 `CLAUDE_CONFIG_DIR`을 임시 폴더로 두고 실행한다. `install.sh`를 시험할 때는 `HOME`도 임시 폴더로 둔다. 이렇게 확인한 결과는 11절에 있다.

## 11. 확인된 것, 미검증 항목, 범위 밖

### 확인된 것 (2026-12-30, Claude Code 2.1.358)

방법: `CLAUDE_CONFIG_DIR`을 임시 폴더로 두고 CLI로 실행했다. 사용자의 `~/.claude`는 건드리지 않았다(`known_marketplaces.json`과 `installed_plugins.json`의 체크섬이 그대로다). 실제 대화 세션과 Live는 쓰지 않았다.

1. **GitHub 주소로 설치.** `claude plugin marketplace add Ssojux2/Ableton_for_claude_code`가 레포를 받아 검사를 통과한다. `claude plugin install ableton-cc@ableton-cc`가 성공한다. `claude plugin list --json`의 `installPath`는 `<설정 폴더>/plugins/cache/ableton-cc/ableton-cc/0.1.0`이다. 캐시 사본에는 레포 전체가 있다(5.7 MB, `catalog/`, `m4l/`, `scripts/`, `remote_script/` 포함).
2. **캐시 사본에서 MCP 서버.** `uv run --directory <캐시>/mcp_server ableton-cc-mcp`가 뜬다. `ableton_cc.__file__`은 `<캐시>/mcp_server/src` 아래다. stdio로 `initialize`와 `tools/list`를 보내면 서버 이름 `ableton`과 도구 56개가 온다. `catalog.catalog_dir()`은 `<캐시>/catalog`다(브라우저 인덱스 8611개).
3. **캐시 사본에서 설치 스크립트.** `HOME`을 임시 폴더로 두고 `bash <캐시>/scripts/install.sh --copy`를 실행했다. `ClaudeBridge`와 `.amxd` 세 개를 복사한다. `m4l/ClaudePanel/dist/agent.js`는 건너뛴다(빌드되지 않았다). 토큰을 만든다. `ABLETON_CC_ROOT=<캐시 경로>`와 `ABLETON_CC_UV`를 적는다. `uv sync`를 실행한다. 스킬이 세션 안에서 `--copy`를 고르는지는 확인하지 않았다.
4. **서버 등록.** 다른 폴더에서 `claude mcp list`가 서버 하나(`plugin:ableton-cc:ableton`)를 보여준다. 경로는 GitHub 설치에서 캐시 경로, 로컬 설치에서 받은 폴더 경로다.
5. **로컬 경로로 설치.** 새로 받은 폴더에서 `claude plugin marketplace add ./Ableton_for_claude_code`와 `claude plugin install`이 성공한다. `claude plugin list --json`의 `readFromFolder`가 받은 폴더 경로다. `claude mcp list`의 서버 경로도 받은 폴더다. 복사가 없는 것은 아니다. `installed_plugins.json`의 `installPath`는 `<설정 폴더>/plugins/cache/ableton-cc/ableton-cc/0.1.0`이고 거기에 사본 한 벌(5.7 MB)이 생긴다. 받은 폴더에서 `git pull`을 해도 그 사본은 옛 내용 그대로이고 `readFromFolder`는 계속 받은 폴더다.
6. **버전 고정.** 버전을 `0.1.0`에 둔 채 커밋 두 개를 올린 뒤(HEAD `13bc536`), GitHub 설치에서 `claude plugin marketplace update ableton-cc`와 `claude plugin update ableton-cc@ableton-cc`를 실행했다. "already at the latest version (0.1.0)"이 나온다. 마켓플레이스 사본에는 README 세 파일이 있지만 캐시 사본은 커밋 `189ee77`에 머문다(`README.ko.md`가 없다). 버전을 올리지 않은 커밋은 캐시 설치에 전달되지 않는다(12절).
7. **빠른 설치에서 권장 경로로 옮기기.** 아래 "패널과 `ABLETON_CC_ROOT`"의 네 단계를 실행했다. 1단계 뒤에 서버 경로가 받은 폴더로 바뀐다. 복사된 `ClaudeBridge`가 있는 채로 `install.sh`를 실행하면 "not a symlink" 오류로 끝난다. `ABLETON_CC_ROOT` 줄과 복사된 폴더를 지운 뒤에는 `install.sh`가 `ClaudeBridge`를 symlink로 걸고 `ABLETON_CC_ROOT=<받은 폴더>`를 적는다.

### 미검증 (사용자, 실제 세션)

`<레포>`는 받은 폴더다. 빠른 설치에서는 `--plugin-dir` 없이 다른 폴더에서 세션을 연다.

| 항목 | 검증 방법 | 실패할 때 |
|---|---|---|
| 플러그인으로 연 세션의 `/mcp`에 서버가 뜨고 도구 56개가 보이는지 | 다른 폴더에서 `claude --plugin-dir <레포>` → `/mcp` | `uv` 경로와 첫 실행 시간을 확인한다. `api-findings.md`에 적는다 |
| `/ableton-cc:setup`에서 `${CLAUDE_PLUGIN_ROOT}`가 경로로 바뀌는지, 캐시 설치에서 `--copy`를 고르는지 | 스킬을 실행해 명령에 절대 경로가 보이는지 본다. 권장 경로에서는 그 경로가 캐시 사본이 아니라 받은 폴더여야 한다 | 권장 경로는 README의 직접 명령을 쓴다(7절 5번). 빠른 설치에는 받은 폴더가 없으므로 README에서 권장 경로로 안내한다 |
| hook이 실제로 확인 창을 띄우는지 | "Drums 트랙 지워줘" → 확인 창과 사유 문장이 보인다 | matcher와 출력 형식을 다시 본다. 3번 고쳐도 안 되면 에스컬레이션 |
| 사용자가 그 도구를 `allow`에 넣었거나 권한 건너뛰기 모드일 때도 hook의 `"ask"`가 묻는지 | 삭제 도구를 `allow`에 넣고 위를 반복한다 | README 세 파일의 권한 절에 한계를 적는다 |
| `onFailure: "block"`을 검사기와 실행기가 받아들이는지 | 10절 1번, 그리고 위 확인 | 필드를 뺀다(5절) |
| 플러그인 에이전트의 `tools:`가 플러그인 접두사 이름을 받아들이는지 | "ableton-cc:session-auditor로 세트 점검해줘" → `get_session_overview`가 불리고 쓰기 도구는 불리지 않는다 | 도구가 하나도 없으면 planner에게 돌려보낸다. `tools:`를 빼는 방법은 읽기 전용 보장이 깨지므로 쓰지 않는다 |
| 프로젝트와 플러그인이 함께 읽힐 때 서버와 스킬이 두 벌이 되는지, `--scope local`로 꺼지는지 | 레포에서 세션을 열어 `/mcp`를 본다 | README 세 파일의 "이 레포 안에서 작업할 때" 절(7절 10번) 문구를 고친다 |
| Live 쪽 동작(Control Surface, 소리). 복사로 설치한 Remote Script도 포함한다 | 기존 `docs/` 절차 | 이 설계의 범위가 아니다 |

### 패널과 `ABLETON_CC_ROOT` (지금의 입장)

- **문제:** 빠른 설치에서 `install.sh`는 `~/.config/ableton-cc/env`에 `ABLETON_CC_ROOT=<버전이 든 캐시 경로>`를 적는다. 이미 있는 줄은 다시 쓰지 않는다. 그래서 플러그인을 업데이트하거나 권장 경로로 옮겨도 옛 경로가 남는다.
- **영향:** 이 값은 Claude Panel만 읽는다. 패널 번들은 git에 없으므로 빠른 설치에서는 패널이 원래 동작하지 않는다. MCP 서버와 Remote Script에는 영향이 없다.
- **이번 결정:** `install.sh`와 `skills/setup/SKILL.md`를 바꾸지 않는다. README로 안내한다. 패널을 쓰는 사람은 권장 경로로 설치한다.
- **0.3.1(2027-01-02):** `install.sh`는 에이전트 번들이 없으면 패널의 `.amxd`도 복사하지 않는다. 장치만 있으면 채팅 창이 비어 있기 때문이다. 빠른 설치에서 패널을 지원하지 않는다는 결정과 `ABLETON_CC_ROOT`를 적는 방식은 그대로다. 위 확인 3번의 `.amxd` 세 개는 0.1.0에서 본 결과다.
- **빠른 설치에서 설정을 실행한 뒤 권장 경로로 옮기는 순서:** README에 네 단계를 모두 적는다.
  1. 플러그인을 바꾼다. `claude plugin uninstall ableton-cc@ableton-cc`, `claude plugin marketplace remove ableton-cc`를 실행하고 권장 경로의 세 명령을 실행한다. 이 단계를 빼면 MCP 서버가 계속 캐시 사본에서 뜬다. GitHub 마켓플레이스를 지우지 않고 로컬 마켓플레이스를 추가하면 어떻게 되는지는 확인하지 않았다.
  2. `~/.config/ableton-cc/env`에서 `ABLETON_CC_ROOT=`로 시작하는 줄을 지운다. 다른 줄은 그대로 둔다.
  3. 복사로 설치된 `~/Music/Ableton/User Library/Remote Scripts/ClaudeBridge` 폴더를 지운다.
  4. `bash ./Ableton_for_claude_code/scripts/install.sh`를 실행한다.
- **3단계가 필요한 이유:** `ClaudeBridge`가 symlink가 아닌 폴더이면 `install.sh`는 `error: ... is not a symlink`로 끝난다(47~53행). env 줄을 적는 곳(105행)까지 가지 못한다. 3단계 없이 2단계와 4단계만 하면 `ABLETON_CC_ROOT`가 없는 상태로 남는다. 네 단계는 실행해서 확인했다(확인 7번). 폴더를 지우기 싫으면 4단계를 `--copy`로 실행해도 된다. 이때 Remote Script는 복사로 남는다. `--copy`로 옮기는 쪽은 코드를 읽어서 적은 것이고 실행하지 않았다.
- **설정 폴더가 기본값이 아닐 때:** 스킬은 경로에 `/.claude/plugins/cache/`가 있는지로 캐시 설치를 판별한다. `CLAUDE_CONFIG_DIR`을 다른 곳으로 둔 사용자는 캐시 경로에 `/.claude/`가 없다. 스킬 글대로라면 symlink 설치가 되고, 이 symlink는 캐시 폴더가 지워지면 끊어진다. 실행해서 확인하지는 않았다. README의 빠른 설치 항목에 "설정 폴더를 바꿔 쓰면 권장 경로로 설치한다"를 한 줄 적는다.
- **따로 설계할 것:** `install.sh`가 `ABLETON_CC_ROOT` 줄을 갱신하는 것, 복사 설치에서 symlink 설치로 옮기는 것, 스킬의 판별 조건을 `/plugins/cache/`로 넓히는 것. 이 셋은 한 번에 설계한다. 이 문서의 범위가 아니다.

### 범위 밖이고 정해지지 않은 것

- 아이콘, 공개 마켓플레이스 목록 등록. `claude plugin validate --profile directory`는 통과 기준이 아니다. 등록할 때 다시 볼 것에 `assets/demo.mp4`와 README의 데모 주소가 더해졌다(1절).
- 플러그인 사용자를 위한 모델 기본값. 플러그인은 모델을 정하지 않는다.

## 12. 버전 규칙

- `plugin.json`의 `version`과 `mcp_server/pyproject.toml`의 `version`은 항상 같다(`test_version_matches_server`).
- 플러그인에 실리는 것(MCP 도구, 스킬, 에이전트, hook, Remote Script)이 바뀌어 `main`에 들어갈 때 두 값을 함께 올린다. 캐시 설치가 쓰는 `scripts/install.sh`, `catalog/`, `.amxd`가 바뀔 때도 올린다. 문서와 테스트만 바뀌면 올리지 않는다.
- Claude Panel의 에이전트 소스(`m4l/ClaudePanel/agent/`)와 채팅 페이지(`m4l/ClaudePanel/ui/index.html`)만 바뀌면 올리지 않는다. 번들 `dist/agent.js`는 git에 없어서 캐시 설치는 패널을 쓰지 못한다. 권장 경로의 사용자는 `git pull` 뒤 다시 빌드하고 `install.sh`를 실행한다. 패널의 `.amxd`나 `install.sh`가 함께 바뀌면 위 규칙대로 올린다. 패널 키 입력(`docs/design/phase-5.md` 10절, 2026-12-31)은 `.amxd`와 `install.sh`를 바꾸지 않으므로 `0.2.0` 그대로다.
- `assets/` 아래 파일(데모 영상, 후원 QR 이미지)은 문서다. 이 파일만 바뀌면 올리지 않는다. README의 데모 주소와 `DEMO_URL`을 바꾸는 것도 문서와 테스트의 변경이므로 올리지 않는다. 데모를 더한 커밋도 `0.2.0` 그대로다.
- Phase 7a(2027-01-01)는 스킬 `ableton-instruments`와 악기 문서를 더하고 MCP 도구 결과에 `guide`를 붙인다. 실리는 것이 바뀌므로 `0.3.0`으로 올린다(`docs/design/phase-7.md` 0절 20번).
- 로컬 설치는 `version`으로 고정되지 않는다. 받은 폴더에서 읽히므로 `git pull`이 곧 업데이트다(11절 확인 5번). GitHub 주소로 받은 설치는 `version`이 받는 판을 정한다. 버전을 올리지 않은 커밋은 그 사용자에게 전달되지 않는다(11절 확인 6번).
- Session → Arrangement 넘기기 수정(`docs/design/arrange-handover.md`)은 MCP 도구의 인자와 결과, 스킬, Remote Script를 바꾼다. 실리는 것이 바뀌지만 `0.3.0`이 아직 나가지 않았다. 같은 PR로 나가므로 `0.3.0`에 함께 나가고 버전은 더 올리지 않는다.
- bridge 버전(`config.py`)은 따로 간다. 위 수정에서 0.3.1로 올렸다.

## 13. 구현 순서

1. `agents/session-auditor.md`(4절 명령) → 2. `hooks/hooks.json` → 3. `skills/setup/SKILL.md` → 4. `.claude-plugin/plugin.json`, `marketplace.json` → 5. `mcp_server/tests/test_plugin.py`(13개. README 테스트 둘은 6 뒤에 통과) → 6. `LICENSE`와 README 세 파일 → 7. 10절 수동 확인 1~4 → 8. `CLAUDE.md` 두 줄, `docs/progress.md` 항목 → 9. 사용자에게 11절 표를 넘긴다.

커밋에는 1절의 파일만 넣는다. 작업 트리에 있는 다른 변경은 섞지 않는다. `CLAUDE.md`와 `docs/progress.md`에는 사용자가 다른 작업으로 고친 줄이 커밋되지 않은 채 있다. 이 두 파일은 이 설계로 더한 줄만 골라서 스테이징하고(`git add -p`), 나머지 줄은 그대로 둔다.

## 14. 완료 기준

1. `test_plugin.py`의 13개 테스트가 통과하고 기존 pytest·unittest·패널 테스트가 그대로 통과한다. `list_tools`는 56개다.
2. `claude plugin validate .`가 종료 코드 0이고 경고는 `CLAUDE.md` 하나다.
3. 다른 폴더에서 `claude --plugin-dir <레포> mcp list`가 서버 하나를 보여준다.
4. `.mcp.json`, `.claude/**`, `scripts/install.sh`, `mcp_server/src/**`, `remote_script/**`에 diff가 없다.
5. 구현자가 끝 보고에 11절의 미검증 항목, 패널과 `ABLETON_CC_ROOT`의 입장, 정해지지 않은 것(아이콘, 공개 마켓플레이스 등록)을 적는다.
