# 버그 수정 설계: Session에서 Arrangement로 넘어가기

작성: fable-planner, 2027-01-01. 구현: Opus 5.6(high). 기준: Live 12.4.17, bridge 0.3.0, MCP 서버 0.3.0.
산출물: `set_session_state`의 `back_to_arrangement`·`view` 인자, 결과 필드 `arrangement_overridden`·`view`, `lom` 보완(Remote Script), 스킬과 규칙 문구.
목표: 모델이 `lom_*` 없이 Session에서 Arrangement로 넘어가고, 돌려받은 값이 실제 상태와 맞는다.

사용자가 본 오류 문구는 받지 못했다. 과거 세션 기록과 Live 로그에도 없다. 이 설계는 Live 12.4.17의 빈 세트에서 같은 절차를 돌려 재현한 사실(1절)에 맞춘 것이다. 사용자가 본 오류가 이것과 같은지는 [미검증]이다(10절 1번). Live에서 확인해야 하는 것은 [미검증]으로 적고 10절에 모았다.

## 0. 핵심 결정

설계에서 정한 것.

1. 도구를 늘리지 않는다(56개 그대로). `set_session_state`에 인자 둘을 더한다: `back_to_arrangement`, `view`. 허락 목록 세 곳(`.claude/settings.json`, `hooks/hooks.json`, `m4l/ClaudePanel/policy.json`)은 바꾸지 않는다.
2. 결과 필드의 이름은 `arrangement_overridden`이다. 뜻은 `Song.back_to_arranger` 그대로다(3절). Live의 이름은 쓰지 않는다. 이름만 보면 "true를 쓰면 돌아간다"로 읽히기 때문이다.
3. 돌려놓기와 뷰 전환은 MCP 서버가 `lom.set`, `lom.call`을 보내서 한다. bridge의 `session.set`에는 새 키를 보내지 않는다. bridge 0.3.0의 `session.set`은 모르는 키를 조용히 버린다(`handlers/session.py`의 `set_state`). 그래서 새 키를 그대로 넘기면 아무 일도 없이 성공으로 돌아온다.
4. 그래서 돌려놓기는 지금 bridge(0.3.0)로 된다. 뷰 전환만 Remote Script 변경이 필요하다. 옛 bridge에서 `view`는 정해진 문구의 오류로 끝난다(4.7절).
5. MCP 서버는 bridge 버전으로 갈라 보지 않는다. `config.py`는 핫 리로드되지 않아서, 새 세트를 열어 새 코드가 읽힌 뒤에도 버전은 옛 값으로 남는다. 결과에 필드가 있는지와 오류 문구로 판단한다.
6. 자동으로 돌려놓지 않는다. `transport`와 `arrange_sections`는 결과에 `arrangement_overridden`과 경고만 싣는다. 돌려놓기는 재생 중인 Session 클립을 멈추므로 모델이 `set_session_state back_to_arrangement=true`를 따로 부른다.
7. `back_to_arrangement`와 `view`는 다른 키와 함께 줄 수 없고 `batch`에 넣을 수 없다. 둘끼리는 함께 줄 수 있다. 호출 하나의 뜻을 하나로 두려는 것이다(`set_device`의 `re_enable`과 같은 방식).
8. 낡은 값은 "쓰기 요청 뒤에 따로 읽기 요청"으로 고친다(`_play_from`과 같은 방식). 대상은 `set_session_state`의 새 인자, `lom_set`, `transport`의 `play`·`stop`·`continue`·`stop_all_clips`다. `transport stop`이 `is_playing: true`를 돌려주는 문제도 여기서 함께 고친다.
9. `View` 다섯 종류는 멤버가 있는지로 가린다. `probe-results.json`에 멤버가 있는 둘(`Song.View`, `Application.View`)만 표에 올린다. 나머지 셋은 지금의 `dir()` 요약으로 보낸다.
10. `Application.View`에 허용하는 메서드는 `focus_view`, `show_view`, `hide_view`, `is_view_visible`, `available_main_views`다. 이것은 Live가 컨트롤 서피스에 내준 LOM 호출이고 키 입력이나 클릭을 흉내 내지 않으므로 범위 안이다. `scroll_view`, `zoom_view`, `toggle_browse`와 `Application.press_current_dialog_button`은 화면 조작을 흉내 내는 쪽이라 허용하지 않는다.
11. `lom.set`은 bool 속성에 정수 0과 1을 받는다. 경로 문법이 Max LOM 것이고 Max LOM의 bool은 0과 1이다. 다른 값은 지금처럼 거부한다.
12. `BRIDGE_VERSION`을 `0.3.1`로 올린다. Phase 4 뒤 처음으로 bridge의 결과와 허용 목록이 바뀐다. 이 값은 기록일 뿐이다(결정 5). smoke 스크립트들이 `startswith("0.3")`을 검사하므로 `0.3.x`를 벗어나지 않는다.

사용자가 정할 것. 권장안대로 설계했다. 다르게 정하면 괄호 안의 절만 바뀐다.

| 번호 | 정할 것 | 권장 |
|---|---|---|
| U1 | `set_session_state`의 `back_to_arrangement`와 `view`가 허락을 묻는가 | 묻지 않는다. 세트의 내용은 바뀌지 않는다. `fire_scene`, `transport stop_all_clips`와 같은 급이다. `re_enable`(Phase 7 결정 22)과 같은 방식이다 |
| U2 | `arrange_sections`나 `transport`가 알아서 돌려놓는가 | 하지 않는다(결정 6). 대안은 `arrange_sections`에 `back_to_arrangement` 인자를 두는 것이다(4.3절) |
| U3 | 뷰 전환을 넣는가. `CLAUDE.md`의 "UI 자동화는 하지 않는다"와의 경계 | 넣는다(결정 10). 빼면 5.1절의 허용 목록 한 줄과 `view` 인자가 빠지고, 스킬은 사용자에게 Tab 키를 부탁한다 |
| U4 | Remote Script를 고치는가. `docs/design/phase-7.md` 머리의 "bridge 0.3.0(바꾸지 않는다)"와 다르다 | 고친다. 그 문장은 Phase 7의 범위다. 이 수정은 별개다. 고친 뒤 사용자가 Live에서 새 세트를 열어야 읽힌다. 버전 숫자는 Live를 다시 켠 뒤에 바뀐다 |
| U5 | MCP 서버와 플러그인의 버전 | 구현할 때 `mcp_server/pyproject.toml`에 적힌 버전의 patch를 1 올린다(오늘은 0.3.0 → 0.3.1. `plugin.md` 12절). Phase 7은 0.3.1을 7b-4에, 0.3.2를 7c에 잡아 두었다. 이 PR이 먼저 올리면 그 둘이 하나씩 밀린다. 사용자가 Phase 7 가지와 한 번에 내보내기로 하면 따로 올리지 않는다 |

## 1. 증상과 원인

재현: `fire_scene`(또는 `fire_clip`) → `transport stop` → `arrange_sections` → `transport action=play position=0`. MCP 서버를 프로세스 안에서 띄워 불렀다.

