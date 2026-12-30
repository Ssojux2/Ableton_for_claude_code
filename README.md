# ableton-cc

Claude Code가 Ableton Live 12를 제어하게 하는 플러그인이다. 공식 Live API만 쓴다. UI 자동화와 `.als` 파일 편집은 하지 않는다.

구성은 네 가지다.

- Remote Script `ClaudeBridge`: Live 안에서 돌면서 요청을 받는다. 접속은 127.0.0.1에서만 받는다.
- MCP 서버: Claude Code와 `ClaudeBridge`를 잇는다. 도구는 56개다.
- 스킬 7개: 작업 절차와 음악 지식을 담는다.
- 에이전트 1개: 세트를 읽고 상태를 보고한다.

## 필요한 것

- macOS
- Ableton Live 12 Suite. 12.4.6과 12.4.7에서 확인했다.
- `uv`
- Claude Code. 2.1.358에서 확인했다. 삭제 확인 hook이 실패할 때 도구 호출을 막는 기능은 2.1.295 이상에서 동작한다.

## 설치

먼저 레포를 받는다.

```
git clone https://github.com/Ssojux2/Ableton_CC.git
```

같은 폴더에서 받은 레포를 마켓플레이스로 추가하고 플러그인을 설치한다.

```
claude plugin marketplace add ./Ableton_CC
claude plugin install ableton-cc@ableton-cc
```

아래에서 `<레포>`는 레포를 받은 폴더의 경로다. 다른 폴더에서 실행할 때는 `./Ableton_CC` 자리에 `<레포>`를 적는다. 경로는 `/`, `./`, `../`, `~/` 가운데 하나로 시작하게 적는다. 폴더 이름만 쓰면 경로로 읽히지 않는다.

로컬 경로로 추가하면 파일이 복사되지 않는다. Claude Code가 레포에서 바로 읽는다. 그래서 설치한 뒤에 레포를 옮기거나 지우면 플러그인이 동작하지 않는다.

GitHub 주소를 `claude plugin marketplace add`에 바로 넣는 설치는 다루지 않는다. 그렇게 하면 플러그인이 캐시 폴더에 복사되는데, 이 플러그인으로는 확인하지 않았다.

한 세션에서만 쓰려면 설치하지 않고 이렇게 연다.

```
claude --plugin-dir <레포>
```

## 설정

1. Claude Code 세션에서 `/ableton-cc:setup`을 실행한다. 이 스킬은 Ableton의 User Library에 Remote Script와 M4L 장치를 설치한다. 인증 토큰은 `~/.config/ableton-cc/`에 만든다.
2. Live를 재시작한다.
3. Live의 Settings > Link, Tempo & MIDI > Control Surface에서 ClaudeBridge를 고른다. Input과 Output은 None으로 둔다.
4. 빈 세트를 연다.
5. Claude Code에 "Ableton 연결 상태 알려줘"라고 요청한다. Claude가 `bridge_status` 도구로 연결을 확인한다.

2~4단계는 Live에서 직접 한다.

## 쓰는 법

하고 싶은 일을 문장으로 요청한다.

- "90 BPM 로파이 8마디 비트 스케치해줘"
- "믹스 점검해줘"
- "verse 8마디, chorus 8마디로 Arrangement에 깔아줘"

스킬은 이름으로 직접 부를 수도 있다.

| 스킬 | 하는 일 |
|---|---|
| `/ableton-cc:beat-sketch` | 아이디어 한 줄을 Session 루프로 만든다 |
| `/ableton-cc:mix-check` | 재생 중에 미터를 재고 밸런스를 고친다 |
| `/ableton-cc:arrange-song` | Session 클립을 곡 구조로 Arrangement에 배치한다 |
| `/ableton-cc:ableton-compose` | 코드, 드럼, 베이스, 멜로디를 만드는 절차와 장르 템플릿 |
| `/ableton-cc:ableton-sound-design` | 악기와 이펙트를 싣고 소리를 만지는 절차 |
| `/ableton-cc:ableton-mix` | 게인, EQ, 컴프를 다루는 가이드 |
| `/ableton-cc:setup` | Remote Script를 설치하고 인증 토큰을 만든다 |

`setup`은 직접 불러야만 실행된다.

에이전트 `ableton-cc:session-auditor`는 세트의 구조, 레벨, 장치를 정리해 보고한다. 읽기 도구만 쓴다.

쓰기 요청 하나가 undo 한 단계다. 여러 변경을 `batch` 하나로 묶어도 한 단계다. `load_browser_item`, `duplicate_track`, `duplicate_scene`은 `batch` 안에서도 단계를 따로 만든다.

## 권한

도구 7개는 hook이 실행 전에 확인을 묻는다.

- 삭제 도구 5개: `delete_track`, `delete_scene`, `delete_clip`, `delete_device`, `remove_notes`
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

## 업데이트

로컬 설치에서는 레포가 곧 플러그인이다. 새 버전은 레포에서 `git pull`로 받는다. 레포가 바뀌면 다음 세션에서 반영된다. 열려 있는 세션에서는 `/reload-plugins`를 실행한다.

Remote Script를 고쳤으면 Live에서 새 세트를 연다. `config.py`를 고쳤으면 Live를 재시작한다.

`/ableton-cc:setup`은 다음 두 경우에 다시 실행한다.

- 플러그인 폴더의 위치가 바뀌었을 때
- 복사로 설치했는데 플러그인을 업데이트했을 때

## 플러그인에 들어 있지 않은 것

- Live 채팅 패널의 에이전트 번들 `m4l/ClaudePanel/dist/agent.js`. 직접 빌드해야 한다. 방법은 `docs/panel-setup.md`에 있다.
- 개발용 에이전트 `fable-planner`와 `fable-escalation`
- 프로젝트 설정의 모델과 `permissions`
- `CLAUDE.md`의 규칙. 핵심 규칙은 MCP 서버의 안내문으로 전달된다.

저장, 익스포트, freeze, 그룹은 API로 할 수 없다. Live에서 직접 한다.

## 이 레포 안에서 작업할 때

레포를 프로젝트로 열면 프로젝트 설정이 같은 MCP 서버와 스킬을 읽는다. 플러그인을 사용자 범위로 설치했다면 둘이 겹칠 수 있다. 레포에서 아래 명령을 한 번 실행해 플러그인을 끈다.

```
claude plugin disable ableton-cc@ableton-cc --scope local
```

## 제거

```
claude plugin uninstall ableton-cc@ableton-cc
claude plugin marketplace remove ableton-cc
bash <레포>/scripts/install.sh --uninstall
```

토큰은 남는다. 복사로 설치한 Remote Script는 스크립트가 지우지 않으므로 직접 지운다.

## 검증 명령

레포 루트에서 실행한다.

```
claude plugin validate .
(cd mcp_server && uv run pytest)
uv run --python 3.11 python -m unittest discover -s remote_script/tests -v
```

`claude plugin validate`에는 `--strict`를 붙이지 않는다. 루트의 `CLAUDE.md`에 대한 경고 때문에 실패한다.

## 라이선스

MIT 라이선스다. 전문은 `LICENSE`에 있다.

## 정해지지 않은 것

- 아이콘이 없다.
- 공개 마켓플레이스에 올리지 않았다. 레포만 GitHub에 공개돼 있다.

실제 세션에서 아직 확인하지 않은 동작은 `docs/design/plugin.md` 11절에 있다.