| 번호 | 증상 | 원인(코드 위치) |
|---|---|---|
| S1 | Session을 재생한 트랙은 Arrangement를 재생하지 않는다. 그 트랙은 `playing_slot_index: 0`, `Track.back_to_arranger: true`다. `fire_scene`은 다른 트랙의 빈 슬롯도 건드려 `Song.back_to_arranger`도 true가 된다. `arrange-song` 5단계는 Arrangement가 아니라 Session 클립을 들려준다 | Live의 동작이다. 이 상태를 알려 주는 결과도, 푸는 전용 길도 없다. `handlers/session.py`의 `state`에 이 값이 없고, `tools/session.py`의 `set_session_state`에 인자가 없다. `.claude/skills/arrange-song/SKILL.md` 22행은 곧바로 재생한다 |
| S2 | 푸는 길이 `lom_set`뿐이고 허락을 묻는다 | `permissions.ask`, 패널 `policy.json` |
| S3 | `lom_set ... prop="back_to_arranger" value=0` → `[-32602] value: 'back_to_arranger' is a bool` | `handlers/lom.py` 222행. MCP 도구의 `value`는 `bool \| int \| float \| str`이라 0이 정수로 간다 |
| S4 | `value=true`는 아무 일도 하지 않는다. 눌러야 하는 값은 `false`다 | Live의 뜻이다. 이 속성은 "Back to Arrangement 버튼이 켜져 있다"이고 false를 쓰면 버튼을 누른 것이 된다 |
| S5 | `value=false`를 쓰면 결과가 `"value": true`다. 이어서 `lom_get`을 하면 false다 | `handlers/lom.py` 224~225행이 같은 tick에 다시 읽는다. Live는 이 쓰기를 다음 tick에 반영한다 |
| S6 | `lom_call path="live_app view" method="focus_view"` → `method not allowed: View.focus_view`. `lom_describe`의 `methods`가 빈 목록이다 | `handlers/lom.py` 47행 `CALL_ALLOWLIST["View"]`는 `Song.View`용이다. `Application.View`의 타입 이름도 `View`다 |
| S7 | `lom_get path="live_app view"`의 기본 결과가 빈 `props`다. `live_set tracks N view`, `... arrangement_clips 0 view`도 같다 | `handlers/lom.py` 29행 `SUMMARY_PROPS["View"]`가 `Song.View`의 이름뿐이다. 없는 이름은 기본 요약에서 조용히 빠진다(189~198행) |
| S8 | `transport action=stop`의 결과가 `is_playing: true`다 | `handlers/session.py` 177행이 같은 tick에 상태를 읽는다 |

`Song.back_to_arranger = false`는 전체를 돌려놓는다. 그 뒤 `transport play position=0`에서 그 트랙의 `playing_slot_index`는 -1이었다. `Track.back_to_arranger = false`는 그 트랙만 돌려놓는다.

문제없던 것(Arrangement 클립 경로에서): `get_clip`, `set_clip`, `get_notes`, `add_notes`, `modify_notes`, `transform_notes`, `remove_notes`, `delete_clip`, `create_arrangement_clip`, `lom_get`, `lom_describe`, `lom_children`, `lom_set ... prop="detail_clip"`. 알려진 거부(`set_automation`, Arrangement 클립을 준 `duplicate_clip_to_arrangement`와 `fire_clip`)는 그대로 둔다.

## 2. 파일

```
mcp_server/src/ableton_cc/tools/_common.py     변경: ARRANGEMENT_OVERRIDDEN, arrangement_overridden() (4.1절)
mcp_server/src/ableton_cc/tools/session.py     변경: set_session_state, transport, docstring 넷 (4.2, 4.4, 4.8절)
mcp_server/src/ableton_cc/tools/arrange.py     변경: 결과에 arrangement_overridden과 경고 (4.3절)
mcp_server/src/ableton_cc/tools/lom.py         변경: lom_set이 따로 다시 읽는다 (4.5절)
mcp_server/src/ableton_cc/tools/batch.py       변경: set_session_state의 새 인자 거부 (4.6절)
mcp_server/src/ableton_cc/tools/scenes.py, clips.py, tracks.py   변경: docstring만 (4.8절)
mcp_server/src/ableton_cc/tools/__init__.py    변경: 머리 설명 한 문장
mcp_server/src/ableton_cc/server.py            변경: INSTRUCTIONS (6.2절)
mcp_server/tests/test_handover.py              신규 (7.2절)
mcp_server/tests/test_tools.py, test_transport.py, test_arrange_tool.py   변경 (7.2절)
remote_script/ClaudeBridge/handlers/lom.py     변경: View 구별, 허용 목록, bool 0/1 (5.1절)
remote_script/ClaudeBridge/handlers/session.py 변경: state와 overview의 새 필드 (5.2절)
remote_script/ClaudeBridge/handlers/common.py  변경: track_detail의 새 필드 (5.2절)
remote_script/ClaudeBridge/config.py           변경: BRIDGE_VERSION = "0.3.1"
remote_script/tests/fake_live.py, test_handlers_offline.py   변경 (7.1절)
scripts/smoke_mcp.py                           변경: H 단계 (7.3절)
.claude/skills/arrange-song, beat-sketch, mix-check, ableton-compose, ableton-sound-design   변경 (6.4절)
m4l/ClaudePanel/agent/src/prompt.ts            변경: 규칙 8 (6.3절). 번들을 다시 만든다
CLAUDE.md                                      변경: 조작 규칙 11 (6.1절)
mcp_server/pyproject.toml, .claude-plugin/plugin.json   변경: 버전 (U5)
docs/design/plugin.md                          변경: 12절에 두 줄, 59행의 INSTRUCTIONS 줄 수 (아래)
docs/api-findings.md, docs/progress.md         변경: 확인 결과, 진행 기록
```

`docs/design/plugin.md`는 구현자가 8절 3단계에서 고친다.

- 12절에 더한다: "Session → Arrangement 넘기기 수정(`docs/design/arrange-handover.md`)은 MCP 도구의 인자와 결과, 스킬, Remote Script를 바꾼다. 실리는 것이 바뀌므로 `<올린 버전>`으로 올린다."
- 12절의 마지막 줄을 바꾼다: "bridge 버전(`config.py`)은 따로 간다. 위 수정에서 0.3.1로 올렸다."
- 59행의 "`INSTRUCTIONS` 7줄"을 실제 줄 수로 고친다.

`docs/PLAN.md`와 `docs/design/phase-7.md`는 이 작업에서 고치지 않는다. 어긋나는 점은 11절에 적었다.

## 3. 이름과 결과 필드

| 이름 | 자리 | 뜻 |
|---|---|---|
| `arrangement_overridden` | 결과(곡) | `Song.back_to_arranger`의 값이다. true면 Live의 Back to Arrangement 버튼이 켜져 있다. 적어도 한 트랙이 Arrangement 클립 대신 Session을 따른다(Session 클립이 재생 중이거나, 실행했다가 멈춘 상태). 그 트랙의 Arrangement 클립은 들리지 않는다. `null`은 읽지 못했다는 뜻이다 |
| `arrangement_overridden` | `get_track` 결과(트랙) | `Track.back_to_arranger`의 값이다. 그 트랙이 Session을 따른다 |
| `view` | 결과 | `"session"` 또는 `"arrangement"`. `Application.View.focused_document_view`가 `Session`이면 앞의 것, `Arranger`면 뒤의 것이다. 그 밖의 값과 읽지 못한 경우는 `null`이다 |
| `back_to_arrangement` | `set_session_state` 인자 | `true`만 받는다. Back to Arrangement 버튼을 누른다(`Song.back_to_arranger = False`를 쓴다). Session을 따르던 트랙이 모두 Arrangement로 돌아오고 그 트랙의 Session 클립은 멈춘다 |
| `view` | `set_session_state` 인자 | `"session"` 또는 `"arrangement"`. Live의 메인 화면을 바꾼다 |

필드가 붙는 자리.

| 도구 | 옛 bridge(0.3.0) | 다시 읽힌 bridge |
|---|---|---|
| `set_session_state`(새 인자를 줬을 때) | `arrangement_overridden`(읽기 요청 하나 더). `view` 없음 | 둘 다 |
| `transport action=play position=` | `arrangement_overridden`(읽기 요청 하나 더) | 둘 다 |
| `arrange_sections` | `arrangement_overridden` | 같다 |
| `get_session_state`, 위에 없는 `set_session_state`와 `transport` | 없음 | 둘 다(bridge의 `state`가 싣는다) |
| `get_session_overview` | 없음 | true일 때만 `arrangement_overridden: true` |
| `get_track` | 없음 | 일반 트랙에만 `arrangement_overridden` |

`get_session_state`에는 옛 bridge용 읽기를 더하지 않는다. 이 도구는 재생 확인에서 `time`을 읽는 데 쓰인다(`phase-7.md` 3.3절 절차 6). 요청을 더하면 `time`이 그만큼 낡는다.

## 4. MCP 서버

Remote Script를 고치기 전에 구현하고 Live에서 확인한다(8절 1단계).

### 4.1 공통(`tools/_common.py`)

```python
ARRANGEMENT_OVERRIDDEN = ("Session clips were launched, so at least one track follows Session and its Arrangement "
                          "clips are not heard. To hear the Arrangement, call set_session_state "
                          "back_to_arrangement=true first (it stops the Session clips on those tracks).")

def arrangement_overridden(ctx: Context, state: dict[str, Any] | None = None) -> bool | None:
    """Song.back_to_arranger. From `state` when the bridge put it there, else one lom.get. None when it cannot be read; never raises."""
```

- `state`에 키 `arrangement_overridden`이 있으면 그 값을 돌려준다. 요청을 보내지 않는다.
- 없으면 `forward(ctx, "lom.get", {"path": "live_set", "props": ["back_to_arranger"]})`를 보내고 `props["back_to_arranger"]`를 돌려준다. 불리언이 아니면 `None`이다.
- `ToolError`는 잡아서 `None`을 돌려준다. 앞의 쓰기나 재생은 이미 끝났고 그 결과를 돌려줘야 하기 때문이다.
- 경로와 속성 이름은 코드에 적힌 값만 쓴다. 호출자가 준 문자열을 넘기지 않는다.

### 4.2 `set_session_state`

서명 끝에 더한다.

```python
back_to_arrangement: bool | None = None,
view: Literal["session", "arrangement"] | None = None,
```

둘 다 `None`이면 지금과 똑같다(`session.set` 하나). 이때 두 키는 `clean_params`가 떨어뜨리므로 bridge에 가지 않는다.

하나라도 주어지면 `session.set`을 보내지 않고 아래 순서로 한다(`tools/session.py`의 새 함수 `_hand_over`).

| 순서 | 조건 | 요청 |
|---|---|---|
| 1 | `view`가 있다 | `lom.call {"path": "live_app view", "method": "focus_view", "args": ["Arranger"]}`. `"session"`이면 `["Session"]` |
| 2 | `back_to_arrangement`가 참이다 | `lom.set {"path": "live_set", "prop": "back_to_arranger", "value": false}` |
| 3 | 늘 | `session.get` |
| 4 | 3의 결과에 `arrangement_overridden`이 없다(옛 bridge) | `arrangement_overridden(ctx, state)`가 `lom.get` 하나를 보낸다 |

- 뷰를 먼저 쓴다. 옛 bridge는 1에서 실패하므로 아무것도 바뀌지 않은 채 오류로 끝난다.
- 결과: 3의 상태에 `arrangement_overridden`을 넣은 것이다. `view`는 bridge가 실었을 때만 있다.
- `back_to_arrangement`를 줬는데 결과의 `arrangement_overridden`이 true면 `warnings`에 `back_to_arrangement was written but arrangement_overridden is still true; read get_session_state again`을 넣는다. 오류로 올리지 않는다.
- `view`를 줬는데 결과의 `view`가 있고 다르면 `warnings`에 `view was written but Live reports '<값>'; read get_session_state again`을 넣는다.
- 경고가 없으면 `warnings` 키를 넣지 않는다.

오류 문구(`ToolError`).

| 경우 | 문구 | 보낸 요청 |
|---|---|---|
| 새 인자와 다른 키를 함께 줬다 | `view and back_to_arrangement cannot be combined with other keys: send those in a separate call. Nothing was changed.` | 0건 |
| `back_to_arrangement=false` | `back_to_arrangement only takes true: it presses Live's Back to Arrangement button. To give a track to Session, launch a clip or scene (fire_clip, fire_scene). Nothing was changed.` | 0건 |
| 1이 실패했고 bridge 오류에 `method not allowed`가 있다(옛 bridge) | `view needs a newer ClaudeBridge than the one Live has loaded. Nothing was changed. Call again without view: back_to_arrangement=true works with this bridge, and the user can switch the view with the Tab key. To make view work, open a new Live set (or restart Live) so the Remote Script reloads. (<bridge 오류>)` | 1 |
| 1이 다른 까닭으로 실패 | `view was not changed: <bridge 오류>. Nothing was changed.` | 1 |
| 2가 실패, `view`를 함께 줬다 | `view is now '<view>', but Back to Arrangement was not pressed: <bridge 오류>` | 1, 2 |
| 2가 실패, `view`가 없다 | `Back to Arrangement was not pressed: <bridge 오류>` | 2 |
| 3이 실패 | `the change was written, but the state could not be read back: <bridge 오류>` | 3까지 |

- undo: `lom.set`과 `lom.call`은 bridge에서 undo 단계로 감싼다. `back_to_arranger` 쓰기는 undo 단계를 더하지 않는다(7.3절 H3, 옛 bridge: a=1, b=1, 0단계). 끝 보고의 Cmd+Z 횟수에 넣지 않는다. 뷰 쓰기가 단계를 더하는지는 [미검증]이다. 확인: 다시 읽힌 bridge에서 H3의 (다). 확인 전에는 횟수에 넣지 않는다.
- 재생 중에 돌려놓으면 Session 클립이 멈추고 Arrangement가 이어지는지는 [미검증]이다. 재현은 멈춘 상태에서만 했다. 확인: 7.3절 H4.

### 4.3 `arrange_sections`

- 복제가 끝난 뒤 `arrangement_overridden(ctx)`를 부른다(`state` 없이. 요청은 `lom.get` 하나이고 두 bridge에서 모두 된다).
- 결과에 `"arrangement_overridden": <값>`을 넣는다. true면 `warnings`에 `ARRANGEMENT_OVERRIDDEN`을 더한다.
- 읽기가 실패하면 값은 `None`이고 도구는 성공한다.
- 돌려놓지는 않는다(결정 6). U2에서 인자를 두기로 하면 `back_to_arrangement: bool = False`를 더하고, 참일 때 복제 뒤에 4.2절의 2~4를 한다.

### 4.4 `transport`

서명은 그대로다.

| 호출 | bridge 요청 | 결과 |
|---|---|---|
| `undo`, `redo`, `tap_tempo` | `session.transport {action}` | bridge 결과 그대로(지금과 같다) |
| `play`(위치 없음), `stop`, `continue`, `stop_all_clips` | `session.transport {action}` → `session.get` | 둘째 요청의 상태에 첫 결과의 `changed`를 넣은 것 |
| `play`, `position` 있음 | 지금의 `_play_from` 그대로. 마지막 상태에 `arrangement_overridden`이 없으면 `lom.get` 하나 | 지금 결과에 `arrangement_overridden`을 더한다. true면 `warnings: [ARRANGEMENT_OVERRIDDEN]` |

- 둘째 요청이 실패하면 `'<action>' was sent, but the state could not be read back: <bridge 오류>`.
- `_play_from`의 요청 순서는 바꾸지 않는다. 위치를 쓰기 전에 읽기를 넣지 않는다. `arrangement_overridden`은 `jumped`를 셈한 마지막 상태 뒤에 읽는다.
- 위치 없는 `play`에는 경고를 붙이지 않는다. Session을 재생하려는 호출일 수 있다. 위치를 준 `play`는 Arrangement를 들으려는 호출로 본다(`arrange-song`, `mix-check`, `phase-7.md` 3.3절 절차 6이 그렇게 쓴다).
- `arrangement_overridden`이 false이거나 `None`이면 `warnings` 키를 넣지 않는다.
- [미검증] `play`, `continue`, `stop_all_clips`의 같은 tick 결과도 낡은지. 재현한 것은 `stop`뿐이다. 낡지 않았더라도 읽기 하나가 더해질 뿐이다.

### 4.5 `lom_set`

- `lom.set` 뒤에 `lom.get {"path": path, "props": [prop]}`를 따로 보낸다. 결과의 `value`를 `props[prop]`으로 바꾼다.
- 읽기가 실패하거나 `props`에 그 키가 없으면 bridge의 `value`를 그대로 두고 `"note": "value was read in the same tick as the write and may be stale; read it again with lom_get"`을 넣는다.
- `prop`이 `back_to_arranger`면 `"note": "back_to_arranger is true while Session overrides the Arrangement. Writing false presses Back to Arrangement; writing true does nothing. set_session_state back_to_arrangement=true does the same."`을 넣는다. 두 `note`가 겹치면 이 문장만 넣는다.
- 허락 목록은 그대로다. `lom_set`은 계속 허락을 묻는다.

### 4.6 `batch`

- `build_ops`에서 `set_session_state` op의 `view`나 `back_to_arrangement`가 `None`이 아니면 보내기 전에 거부한다: `ops[i] (set_session_state): view and back_to_arrangement cannot run inside batch; call set_session_state on its own. Nothing was run.` 검사는 모르는 인자 검사 다음에 둔다.
- `false`도 거부한다. `null`은 없는 것으로 보고 `session.set`으로 나간다(`clean_params`가 떨어뜨린다).
- 까닭: bridge가 `lom.set`과 `lom.call`을 `batch`에서 거부한다. `batch` 뒤로 미루는 방식(`re_enable`)은 쓰지 않는다. 같은 tick에는 결과를 읽을 수 없고, 묶어야 할 undo 단계도 없다.
- `batch` docstring 셋째 줄의 거부 목록에서 `transport,` 뒤에 `set_session_state view/back_to_arrangement,`를 더한다.

### 4.7 옛 bridge(0.3.0)와 붙었을 때

| 호출 | 동작 |
|---|---|
| `set_session_state back_to_arrangement=true` | 된다. 요청 셋(`lom.set`, `session.get`, `lom.get`) |
| `set_session_state view=...` | 4.2절의 `view needs a newer ClaudeBridge ...` 오류. 아무것도 바뀌지 않는다. `back_to_arrangement`를 함께 줬어도 돌려놓지 않는다 |
| `transport action=play position=`, `arrange_sections` | `arrangement_overridden`과 경고가 나온다 |
| `transport action=stop` 등 | 다시 읽은 상태가 나온다. 새 필드는 없다 |
| `get_session_state`, `get_session_overview`, `get_track` | 새 필드가 없다 |
| `lom_set` | 다시 읽은 값이 나온다. bool에 0이나 1을 주면 `value: '<prop>' is a bool` 오류다 |
| `lom_get path="live_app view"` | 빈 `props`(그대로). `lom_call ... focus_view`는 `method not allowed`(그대로) |

### 4.8 docstring(3줄 이하)

`get_session_overview` 둘째 줄.

```
tracks[].clips = [[slot, name, length_beats]]; arr = arrangement clip count; vol/pan are display text; arrangement_overridden: true appears when launched Session clips keep tracks from playing the Arrangement.
```

`get_session_state`.

```
Song state: tempo, signature, transport, loop, metronome, record mode, scale, undo, selection, view ("session" | "arrangement"), arrangement_overridden.
Times in beats. arrangement_overridden = Live's Back to Arrangement button is lit: a launched Session clip or scene keeps at least one track from playing its Arrangement clips (set_session_state back_to_arrangement=true gives it back). view and arrangement_overridden are missing on an older ClaudeBridge.
Read-only.
```

`set_session_state`.

```
Set song properties (only given keys); returns the state re-read after the change.
tempo 20-999 BPM, root_note 0-11 (0=C), scale_name e.g. 'Minor', loop/position in beats. loop/record_mode/position apply next tick ("pending"; re-read). record_mode=true starts recording.
view="arrangement"|"session" switches Live's main view. back_to_arrangement=true presses Back to Arrangement: every track that follows a launched Session clip plays its Arrangement clips again (those Session clips stop). These two go alone or together, never with other keys or inside batch; check view and arrangement_overridden (false) in the result.
```

`transport`. 첫 줄 끝과 둘째 줄 끝에 더한다.

```
Transport control: play, stop, continue, stop_all_clips, undo, redo, tap_tempo. Never runs inside `batch`. play/stop/continue/stop_all_clips return the state read back in a second request.
position (beats, play only): Live starts at its own start point and the playhead is then moved there, so the start of the song may sound for about 0.4 s. The result has position {requested, time, jumped}; check jumped. It also has arrangement_overridden: if true, tracks that follow Session do not play the Arrangement (warnings says how to give them back).
undo reverts the most recent undo step: the last write request or batch, unless the user edited in Live since. Cmd+Z in Live is the same stack.
```

나머지는 한 문장씩 더한다.

| 도구 | 자리 | 문장 |
|---|---|---|
| `arrange_sections` | 셋째 줄 끝 | `The result has arrangement_overridden: if true, launched Session clips keep some tracks from playing the Arrangement; call set_session_state back_to_arrangement=true before playing it.` |
| `fire_scene` | 셋째 줄 끝 | `Its tracks then follow Session, not the Arrangement, until set_session_state back_to_arrangement=true.` |
| `fire_clip` | 셋째 줄 끝 | `That track then follows Session, not the Arrangement, until set_session_state back_to_arrangement=true.` |
| `get_track` | 첫 줄 끝 | `arrangement_overridden = this track follows Session, not its Arrangement clips.` |
| `lom_set` | 첫 줄 끝 | `bool props take true/false.` |
| `lom_set` | 셋째 줄 | `Returns the value read back in a second request (Live applies some properties a tick later); cannot run inside `batch`.` |

`tools/__init__.py` 머리 설명의 마지막 문장을 바꾼다: `transport, set_session_state with view / back_to_arrangement, lom_set, arrange_sections and set_automation / set_device with re_enable send follow-up requests.`

## 5. Remote Script

고친 뒤 사용자가 Live에서 새 세트를 열어야 읽힌다. 그전에는 Live에서 확인할 수 없다. `config.py`의 버전 숫자는 Live를 다시 켠 뒤에 바뀐다.

### 5.1 `handlers/lom.py`

`View` 구별.

```python
# Five Live classes are all named "View". Only the two whose members docs/probe-results.json lists get a table
# entry; the others (Track.View, Clip.View, Device.View) fall through to the dir() summary and have no methods.
VIEW_KINDS = (("AppView", "focused_document_view"), ("SongView", "selected_track"))

def _view_kind(obj):
    members = dir(obj)
    for kind, marker in VIEW_KINDS:
        if marker in members:
            return kind
    return None
```

- `_kinds(obj)`: 타입 이름이 `View`면 `_view_kind(obj)`가 준 이름 하나만 담은 목록을 돌려준다. `None`이면 빈 목록이다. 다른 타입은 지금과 같다.
- `dir()`로 본다. 프로퍼티를 읽지 않으므로 Live가 값을 내다가 던지는 예외에 걸리지 않는다.
- 결과의 `type`은 계속 `View`다(`lom_path.type_name`은 바꾸지 않는다).
- 빈 목록이면 `_summary_props`가 지금의 `dir()` 경로(값이 bool, int, float, str인 속성)로 가고 `_allowed_methods`는 빈 dict다.

표.

```python
SUMMARY_PROPS:   "View" 항목을 지우고
    "SongView": "selected_track selected_scene detail_clip highlighted_clip_slot selected_parameter",
    "AppView": "focused_document_view browse_mode",
CALL_ALLOWLIST:  "View" 항목을 지우고
    "SongView": {"select_device": ("obj",)},
    "AppView": {"focus_view": ("str",), "show_view": ("str",), "hide_view": ("str",),
                "is_view_visible": ("str",), "available_main_views": ()},
```

- `scroll_view`, `zoom_view`, `toggle_browse`는 넣지 않는다(결정 10). `CALL_ALLOWLIST["Application"]`도 그대로다.
- 뷰 이름은 검사하지 않는다. 없는 이름은 Live가 던진 오류(`[-32003]`)로 돌아간다.
- [미검증] `focus_view("Arranger")`가 12.4.17에서 메인 화면을 Arrangement로 바꾸는지, 다음 요청에서 `focused_document_view`가 `Arranger`로 읽히는지. 확인: 7.3절 H6과 사용자의 눈. 안 바뀌면 `show_view`로 해 보고, 그것도 안 되면 planner에게.
- [미검증] `is_view_visible`이 인자 하나로 불리는지(둘째 인자 `main_window_only`가 기본값을 갖는다고 본다). `available_main_views()`의 반환이 `to_json`에서 문자열 목록이 되는지. 확인: 7.3절 H7의 `[info]`. 안 되면 그 메서드만 목록에서 뺀다.
- [미검증] `Track.View`, `Clip.View`, `Device.View`의 멤버. `probe-results.json`에 없다. 확인: 7.3절 H7이 `lom_describe` 결과를 `[info]`로 찍는다. 그 결과로 표에 올릴지는 나중에 정한다.

`lom.set`의 bool.

```python
elif isinstance(current, bool) and not isinstance(value, bool):
    if isinstance(value, int) and value in (0, 1):
        value = bool(value)
    else:
        raise invalid("value: '%s' is a bool; pass true or false" % prop)
```

- 실수(`1.0`), 문자열(`"true"`), 다른 정수는 거부한다.
- `lom.set`의 결과는 그대로 같은 tick의 값이다. 모듈 docstring에 한 문장을 더한다: `lom.set returns the property as read in the same tick; Live applies some writes a tick later (back_to_arranger, loop), so clients read again in a later request.`

### 5.2 `handlers/session.py`, `handlers/common.py`

`session.py`.

```python
MAIN_VIEWS = {"Session": "session", "Arranger": "arrangement"}

def _main_view():
    try:
        return MAIN_VIEWS.get(str(common.app().view.focused_document_view))
    except Exception:
        return None
```

- `state(song)`에 두 키를 더한다(`session_record` 다음): `"arrangement_overridden"`은 `common.safe(song, "back_to_arranger")`가 `None`이면 `None`, 아니면 `bool(...)`. `"view"`는 `_main_view()`.
- `overview(song, params)`: `common.safe(song, "back_to_arranger")`가 참일 때만 `out["arrangement_overridden"] = True`를 넣는다(`mute`, `solo`와 같은 방식).
- `set_state`와 `transport`는 바꾸지 않는다. 새 키를 받지 않는다(결정 3).

`common.py`의 `track_detail`: `where == "tracks"` 블록에서 `safe(track, "back_to_arranger")`가 `None`이 아니면 `out["arrangement_overridden"] = bool(...)`을 넣는다. 리턴과 마스터에는 넣지 않는다.

`state`가 같은 요청 안에서 돌려주는 값은 같은 tick의 것이다. `session.set`과 `session.transport`의 결과에서 새 두 키는 낡았을 수 있다. MCP 서버는 그 값을 쓰지 않는다. 4.2절과 4.4절이 쓰는 값은 모두 따로 보낸 `session.get`의 것이다.

## 6. 문구

### 6.1 `CLAUDE.md`

"Ableton 조작 규칙"에 11번을 더한다.

> 11. Session 클립이나 씬을 실행한 트랙은 그 뒤 Arrangement를 재생하지 않는다(Live의 Back to Arrangement 버튼이 켜진 상태다. 결과의 `arrangement_overridden`이 true다). Arrangement를 들려주기 전에 `set_session_state back_to_arrangement=true`를 부르고 결과의 `arrangement_overridden`이 false인지 본다. 이 호출은 재생 중인 Session 클립을 멈춘다. 사용자가 Session을 듣고 있으면 먼저 묻는다. 화면도 바꾸려면 `view="arrangement"`를 함께 준다. `view`가 오류를 내면 `back_to_arrangement=true`만 다시 보낸다. `lom_set`으로 하지 않는다.

규칙, `INSTRUCTIONS`, 패널 규칙은 `back_to_arrangement=true`를 앞에 둔다. 옛 bridge에서 `view`를 함께 주면 호출 전체가 오류로 끝나기 때문이다(4.7절).

### 6.2 MCP `INSTRUCTIONS`

7번 줄을 더한다(Phase 7c의 `max_send` 줄이 먼저 들어가 있으면 8번).

```
7. A launched Session clip or scene keeps its track off the Arrangement (arrangement_overridden: true). To hear the Arrangement, first call set_session_state back_to_arrangement=true; it stops those Session clips, so ask if the user is listening to them.
```

- 길이: 지금 `INSTRUCTIONS`는 약 1,250자이고 이 줄이 약 250자다. Phase 7b-4(4번 줄 바꾸기, 2번 줄 끝)와 7c(`max_send` 줄)가 약 500자를 더 쓴다. 합치면 약 2,000자다.
- [미검증] Claude Code가 MCP 서버의 `instructions`와 도구 설명을 2,048자에서 자르는 것으로 알고 있다. 이 레포의 문서에는 적혀 있지 않다. 그래서 이 줄을 짧게 썼고, 테스트로 길이를 묶는다(7.2절). 테스트가 막으면 줄을 더하는 쪽(7b-4, 7c)이 문구를 줄인다.

### 6.3 패널 `prompt.ts`

- 규칙 8을 더한다: `"8. A launched Session clip or scene keeps its track off the Arrangement (arrangement_overridden: true in results). To hear the Arrangement, first call set_session_state back_to_arrangement=true and check arrangement_overridden is false. It stops those Session clips, so ask first if the user is listening to them. Add view=\"arrangement\" to switch the view; if view fails, send back_to_arrangement=true alone. Do not use lom_set for this.",`
- 주석 `(c) operating rules`의 규칙 번호 목록 끝에 `11`을 더한다.
- 절차 스킬 셋은 번들에 통째로 들어간다. 6.4절을 고친 뒤 `npm --prefix m4l/ClaudePanel/agent run build`로 다시 만든다.

### 6.4 스킬

`arrange-song/SKILL.md`. 3단계에 항목을 더하고 5단계를 바꾼다.

> 3단계에 더하는 항목:
>    - 결과의 `arrangement_overridden`이 true면 Session 클립을 실행한 트랙이 Arrangement를 재생하지 않는 상태다. 5단계에서 돌려놓는다.
>
> 5. **들려주기:**
>    1. `set_session_state view="arrangement" back_to_arrangement=true`. 화면이 Arrangement로 바뀌고 Session을 따르던 트랙이 Arrangement로 돌아온다. 재생 중인 Session 클립은 멈춘다. 1단계에서 `playing`이 true였으면 먼저 묻는다.
>       - 확인: 결과의 `arrangement_overridden`이 false이고 `view`가 `"arrangement"`다.
>       - 오류에 `needs a newer ClaudeBridge`가 있으면 `back_to_arrangement=true`만 다시 보낸다. 화면은 사용자에게 Tab 키를 부탁한다.
>    2. `transport action=play position=0`. 결과의 `arrangement_overridden`이 false여야 한다. true면 1번을 다시 한다(한 번만).
>    3. `transport action=stop`.
>    - 보고: 마디 표와 총 길이(마디, 초 = `bars * 4 * 60 / tempo`).

`beat-sketch/SKILL.md`. 7단계에 항목을 더한다.

> - `fire_scene`으로 들은 트랙은 Arrangement 대신 Session을 따른다(`arrangement_overridden`). Session 루프를 만드는 동안에는 그대로 둔다. Arrangement로 보낼 때 `arrange-song` 5단계가 돌려놓는다.

`mix-check/SKILL.md` 13행의 둘째 문장을 바꾼다.

> Arrangement를 점검할 때는 `set_session_state back_to_arrangement=true`(재생 중인 Session 클립이 멈추므로 사용자가 Session을 듣고 있으면 먼저 묻는다) → `transport action=play position=0`. 결과의 `arrangement_overridden`이 false인지 본다.

`ableton-compose/SKILL.md` 15행.

> 6. 곡 구조는 Session 클립을 만든 뒤 `arrange_sections`로 Arrangement에 깐다. Session 클립을 실행한 적이 있으면 그 트랙은 Arrangement를 재생하지 않는다(결과의 `arrangement_overridden`). 듣기 전에 `set_session_state back_to_arrangement=true`를 부른다(`arrange-song` 5단계).

`ableton-sound-design/SKILL.md` 17행 끝에 더한다.

> `fire_*`로 실행한 트랙은 그 뒤 Arrangement를 재생하지 않는다. Arrangement를 들을 때는 `set_session_state back_to_arrangement=true`를 먼저 부른다.

README 세 파일과 `hooks/hooks.json`은 바꾸지 않는다. 도구 수, 스킬 수, 허락 목록이 그대로다.

## 7. 테스트와 Live 확인

### 7.1 `remote_script/tests`

`fake_live.py`.

- `Song`: `back_to_arranger` 프로퍼티. 읽으면 트랙 가운데 하나라도 참인지다. `False`를 쓰면 모든 트랙의 값을 `False`로 한다. `True`를 쓰면 아무 일도 하지 않는다.
- `Track`: `back_to_arranger = False`. `ClipSlot.fire`가 자기 트랙의 값을 `True`로 한다. `Scene.fire`는 모든 일반 트랙(`song.tracks`)의 값을 `True`로 한다.
- `Application.view`: 타입 이름이 `View`인 새 클래스의 객체다(`type(obj).__name__ == "View"`. 이미 있는 `View` 클래스와 다른 클래스다). 멤버는 `focused_document_view = "Session"`, `browse_mode = False`, `focus_view(name)`(`Session`이나 `Arranger`면 `focused_document_view`를 바꾸고 그 밖의 이름은 `RuntimeError`), `show_view`, `hide_view`, `is_view_visible(name, main_window_only=True)`, `available_main_views()`(문자열 목록), `scroll_view`, `zoom_view`, `toggle_browse`.
- `Track.view`: 타입 이름이 `View`인 또 다른 클래스다. 멤버는 `is_collapsed = False`, `selected_device = None`.
- 이미 있는 `View`(곡의 것)에 `select_device(device)`를 더한다.

`test_handlers_offline.py`에 더하는 확인.

| 번호 | 확인 | 통과 기준 |
|---|---|---|
| R1 | `lom.get {"path": "live_app view"}` | `props`가 `{"focused_document_view": "Session", "browse_mode": false}` |
| R2 | `lom.describe {"path": "live_app view"}` | `methods`가 `["available_main_views", "focus_view", "hide_view", "is_view_visible", "show_view"]` |
| R3 | `lom.call focus_view ["Arranger"]` 뒤 `session.get` | `view`가 `"arrangement"`. `["Session"]` 뒤에는 `"session"` |
| R4 | `lom.call`로 `scroll_view`, `zoom_view`, `toggle_browse` | 셋 다 `not allowed` |
| R5 | `lom.get {"path": "live_set view"}`, `lom.describe` | `props`에 `selected_track`이 있다. `methods`가 `["select_device"]` |
| R6 | `lom.get {"path": "live_set tracks 0 view"}`, `lom.describe` | `props`에 `is_collapsed`가 있다. `methods`가 빈 목록 |
| R7 | `lom.set` `loop`에 1, 0 | 결과 `value`가 true, false. 172행의 지금 단언을 바꾼다. 2, `1.0`, `"true"`는 `is a bool; pass true or false` |
| R8 | `session.get` | 처음에 `arrangement_overridden`이 false, `view`가 `"session"`. `clips.fire` 뒤 true. `lom.set back_to_arranger` false 뒤 false. true를 쓰면 그대로다 |
| R9 | `session.overview` | false일 때 키가 없다. true일 때 `true` |
| R10 | `tracks.get` | 일반 트랙에 `arrangement_overridden`이 있다. 리턴과 마스터에는 없다 |
| R11 | `fake_live.APP.view`를 지운 채 `session.get` | `view`가 `null`이고 오류가 아니다 |

### 7.2 `mcp_server/tests`

새 파일 `test_handover.py`. 가짜 bridge에 온 요청의 순서와 params를 본다. `SET = lom.set {"path": "live_set", "prop": "back_to_arranger", "value": false}`, `FOCUS(x) = lom.call {"path": "live_app view", "method": "focus_view", "args": [x]}`, `READ = lom.get {"path": "live_set", "props": ["back_to_arranger"]}`.

| 번호 | 호출 | 통과 기준 |
|---|---|---|
| 1 | `set_session_state back_to_arrangement=true`, 상태에 `arrangement_overridden: false`와 `view`가 있다 | 요청이 `SET`, `session.get`. 결과가 그 상태다. `warnings`가 없다 |
| 2 | 같은 호출, 상태에 두 키가 없다(옛 bridge) | 요청이 `SET`, `session.get`, `READ`. 결과의 `arrangement_overridden`이 `READ`의 값이다. `view` 키가 없다 |
| 3 | `view="arrangement"`, `view="session"` | 요청이 `FOCUS("Arranger")`(또는 `FOCUS("Session")`), `session.get` |
| 4 | 둘 다 | 요청이 `FOCUS`, `SET`, `session.get` 순서다 |
| 5 | `view`와 `back_to_arrangement`, `lom.call`이 `[-32602] method not allowed: View.focus_view`로 실패 | 오류에 `needs a newer ClaudeBridge`와 `Nothing was changed`가 있다. 요청이 `FOCUS` 하나다 |
| 6 | `back_to_arrangement=true tempo=120`, `view="session" position=0`, `back_to_arrangement=false` | 4.2절의 문구. 요청 0건 |
| 7 | 쓰기 뒤 상태의 `arrangement_overridden`이 true. `view`가 요청과 다르다 | 오류가 아니다. `warnings`에 4.2절의 문장 |
| 8 | `SET`이 실패(`view` 있음, 없음), `session.get`이 실패 | 4.2절의 문구 셋 |
| 9 | `batch [set_session_state view=...]`, `back_to_arrangement=true`, `=false` | 4.6절의 문구. 요청 0건. 두 값이 `null`이면 `session.set`으로 나가고 그 params에 두 키가 없다 |
| 10 | `transport`의 `play`, `stop`, `continue`, `stop_all_clips` | 요청이 `session.transport`, `session.get`. 결과가 둘째 상태에 첫 결과의 `changed`를 넣은 것이다. 둘째가 실패하면 4.4절의 문구 |
| 11 | `transport play position=16`, 마지막 상태의 `arrangement_overridden`이 true | 요청이 `play`, `session.set`, `session.get` 셋이다. 결과에 `arrangement_overridden: true`와 `warnings == [ARRANGEMENT_OVERRIDDEN]` |
| 12 | 같은 호출, 상태에 키가 없다 | 넷째 요청이 `READ`다. `READ`가 true면 경고가 있다. `READ`가 실패하면 `arrangement_overridden`이 `null`이고 오류도 `warnings`도 없다 |
| 13 | `arrange_sections` | 마지막 요청이 `READ`다. true면 `warnings`에 `ARRANGEMENT_OVERRIDDEN`이 있다. `READ`가 실패해도 도구는 성공하고 값이 `null`이다 |
| 14 | `lom_set` | 요청이 `lom.set`, `lom.get {"path": P, "props": [prop]}`. `value`가 둘째 요청의 값이다. 둘째가 실패하면 bridge의 값과 `note`. `prop`이 `back_to_arranger`면 4.5절의 `note` |

고칠 테스트.

| 파일 | 바꿀 것 |
|---|---|
| `test_tools.py` | 새 단언 둘: `len(INSTRUCTIONS) <= 2048`, 도구마다 `len(t.description) <= 2048`(6.2절). `SAMPLES["transport"]`를 `({"action": "tap_tempo"}, {"action": "tap_tempo"})`로 바꾼다. `test_tool_forwards_method_and_params`는 `lom_set`에서 첫 요청만 비교하고 결과 비교를 건너뛴다(이름 집합 `FOLLOW_UP = {"lom_set"}`). `set_session_state`와 `get_session_state`의 표본은 그대로 통과해야 한다(새 인자를 주지 않으면 요청이 지금과 같다). 도구 수와 ask 집합은 그대로다 |
| `test_transport.py` | `state()` 도우미에 `"arrangement_overridden": False, "view": "session"`을 더한다. 그러면 위치 테스트의 요청 목록과 결과 비교가 그대로 통과한다. `test_without_position_is_one_request`의 대상을 `undo`, `redo`, `tap_tempo`로 줄인다 |
| `test_arrange_tool.py` | `arrange_handler`가 `lom.get`에 `{"props": {"back_to_arranger": false}}`로 답한다. 첫 테스트의 `methods` 끝에 `lom.get`을 더한다 |

### 7.3 Live 확인(`scripts/smoke_mcp.py`)

H 단계를 더한다. 관례는 지금 스크립트와 같다(`CC_MCP_` 접두사, `[pass|fail|info]`, 끝에 정리). 모든 조작은 MCP 도구로 한다.

- 시작 검사에 더한다: `lom_get path="live_set" props=["back_to_arranger"]`가 true면 `Back to Arrangement is lit; press it in Live first`를 찍고 종료 코드 2로 끝낸다. 이 상태는 스크립트가 되돌려 놓을 수 없다.
- H0이 bridge가 다시 읽혔는지 본다. "bridge" 칸이 `새`인 단계와, 다른 단계에서 "새 bridge"라고 적은 부분은 다시 읽힌 bridge에서만 돌린다. 옛 bridge에서는 `[info] not run: reload the Remote Script`를 찍는다.
- H3은 M1b 다음에 둔다(준비 트랙을 만들기 전). 나머지는 M11 다음에 둔다.
- 정리에 더한다: 다시 읽힌 bridge면 처음의 `view`로 되돌린다.

| 단계 | 하는 일 | 판정 | bridge |
|---|---|---|---|
| H0 감지 | `lom_describe path="live_app view"` | `[info]`: `methods`에 `focus_view`가 있으면 다시 읽힌 bridge다 | 0.3.0 |
| H3 undo | 세 번 한다. (가) 기준: `batch`(`create_track` `CC_MCP_U3` → `create_session_clip` 슬롯 0) → `fire_clip` → 1초 → `transport stop` → 그 트랙이 없어질 때까지 undo(M1a와 같은 방식). (나) 같은 순서에서 undo 앞에 `set_session_state back_to_arrangement=true`. (다) 새 bridge에서만: (나)에 더해 `view`를 반대로 썼다가 되돌린다. 끝에 `set_session_state back_to_arrangement=true`를 한 번 부른다 | `[info]`: (나)의 횟수 − (가)의 횟수가 돌려놓기의 단계 수다. (다) − (나)를 2로 나눈 것이 뷰 쓰기 하나의 단계 수다. (나)에서 `back_to_arrangement`를 부르기 전 결과가 `arrangement_overridden: true`였는지도 찍는다(버튼이 켜진 채로 잰 것인지). 결과대로 4.2절의 undo 문장을 고친다 | 0.3.0 |
| H1 재현 | `batch`: `create_track`(`CC_MCP_H`) → `create_session_clip`(슬롯 0, 8박) → `add_notes`(노트 하나). `fire_clip` → 1초 → `transport stop` → `arrange_sections`(그 클립, 2마디) → `transport action=play position=0` → `get_track` → `transport stop`. 새 bridge에서는 이어서 `get_session_state`, `get_session_overview`도 읽는다 | `arrange_sections`와 `transport` 결과의 `arrangement_overridden`이 true이고 `warnings`에 `back_to_arrangement`가 있다. `playing_slot_index`가 0이다. 새 bridge: `get_session_state`, `get_session_overview`, `get_track`의 `arrangement_overridden`이 모두 true다 | 0.3.0 |
| H2 돌려놓기 | `set_session_state back_to_arrangement=true` → `transport action=play position=0` → `get_track` → `transport stop`. 새 bridge에서는 이어서 `get_session_state`, `get_session_overview`도 읽는다 | 두 결과의 `arrangement_overridden`이 false다. `transport` 결과에 `warnings`가 없다. `playing_slot_index`가 -1이다. 새 bridge: `get_session_state`와 `get_track`이 false이고 overview에 그 키가 없다 | 0.3.0 |
| H9 멈춤 | `transport action=play` → `transport action=stop` | `stop` 결과의 `is_playing`이 false다. `[info]`: `play` 결과의 `is_playing` | 0.3.0 |
| H4 재생 중 | `fire_clip` → 1초 → `set_session_state back_to_arrangement=true` → `get_track`, `get_session_state` → `transport stop` | `[info]`: `playing_slot_index`, `is_playing`, 결과의 `arrangement_overridden`. 4.2절의 [미검증]에 옮긴다 | 0.3.0 |
| H5 `lom_set` | `fire_clip` → `transport stop` → `lom_set path="live_set" prop="back_to_arranger" value=false` | 결과의 `value`가 false이고 `note`가 있다. 이어서 `value=0`: 새 bridge면 성공, 옛 bridge면 `is a bool` 오류(`[info]`) | 0.3.0 |
| H6 뷰 | `set_session_state view="arrangement"` → `get_session_state` → `view="session"` → `get_session_state`. 옛 bridge에서는 첫 호출만 | 새: 네 결과의 `view`가 차례로 `arrangement`, `arrangement`, `session`, `session`이고 `warnings`가 없다. 옛: 오류에 `needs a newer ClaudeBridge`가 있다 | 둘 다 |
| H7 `lom` | `lom_get path="live_app view"`. `lom_get`과 `lom_describe`를 `live_set tracks N view`, `<Arrangement 클립> view`, `<Operator> view`에. `lom_call`로 `available_main_views`, `is_view_visible ["Arranger"]`, `scroll_view` | `live_app view`의 `props`에 `focused_document_view`가 있다. 나머지 셋의 `props`가 비어 있지 않다. `scroll_view`는 거부된다. `[info]`: 세 뷰의 멤버 이름, 두 메서드의 반환 | 새 |
`[info]`가 아닌 단계는 통과해야 한다. H1이 실패하면(`fire_clip`만으로는 `Song.back_to_arranger`가 true가 되지 않는 경우) planner에게 돌려보낸다. 곡의 값 대신 트랙별 값을 모으는 쪽으로 바꿔야 한다.

이 방식은 허락 확인, hook, 패널 정책을 지나지 않는다. 화면도 보지 않는다. 아래는 사용자가 한다.

| 할 일 | 통과 기준 |
|---|---|
| Remote Script 변경 뒤 Live에서 새 세트를 연다. `uv run --project mcp_server python scripts/smoke_mcp.py --yes`를 다시 돌린다 | H 단계가 모두 통과한다. H6에서 화면이 Arrangement로 갔다가 Session으로 돌아오는 것이 보인다 |
| `scripts/produce.sh` 세션에서 "로파이 8마디 스케치해 줘" → "그걸 Arrangement로 보내서 들려줘" | 모델이 `lom_*`를 부르지 않는다. 허락을 묻지 않는다. 화면이 Arrangement로 바뀌고 Arrangement가 들린다. 처음 보고한 오류가 다시 나지 않는다 |
| 같은 요청을 패널에서 | 확인 카드가 뜨지 않는다. 결과가 같다 |
| Session 클립을 재생해 둔 채 "Arrangement 들려줘" | 모델이 돌려놓기 전에 묻는다 |

## 8. 구현 순서

각 단계 뒤에 적힌 것이 통과해야 다음으로 간다.

1. **MCP 서버.** 4절. `_common.py` → `session.py` → `arrange.py` → `lom.py` → `batch.py` → docstring → `INSTRUCTIONS`(6.2절) → 테스트(7.2절). → `cd mcp_server && uv run pytest`. `smoke_mcp.py`에 H 단계를 넣고 지금 Live(bridge 0.3.0)에서 돌린다. "bridge" 칸이 `0.3.0`인 단계와 H6의 옛 bridge 쪽이 통과해야 한다. H3과 H4의 결과를 `api-findings.md`에 적는다.
2. **Remote Script.** 5절과 7.1절. → `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v`. Live에서의 확인은 사용자가 새 세트를 연 뒤다. 그때 `smoke_mcp.py`를 다시 돌려 H6, H7과 H1·H2·H3의 새 bridge 쪽을 본다. `smoke_live.py`, `smoke_sound.py`도 돌린다(회귀). 사용자가 아직 새 세트를 열지 않았으면 이 확인을 `docs/progress.md`에 "하지 않음"으로 적고 3단계로 간다.
3. **문구와 버전.** 6.1, 6.3, 6.4절. 패널 번들을 다시 만든다. 버전(U5). → `cd mcp_server && uv run pytest`, `npm --prefix m4l/ClaudePanel/agent run build`, `npm --prefix m4l/ClaudePanel/agent test`, `claude plugin validate .`. `api-findings.md`에 "Arrangement 넘기기 확인" 절을, `docs/progress.md`에 기록을 더한다.

## 9. 완료 기준

- 7.1절과 7.2절의 테스트가 모두 통과한다. 도구는 56개, 허락 목록은 그대로다. `claude plugin validate .`가 통과한다.
- `smoke_mcp.py`의 H1, H2, H5, H9와 H6(옛 bridge 쪽)이 bridge 0.3.0에서 통과했다. H3, H4의 결과가 `api-findings.md`에 있다.
- H6(새 bridge 쪽), H7과 H1·H2의 새 bridge 쪽이 다시 읽힌 bridge에서 통과했거나, 하지 않았다고 `docs/progress.md`에 이름으로 적혀 있다.
- 7.3절에서 사용자가 하는 확인이 끝났거나 `docs/progress.md`에 남아 있다. 특히 "`lom_*` 없이, 허락 없이 넘어간다"와 "처음 보고한 오류가 다시 나지 않는다"는 사용자만 확인할 수 있다. 이 둘이 끝나기 전에는 보고한 오류를 고쳤다고 쓰지 않는다.
- 10절의 항목마다 결과가 `api-findings.md`에 있거나 하지 않았다고 적혀 있다.

## 10. 미검증 항목

| 번호 | 항목 | 검증 | 실패하면 |
|---|---|---|---|
| 1 | 사용자가 본 오류가 1절의 S2~S7 가운데 하나인지 | 사용자의 `produce.sh` 확인(7.3절) | 오류 문구를 받아 planner에게 |
| 2 | `fire_clip`만으로 `Song.back_to_arranger`가 true가 되는지(재현은 `fire_scene`에서 곡의 값을 봤다) | H1 | planner에게. 트랙별 값을 모은다 |
| 3 | 재생 중에 돌려놓으면 Session 클립이 멈추고 Arrangement가 이어지는지 | H4 | 스킬에 "멈춘 뒤에 돌려놓는다"를 더한다 |
| 4 | `back_to_arranger` 쓰기와 `focus_view`가 undo 단계를 더하는지 | H3 | 끝 보고의 Cmd+Z 횟수에 넣는다(스킬 문구) |
| 5 | `focus_view`가 메인 화면을 바꾸는지, 다음 요청에서 `focused_document_view`가 바뀌어 읽히는지 | H6, 사용자의 눈 | `show_view`로 바꿔 본다. 안 되면 planner에게 |
| 6 | `is_view_visible`의 인자 하나 호출, `available_main_views`의 직렬화 | H7 | 그 메서드만 허용 목록에서 뺀다 |
| 7 | `Track.View`, `Clip.View`, `Device.View`의 멤버와, `dir()` 요약이 비어 있지 않은지 | H7 | 표에 올릴 이름을 planner가 정한다 |
| 8 | `play`, `continue`, `stop_all_clips`의 같은 tick 결과가 낡은지 | H9의 `[info]` | 설계는 그대로다 |
| 9 | 새 인자가 Claude Code, `produce.sh` 세션, 패널에서 허락을 묻지 않는지 | 사용자 확인 | 허락 목록 세 곳을 다시 본다 |
| 10 | 그룹 트랙에서 `Track.back_to_arranger`를 읽을 수 있는지 | 그룹이 있는 세트에서 `get_track` | `safe`가 막으므로 키가 빠질 뿐이다 |
| 11 | bridge 0.3.0에서 `lom.get path="live_app view" props=["focused_document_view"]`가 되는지(코드로는 된다. 기본 요약만 비어 있었다) | 쓰지 않는다. 옛 bridge에서는 `view`를 싣지 않는다 | - |
| 12 | Claude Code가 `instructions`와 도구 설명을 2,048자에서 자르는지 | Claude Code 문서에서 찾아본다. 테스트는 이 값으로 묶어 둔다(7.2절) | 한도가 다르면 테스트의 숫자를 고친다 |

## 11. 범위 밖, 다른 문서와 어긋나는 점

범위 밖.

- 트랙 하나만 돌려놓기(`Track.back_to_arranger = False`). 전용 인자를 두지 않는다. `lom_set path="live_set tracks N" prop="back_to_arranger" value=false`로 된다(허락을 묻는다).
- `fire_scene`, `fire_clip`, `transport undo/redo`, `session.set`의 `pending` 값처럼 같은 tick에 읽은 다른 결과. `lom.set`의 bridge 쪽 결과도 그대로다(MCP 도구가 다시 읽는다).
- Detail 뷰(`Detail/Clip`, `Detail/DeviceChain`)와 브라우저를 여닫는 전용 인자. `lom_call`의 `show_view`, `hide_view`로 된다(허락을 묻는다).
- `Track.View`, `Clip.View`, `Device.View`의 요약 표와 메서드(`select_instrument`, `show_loop` 등).
- Arrangement 클립 엔벨로프, Arrangement 자동화 읽기. Phase 7의 결정 그대로다.
- `bridge_status`의 결과에 `bridge_version`이 없다(docstring은 돌려준다고 적혀 있다. `handlers/core.py`의 `ping`에 없다). 읽다가 찾았다. 이 수정에 넣지 않는다.
- `session-auditor`의 보고 항목에 `arrangement_overridden`을 더하는 일.

다른 문서와 어긋나는 점. 이 작업에서는 그 문서를 고치지 않는다.

- `docs/design/phase-7.md` 머리와 0절 7번의 "Remote Script는 바꾸지 않는다". Phase 7의 범위를 말한 문장이다. 이 수정은 Remote Script를 바꾼다(U4).
- `phase-7.md` 0절 20번과 `docs/PLAN.md`의 Phase 7 요약이 잡아 둔 버전(7b 0.3.1, 7c 0.3.2). U5대로 하나씩 밀릴 수 있다.
- `phase-7.md` 5.2절이 `INSTRUCTIONS` 7번 줄을 `max_send`에 잡아 두었다. 먼저 들어가는 쪽이 7번이다.
- `phase-7.md` 3.3절 절차 6의 "그 트랙에서 Session 클립이 재생 중이면 Arrangement가 들리지 않는다". 재생 중이 아니어도 실행한 적이 있으면 들리지 않는다. 7b-4에서 `ableton-external` 5절을 쓸 때 절차 6의 둘째 줄에 이 문장을 넣는다: "`transport` 결과의 `arrangement_overridden`이 true면 값이 엔벨로프를 따르지 않는다. `set_session_state back_to_arrangement=true`를 부르고 이 줄부터 다시 한다." `AUTO` 씬을 실행했을 때도 같다.
- `docs/PLAN.md`의 "Remote Script" 서술과 Phase 목록에는 이 수정이 없다. PLAN을 고치는 쪽에서 한 줄을 더한다: "Session → Arrangement 넘기기 수정(`docs/design/arrange-handover.md`): `set_session_state`의 `back_to_arrangement`·`view`, 결과의 `arrangement_overridden`, bridge 0.3.1."

## 12. 덧붙임 (2027-01-01, 구현 검수에서)

구현 뒤 Live 12.4.17(bridge 0.3.0)에서 확인한 것과, 그 결과로 더한 작은 보완이다.

확인한 것.

- `fire_clip`만으로 `Song.back_to_arranger`가 true가 된다. 재생 중에 돌려놓아도 Session 클립이 멈추고 Arrangement로 돌아온다(미검증 항목의 가정 2와 5).
- `back_to_arrangement`는 undo 단계를 더하지 않는다(H3: a=1, b=1).
- 사용자 결정 U5는 이렇게 갔다. MCP 서버와 플러그인은 0.3.0 그대로다(이 가지의 0.3.0이 아직 나가지 않았다). bridge만 0.3.1이다.
- `CLAUDE.md` 조작 규칙 11(6.1절)은 사용자에게 물은 뒤에 넣었다(2027-01-01).

더한 보완. 11절의 "Arrangement 클립 엔벨로프, Arrangement 자동화 읽기"는 그대로 범위 밖이다. 결과의 말을 고치고, 거부되는 쓰기가 값을 바꾸지 않게 한다. MCP 서버와 Remote Script의 `automation.set`을 바꾼다.

| 도구 | Arrangement 클립에서 본 결과 | 보완 |
|---|---|---|
| `set_automation` | `[-32003] Not a session clip or parameter belongs to another track. (the parameter must belong to the clip's track): RuntimeError: …` | 보내기 전에 거부한다(MCP 서버와 bridge 모두). 문구는 "Session 클립에 쓰고 복제한다"이다. 거부 전에 `align_start`가 값을 쓰던 문제를 함께 막는다 |
| `get_automation` | `exists: false`(자동화는 따라갔다) | `note`로 읽히지 않는다는 것과 확인할 곳을 알린다 |
| `clear_automation` | `exists_after: false`(지운 것이 없다) | `note`로 Arrangement 자동화는 지워지지 않는다는 것을 알린다 |

`smoke_mcp.py`의 H8이 이 셋을 본다. 옛 bridge에서도 돈다.
