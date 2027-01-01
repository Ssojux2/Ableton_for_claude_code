# Phase 7 상세 설계: 악기 문서, 외장 악기, Arrangement 자동화, Max 메시지

작성: fable-planner, 2026-12-31. 7b는 2027-01-01에 고쳤다. 구현: Opus 5.5(high). 기준: Live 12.4.7(7a), Live 12.4.17(7b probe), bridge 0.3.0(바꾸지 않는다), MCP 서버 0.2.0.
산출물: 스킬 `ableton-instruments`와 악기 문서 11개(7a), M4L 장치 `Claude MIDI`와 스킬 `ableton-external`(7b), M4L 장치 `Claude Hub`와 도구 `max_send`(7c).
목표: 모델이 악기마다 다른 파라미터 이름을 문서로 확인하고 쓴다. 하드웨어 신스에 CC·Program Change·Pitch Bend·Aftertouch를 바로 보내거나 타임라인에 그린다. Arrangement에 자동화를 놓는다. 사용자의 M4L 패치에 메시지를 보낸다.

처음에는 Live가 꺼진 상태에서 썼다. 7b의 절(3.1, 3.3, 3.4, 3.5)은 Live 12.4.17에서 `scripts/smoke_ext.py`를 두 차례 돌린 결과와 사용자 결정으로 고쳤다(2027-01-01). 같은 날 7b-2(3.5절의 MCP 변경)를 구현해 Live에서 확인했고, 그 결과(`docs/api-findings.md`의 "MCP 변경 확인" 절)로 3.3, 3.5, 6, 7, 8, 9절을 다시 맞췄다. Live에서 확인해야 하는 것은 [미검증]으로 적었고 9절에 모았다.

## 0. 핵심 결정

사용자가 정한 것(2026-12-31). 이 설계는 이것을 바꾸지 않는다.

1. 악기 문서는 Live 내장 악기와 VSTi/AU 플러그인부터 만든다. 첫 대상은 Operator, Wavetable, Drift, Analog, Meld, Electric, Collision, Tension, Sampler, Simpler, Serum 2다.
2. 매뉴얼은 사용자가 준 PDF와 제조사 공식 웹 문서를 쓴다. 레포는 공개이므로 원문을 옮기지 않고 요약한다. PDF는 레포에 넣지 않는다.
3. 스킬과 악기 문서는 전부 레포에 둔다. 플러그인 `ableton-cc`에 그대로 실린다.
4. 외장 악기는 즉시 전송과 타임라인 자동화를 둘 다 한다. MIDI 종류는 CC, Program Change, Bank Select, Pitch Bend, Aftertouch다. NRPN과 SysEx는 하지 않는다.
5. Arrangement 자동화는 엔벨로프를 쓴 Session 클립을 복제해서 놓는다. 자동화 녹음은 하지 않는다. 마스터·리턴 트랙은 대상이 아니다.
6. Max는 M4L 장치의 파라미터와 M4L 장치 안의 메시지까지다. 독립 Max 패치는 하지 않는다.
7. Remote Script는 바꾸지 않는다. 7a와 7b는 MCP 도구를 늘리지 않는다. 7c에서 `max_send` 하나를 더한다(56개 → 57개).

설계에서 정한 것.

8. 악기 문서는 `device_catalog guide="<이름>"`으로 읽는다. 프로젝트, 플러그인, 패널에서 방법이 같다(2.3절).
9. `guide`는 MCP 서버가 bridge 응답에 붙인다. `get_device`, `insert_device`, `load_browser_item`, `get_track` 결과와 `batch` 안의 같은 도구 결과에 붙는다. 붙이다 실패하면 `guide`만 빠지고 도구는 성공한다(2.4절).
10. Instrument Rack은 체인 안 장치를 `lom.get`으로 더 읽어 `chain_guides`를 붙인다. 최대 8번 읽는다. Drum Rack과 중첩 랙은 읽지 않는다(2.4절).
11. 플러그인은 `class_name`이 모두 같으므로 장치 이름으로 문서를 찾는다. 형식(AU, VST3)은 `catalog/plugins/<slug>.json`에 따로 적는다(2.5절).
12. 악기 문서는 20000자 이하다. 패널이 도구 결과를 30000자에서 자르기 때문이다.
13. `smoke_ext.py`는 두 번에 나눠 돌린다. 장치가 필요 없는 확인이 먼저고, `Claude MIDI`가 필요한 확인(`--midi`)은 장치를 만든 직후다(3.1절, 열린 문제 1).
14. `Claude MIDI`는 음수 범위를 쓰지 않는다. Program과 Bank는 토글(`Program On`, `Bank On`)로 켜고, CC 슬롯은 번호 0이 꺼짐이다(3.2절).
15. `Claude MIDI`의 MIDI 바이트는 `v8.codebox`의 JS가 메시지 하나를 리스트 하나로 만들어 `midiout`에 넣는다. `pgmout`, `ctlout`, `bendout`은 쓰지 않는다.
16. Bank와 Program은 20 ms 모아서 Bank MSB → Bank LSB → Program 순서로 한 번 보낸다.
17. 하드웨어 제어는 `Claude MIDI`만 있는 제어 트랙을 따로 두는 구성을 기본으로 한다. 자동화 클립이 노트 클립을 덮지 않는다(3.3절).
18. `Claude Hub`는 `forward` 앞에서 첫 요소 `send`를 세 군데(MCP 도구, `hub.js`, 패치의 `route send`)에서 막는다. `forward`는 `send <이름>`을 받으면 목적지를 바꾸기 때문이다(4.1절).
19. `max_send`의 문자열 요소는 허용 문자 목록으로 검사한다. `;`와 `,`만 막는 것보다 좁다(4.2절, 열린 문제 5).
20. 버전은 7a에서 0.3.0, 7b에서 0.3.1, 7c에서 0.3.2로 올린다. `docs/design/plugin.md` 12절 규칙(실리는 것이 바뀌면 올린다)을 따른 것이다.

사용자가 정한 것(2027-01-01, 7b probe 뒤).

21. `transport`의 `position`은 MCP 서버에서 고친다. `play` 다음에 위치를 쓴다(3.5절).
22. 자동화를 다시 켜는 일은 `lom_call` 대신 `set_automation`과 `set_device`의 `re_enable` 인자로 한다. 허락을 묻지 않는다(3.5절).
23. Arrangement 자동화는 놓은 직후에만 undo로 없앤다. 값을 묶는 것은 평평한 엔벨로프로 한다. 자동화 자체를 지우는 것은 사용자가 Live에서 한다. 범위를 옮기거나 줄여 다시 복제하지 않는다(3.3절).
24. `Claude MIDI`가 있는 트랙은 재생 확인을 기본으로 하지 않는다. 사용자가 원할 때만 한다(3.3절 절차 6).

결정 21과 22는 결정 7 안에 있다. 고치는 것은 MCP 서버의 기존 도구 셋이다. Remote Script는 바꾸지 않고 도구 수는 56개 그대로다. 허락 목록 세 곳도 바꾸지 않는다.

## 1. 파일 배치

```
.claude/skills/ableton-instruments/SKILL.md          신규 (2.1절)
.claude/skills/ableton-instruments/instruments/<slug>.md   신규 11개 (2.2절)
.claude/skills/ableton-external/SKILL.md             신규 (3.4절)
.claude/skills/ableton-sound-design/SKILL.md         변경: 24행, 45행, 66행 (5.4절)
catalog/plugins/serum-2.json                         신규 (2.5절)
catalog/browser_index.json                           다시 생성 (Claude MIDI, Claude Hub가 들어간다)
scripts/dump_plugin_catalog.py                       신규 (2.5절)
scripts/smoke_ext.py                                 신규 (3.1절)
scripts/smoke_mcp.py                                 신규: MCP 변경을 Live에서 확인한다 (6.3절)
scripts/install.sh                                   변경: M4L_DEVICES에 3줄 (3.2절, 4.1절)
mcp_server/src/ableton_cc/guides.py                  신규 (2.3절, 2.4절)
mcp_server/src/ableton_cc/hub_client.py              신규 (4.2절)
mcp_server/src/ableton_cc/tools/devices.py           변경: device_catalog의 guide 인자, guide 붙이기, set_device의 re_enable (3.5절)
mcp_server/src/ableton_cc/tools/browser.py           변경: load_browser_item에 guide 붙이기
mcp_server/src/ableton_cc/tools/tracks.py            변경: get_track에 guide 붙이기
mcp_server/src/ableton_cc/tools/batch.py             변경: 결과 루프에서 guide 붙이기, docstring 거부 목록, re_enable 뒤처리, 번호를 바꾸는 op 거부 (3.5절)
mcp_server/src/ableton_cc/tools/session.py           변경: transport의 position (3.5절)
mcp_server/src/ableton_cc/tools/automation.py        변경: set_automation의 re_enable (3.5절)
mcp_server/src/ableton_cc/tools/_common.py           변경: re_enable_automation 함수, ToolSpec에서 unbatchable_actions 삭제 (3.5절)
mcp_server/src/ableton_cc/tools/max.py               신규 (4.2절)
mcp_server/src/ableton_cc/tools/__init__.py          변경: transport를 batchable=False로 (3.5절), TOOLS에 max_send, register_all에 max
mcp_server/src/ableton_cc/server.py                  변경: INSTRUCTIONS (5.2절)
mcp_server/pyproject.toml, .claude-plugin/plugin.json   변경: 버전
mcp_server/tests/test_instrument_guides.py           신규 (2.6절)
mcp_server/tests/test_guides.py                      신규 (6.1절)
mcp_server/tests/test_hub_client.py                  신규 (6.1절)
mcp_server/tests/test_transport.py, test_reenable.py 신규 (6.1절)
mcp_server/tests/test_tools.py, test_http_mode.py, test_plugin.py   변경: 개수와 목록, transport 표본 (6.2절)
m4l/spec/claude_midi.py, m4l/ClaudeMIDI/params.json, m4l/ClaudeMIDI/js/midi.js, js/midi.test.js   신규 (3.2절)
m4l/spec/claude_hub.py, m4l/ClaudeHub/params.json, m4l/ClaudeHub/hub.js, hub.test.js              신규 (4.1절)
m4l/gen/extract_objects.py                           변경: NAMES에 midiin, midiout, forward (없는 것만)
m4l/tests/test_midi_build.py, m4l/tests/test_hub_build.py   신규 (6.1절)
m4l/ClaudePanel/agent/src/skills.ts, prompt.ts, test/tools.test.ts   변경: 스킬 2개 추가, prompt.ts의 규칙 5 (5.4절)
m4l/ClaudePanel/policy.json, .claude/settings.json, hooks/hooks.json   변경: max_send (4.3절)
CLAUDE.md, README.md, README.ko.md, README.ja.md      변경 (5절)
docs/ext-setup.md                                    신규: 설치, 라우팅, MIDI Monitor 확인, Hub 확인
docs/design/plugin.md                                변경: 스킬·도구 개수만 맞춘다
docs/api-findings.md, docs/progress.md               변경: probe 결과, 진행 기록
```

Remote Script(`remote_script/`)에는 변경이 없다. 그래서 Live를 다시 켤 필요가 없고 `bash scripts/install.sh`만 다시 돌린다.

단계별 개수.

| 시점 | MCP 도구 | `.claude/skills` 스킬 | README 스킬 수 | 패널 `SKILL_NAMES` | ask 목록 | 버전 |
|---|---|---|---|---|---|---|
| 지금 | 56 | 6 | 7 | 6 | 7 | 0.2.0 |
| 7a 뒤 | 56 | 7 | 8 | 7 | 7 | 0.3.0 |
| 7b 뒤 | 56 | 8 | 9 | 8 | 7 | 0.3.1 |
| 7c 뒤 | 57 | 8 | 9 | 8 | 8 | 0.3.2 |

## 2. 7a 악기 스킬

### 2.1 `ableton-instruments/SKILL.md`

frontmatter는 다른 스킬과 같다(`name`, `description`). 절은 다섯 개다.

1. `## 1. 규칙`: 악기 파라미터를 바꾸기 전에 그 악기의 문서를 읽는다. 문서는 `device_catalog guide="<문서>"`로 읽는다. 문서에 없는 이름은 `device_catalog device="..."`나 `get_device`에 나온 이름을 쓴다.
2. `## 2. 색인`: 아래 표.
3. `## 3. 공통 규칙`: 값 형식은 `ableton-sound-design` 2절을 따른다. 랙은 `chain_guides`의 `device` 경로에 쓴다. 랙 매크로는 문서에 없으므로 `get_device`에 나온 이름을 쓴다. 플러그인은 2.5절의 실행 규칙을 따른다.
4. `## 4. 문서 형식`: 2.2절의 요약.
5. `## 5. 악기 추가 절차`: 2.7절.

색인 표의 형식은 고정이다. MCP 서버와 테스트가 이 표를 읽는다.

```
| 키 | 종류 | 삽입 이름 | 문서 |
|---|---|---|---|
| `Operator` | live | `Operator` | `operator` |
| `InstrumentVector` | live | `Wavetable` | `wavetable` |
| `Drift` | live | `Drift` | `drift` |
| `UltraAnalog` | live | `Analog` | `analog` |
| `InstrumentMeld` | live | `Meld` | `meld` |
| `LoungeLizard` | live | `Electric` | `electric` |
| `Collision` | live | `Collision` | `collision` |
| `StringStudio` | live | `Tension` | `tension` |
| `MultiSampler` | live | `Sampler` | `sampler` |
| `OriginalSimpler` | live | `Simpler` | `simpler` |
| `Serum 2` | plugin | `Serum 2` | `serum-2` |
```

- `키`: 종류가 `live`면 `class_name`이다. `plugin`이면 브라우저에 나오는 플러그인 이름(`catalog/browser_index.json`의 `name`)이다.
- `종류`: `live`, `plugin`. 하드웨어 CC 표를 나중에 더할 때 `hardware`를 쓴다.
- `삽입 이름`: `insert_device`나 `load_browser_item`에 쓰는 이름이다.
- `문서`: `instruments/<문서>.md`의 파일 이름이다. `^[a-z0-9-]+$`.
- 행을 읽는 정규식: ``^\| `([^`]+)` \| (live|plugin|hardware) \| `([^`]+)` \| `([a-z0-9-]+)` \|$``.

### 2.2 `instruments/<slug>.md` 형식

제목과 절의 이름, 순서는 고정이다. 테스트가 확인한다.

```
# <삽입 이름>

## 식별
- 키: `Operator`
- 종류: live
- 버전: Live 12.4.7
- 출처: Ableton Live 12 Reference Manual, "Operator" 절, <URL 또는 PDF 쪽수>
- 확인한 날: 2026-12-31

## Configure에 올릴 파라미터        (종류가 plugin일 때만)
- `Filter 1 Cutoff`
- ...

## 신호 흐름
(한 문단. 소리가 어디서 만들어져 어디를 지나 나가는지.)

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 필터 컷오프 | `Filter Freq` | 0~1 (30 Hz~22 kHz) | 필터가 열리는 주파수 |
| 오실레이터 음정(거친 조정) | `A Coarse`, `B Coarse`, `C Coarse`, `D Coarse` | 0~48 | 기본음에 대한 배수 |
| 알고리즘 고르기 | `Algorithm` | 11개 항목 | 오실레이터 연결 방식 |
| 사용자 파형 그리기 | 없음 | - | 장치 화면에서 사용자가 그린다 |

## 헷갈리는 이름
- `Volume`은 장치 출력이고 `Osc-A Level`은 오실레이터 A의 세기다.

## 레시피
(이름 한 줄, 설명 한 줄, 그리고 set_device의 params 객체를 ```json 블록으로.)

## 한계
- (LOM에 없는 기능, 플러그인이면 Configure 한계.)
```

표를 쓰는 규칙.

- 파라미터 칸에는 LOM 이름을 백틱으로 싸서 쓴다. 이름은 `catalog/devices.json`(플러그인은 `catalog/plugins/<slug>.json`)의 `parameters[].name`과 글자, 대소문자, 공백까지 같다.
- 이름이 여러 개면 `` `A`, `B` ``처럼 쉼표와 공백으로 나눈다. `A~D Coarse` 같은 줄임은 쓰지 않는다. 테스트가 이름을 하나씩 대조하기 때문이다.
- LOM 파라미터가 없는 기능은 파라미터 칸에 `없음`만 쓴다. 뜻 칸에 사용자가 어떻게 하는지 적는다.
- 파라미터 칸을 읽는 정규식: ``^(없음|`[^`|]+`(, `[^`|]+`)*)$``.
- 범위·단위 칸은 카탈로그의 `min`, `max`, `samples`에서 가져온다. 항목형은 항목 수나 항목 이름을 쓴다.
- 매뉴얼에만 근거가 있고 Live에서 확인하지 않은 뜻은 뜻 칸 끝에 `[미검증]`을 붙인다. 이름에는 `[미검증]`을 붙이지 않는다. 이름은 언제나 카탈로그와 대조한다.
- 칸 안에 `|`를 쓰지 않는다.
- 레시피의 ```json 블록은 `set_device`의 `params` 객체 그대로다. 테스트가 키를 카탈로그와 대조하고, 값이 숫자면 `min`~`max` 안인지 본다.

### 2.3 문서를 읽는 길: `device_catalog`

`mcp_server/src/ableton_cc/guides.py`를 새로 만든다.

```python
MAX_GUIDE_CHARS = 20000
def skills_dir() -> Path          # ABLETON_CC_SKILLS_DIR 또는 Path(__file__).resolve().parents[3] / ".claude" / "skills"
def load_index() -> list[GuideRow]    # GuideRow(key, kind, name, slug). SKILL.md의 색인 표. mtime_ns와 size로 캐시
def guide_for(class_name, name=None, class_display_name=None) -> str | None
def read_guide(ref: str) -> dict      # 없는 이름이면 ValueError
def attach(ctx, tool: str, result: dict) -> dict   # 2.4절. 예외를 밖으로 내지 않는다
```

스킬 폴더를 찾는 방법은 `catalog.catalog_dir()`와 같다. 세 경우 모두 `parents[3]`이 레포 루트다.

| 경우 | `parents[3]` |
|---|---|
| 프로젝트(`.mcp.json`) | 레포 루트 |
| 플러그인 | 플러그인 캐시의 사본 루트(`api-findings.md` "플러그인 설치 확인") |
| 패널(`scripts/panel_server.sh`) | `ABLETON_CC_ROOT`의 레포 루트 |

패널의 번들에는 `SKILL.md`만 넣는다. 악기 문서는 패널에서도 `device_catalog`로 읽는다.

`device_catalog`의 서명과 반환.

```python
device_catalog(ctx, query: str | None = None, device: str | None = None, guide: str | None = None)
```

| 호출 | 반환 |
|---|---|
| `guide="operator"` | `{"guide": "operator", "key": "Operator", "kind": "live", "name": "Operator", "chars": 8123, "text": "<문서 본문>"}` |
| `device="Operator"` | 지금 반환에 `"guide": "operator"`가 더해진다(문서가 있을 때만) |
| 인자 없음 또는 `query` | 지금 반환에 `"guides": ["analog", "operator", ...]`가 더해진다. `devices`의 항목에도 `guide`가 붙는다 |

- `guide` 값은 문서 이름, 키, 삽입 이름 중 하나다. 대소문자를 가리지 않는다.
- 없는 이름이면 `ToolError("no guide '<값>'; available: analog, collision, ...")`.
- `guide`를 `query`나 `device`와 함께 주면 `ToolError("give one of query, device, guide")`.
- docstring에 한 줄을 더한다: `guide="<name>" returns the instrument guide (which parameter does what, look-alike names, recipes); read it before changing that instrument's parameters.`

### 2.4 `guide`를 붙이는 규칙

`guide_for`의 순서.

1. `class_name`이 `PluginDevice`나 `AuPluginDevice`가 아니면 종류 `live` 행에서 키가 `class_name`과 같은 것을 찾는다.
2. 플러그인이면 종류 `plugin` 행에서 키가 `class_display_name` 또는 `name`과 같은 것을 찾는다(앞뒤 공백을 떼고 대소문자를 가리지 않는다). [미검증] 두 값 중 어느 쪽에 플러그인 이름이 오는지, 프리셋을 싣거나 사용자가 이름을 바꾸면 달라지는지. 검증: 7a의 Serum 2 확인(6.3절). 둘 다 달라지면 `guide`가 붙지 않는다. 이때는 스킬의 색인으로 찾는다.
3. 없으면 `None`.

붙는 자리.

| 도구 | 자리 |
|---|---|
| `get_device`, `insert_device` | 결과(장치 요약)의 최상위 `guide` |
| `load_browser_item` | `loaded` 안의 `guide`(`loaded`가 null이면 붙이지 않는다) |
| `get_track` | `devices[i].guide` |
| `batch` | `results[i].result`에 위와 같은 규칙. `item["tool"]`을 붙이는 같은 루프에서 `ok`인 항목만 |

랙.

- 장치 요약의 `class_name`이 `InstrumentGroupDevice`이고 `chains`가 있을 때만 한다. `DrumGroupDevice`, 오디오 이펙트 랙, MIDI 이펙트 랙은 하지 않는다.
- 앞에서 4개 체인까지, 체인마다 앞에서 2개 장치까지 본다. 요청은 `forward(ctx, "lom.get", {"path": "<체인 path> devices <j>", "props": ["class_name", "name", "class_display_name"]})`다. 체인에서 문서가 있는 장치를 찾으면 그 체인은 멈춘다. 모두 합쳐 8번을 넘지 않는다.
- 찾은 것을 `chain_guides: [{"device": "<장치 path>", "name": "<장치 이름>", "guide": "<문서>"}]`로 붙인다. 하나도 없으면 키를 넣지 않는다.
- 랙 안의 랙은 내려가지 않는다. `get_track`에서는 랙을 더 읽지 않는다.
- `chains`에는 장치 이름만 있고 `class_name`이 없어서 더 읽는 것이다(`handlers/common.py`의 `_compact_chain`). 읽기 요청이므로 undo 단계가 생기지 않는다.

안전.

- `attach`는 어떤 예외도 밖으로 내지 않는다. 실패하면 결과를 그대로 돌려준다. 장치가 이미 실린 뒤라서, 여기서 오류를 내면 모델이 다시 실어 장치가 두 개가 된다.
- 이 도구들을 `composite`로 바꾸지 않는다. `batch`의 `build_ops`가 `composite`를 작곡 도구로 다루기 때문이다. `call(...)` 뒤에 `attach`를 부르는 것으로 끝낸다.
- 색인이나 문서 파일이 없으면 `guide`가 붙지 않을 뿐이다. 서버 시작은 막지 않는다.

### 2.5 플러그인

`catalog/plugins/<slug>.json`.

```json
{
  "plugin": "Serum 2",
  "slug": "serum-2",
  "vendor": "Xfer Records",
  "plugin_version": "<사용자가 알려 준 값>",
  "live_version": "12.4.7",
  "generated_at": "2026-12-31T00:00:00Z",
  "formats": {
    "au":   {"class_name": "AuPluginDevice", "class_display_name": "...", "name": "...", "uri": "query:Plugins#AUv2:Xfer%20Records:Serum%202", "parameters": [ ... ]},
    "vst3": {"class_name": "PluginDevice", "class_display_name": "...", "name": "...", "uri": "query:Plugins#VST3:Xfer%20Records:Serum%202", "parameters": [ ... ]}
  }
}
```

- `parameters`의 항목은 `catalog/devices.json`과 같다(`devices.dump`의 반환).
- 형식은 실을 때의 `load_browser_item` 인자에서 안다(`path[0]`이 `AUv2`나 `VST3`). LOM에서는 `AuPluginDevice`면 AU다. [미검증] VST3의 `class_name`이 `PluginDevice`인지. 검증: 6.3절. 다르면 `guides.py`의 플러그인 클래스 목록에 더한다.
- 만드는 방법: `uv run --python 3.11 scripts/dump_plugin_catalog.py --device "<장치 path>" --slug serum-2 --format au --vendor "Xfer Records" --plugin-version "<값>"`. 이미 실려 있고 Configure가 끝난 장치에 `devices.dump {device, samples: 5}`를 보낸다. 파일이 있으면 그 형식 항목만 바꾼다. 형식과 틀은 `scripts/dump_device_catalog.py`를 따른다.
- 형식을 하나만 덤프했으면 `formats`에 하나만 있다. 문서의 `## 한계`에 확인한 형식을 적는다.

문서와 실행 규칙.

- 플러그인 문서에는 `## Configure에 올릴 파라미터`가 있다. 기능 표의 이름은 모두 이 목록 안에 있다.
- 모델은 쓰기 전에 `get_device`의 이름과 이 목록을 비교한다. 목록에 있는데 `get_device`에 없는 이름이 하나라도 있으면 쓰지 않고, 빠진 이름을 알려 주며 사용자에게 Configure를 부탁한다.
- [미검증] Configure 목록이 장치 인스턴스마다 따로인지, 기본 설정이나 `.adg`로 유지되는지. 검증: 6.3절. 결과에 따라 스킬 3절에 "한 번 올린 목록을 유지하는 방법"을 한 문단으로 적는다. 유지할 방법이 없으면 "인스턴스마다 사용자가 올린다"라고 적는다.

### 2.6 `mcp_server/tests/test_instrument_guides.py`

| 확인 | 통과 기준 |
|---|---|
| 색인과 파일 | 색인의 문서 이름 집합 = `instruments/*.md`의 파일 이름 집합. 키와 문서 이름에 중복이 없다 |
| 절 | 제목 한 줄, 2.2절의 절이 그 순서로 있다. `plugin`만 Configure 절이 있다 |
| 식별 | `키`, `종류`, `버전`, `출처`, `확인한 날`이 있다. `키`와 `종류`가 색인과 같다 |
| 표 형식 | 기능 표의 모든 행이 4칸이다. 파라미터 칸이 2.2절의 정규식에 맞는다 |
| 이름(live) | 키가 `catalog/devices.json`의 `class_name`에 있다. 표의 모든 이름이 그 장치의 파라미터에 있다 |
| 이름(plugin) | `catalog/plugins/<slug>.json`이 있고 `formats`가 비어 있지 않다. Configure 목록과 표의 모든 이름이 덤프한 모든 형식에 있다. 표의 이름 ⊆ Configure 목록 |
| 레시피 | ```json 블록이 객체로 읽힌다. 키가 파라미터에 있다. 숫자 값이 `min`~`max` 안이다 |
| 크기 | 문서마다 `MAX_GUIDE_CHARS` 이하 |
| PDF | `.claude/skills/`와 `catalog/` 아래에 `.pdf`가 없다 |

### 2.7 문서를 쓰는 절차와 출처 규칙

1. `device_catalog device="<삽입 이름>"`으로 파라미터 이름, 범위, 항목을 본다. 플러그인은 사용자가 Configure를 끝낸 뒤 `dump_plugin_catalog.py`로 덤프한다.
2. 매뉴얼에서 그 악기의 장을 읽는다. 공식 웹 문서는 `WebFetch`로 읽고, PDF는 사용자가 알려 준 레포 밖 경로에서 읽는다.
3. 매뉴얼의 기능 이름을 LOM 이름에 잇는다. 이름이 비슷한 것끼리 무엇이 다른지 `## 헷갈리는 이름`에 적는다.
4. 표와 레시피를 쓰고 `cd mcp_server && uv run pytest tests/test_instrument_guides.py`를 돌린다.
5. 색인에 행을 더한다.

출처 규칙.

- 매뉴얼의 문장을 옮기지 않는다. 자기 말로 요약한다. 표와 그림도 옮기지 않는다.
- `출처`에는 매뉴얼 이름, 장이나 절의 이름, 그리고 웹 주소나 PDF의 쪽수를 적는다. PDF 파일의 경로는 적지 않는다.
- 파라미터 이름과 범위는 카탈로그(LOM)에서 온 사실이므로 그대로 쓴다.
- 매뉴얼에 없어서 이름으로 짐작한 뜻은 `[미검증]`을 붙인다.

형식을 먼저 굳힌다. `SKILL.md`와 `instruments/operator.md`만 쓰고 테스트를 통과시킨 뒤 사용자에게 보여 준다. 사용자가 형식을 승인한 다음에 나머지 10개를 쓴다.

## 3. 7b 외장 악기와 Arrangement 자동화

### 3.1 `scripts/smoke_ext.py`

틀은 `scripts/smoke_sound.py`와 같다(PEP 723 머리, `BridgeClient`, `check`/`info`, `[pass|fail|info]`). `PREFIX = "CC_EXT_"`. 빈 세트에서 돌리고, 만든 트랙은 끝에 지운다. 아래 요청은 MCP 도구 이름으로 적었다. 스크립트는 `TOOLS[도구].method`의 bridge 메서드를 부른다. 결과는 `docs/api-findings.md`의 "Phase 7 확인" 절에 옮긴다.

기본 실행(장치가 필요 없다).

| 단계 | 요청 | 통과 기준 | 실패하면 |
|---|---|---|---|
| A1 준비 | `batch`: `create_track midi` → `insert_device Operator` → `create_session_clip slot=0 length_beats=8` → `set_automation device=$1.path param="Volume" mode="linear" points=[0: min, 7.75: max]` → `duplicate_clip_to_arrangement clip=$2.path start_beats=16` | 모든 op가 `ok` | 오류를 적고 planner에게 |
| A2 Arrangement 재생 | `set_session_state tempo=60`(8박이 8초가 된다. 루프가 켜져 있으면 끈다) → `transport stop` → `transport play` → `set_session_state position=16.0` → 위치가 16~18박인지 읽는다 → 2초 간격으로 3번 `get_device names=["Volume"]`과 위치 → `transport stop`. 아래 단계의 "재생"은 모두 이 순서다 | 값이 세 번 모두 커진다. `automation_state`가 세 번 모두 1. 위치가 범위 밖이면 재지 않고 실패로 적는다 | 7b-B를 하지 않는다. `ableton-sound-design` 66행을 "따라가지 않는다"로 고친다. planner에게 |
| A3 엔벨로프 목록 | Session 클립과 Arrangement 사본에 `lom_describe`, `lom_children prop="automation_envelopes"`, `lom_get props=["has_envelopes"]` | `[info]`: 반환을 적는다. A2가 통과했으면 사본의 `has_envelopes`가 거짓이어도 실패가 아니다(12.4.17에서 거짓이다). A2가 실패했을 때만 참인지 검사한다 | 설계는 그대로 |
| A4 덮어쓰기와 복구 | 재생 중에 `set_device {"Volume": 중간값}` → `automation_state` 읽기 → `lom_call`로 그 파라미터의 `re_enable_automation` → 다시 읽기. `Song.re_enable_automation`도 한 번 | 쓴 뒤 상태를 `[info]`로 적는다(2로 예상). 복구 뒤 1이고 값이 다시 움직인다 | 복구가 안 되면 스킬에 "사용자가 Re-Enable Automation 버튼을 누른다"라고 적는다 |
| A4b 다시 복제 | Session 클립의 엔벨로프를 내려가게 다시 쓴다(`set_automation`) → 상태 읽기 → 같은 자리에 다시 복제 → 재생. 상태가 2이면 그 파라미터의 `re_enable_automation`을 부르고 다시 재생 | 값이 세 번 모두 작아진다. `automation_state`가 1 | 자동화를 고치는 길이 없다. planner에게 |
| A4c 사본 지우기 | 16박의 Arrangement 클립을 `delete_clip` → 재생 | `[info]`: 클립 없이도 값이 움직이는지 | 3.3절 절차 8의 문구를 결과대로 고른다 |
| A4d 범위 줄이기 | `batch`: 4박 Session 클립 → 올라가는 엔벨로프 → 16박에 복제. 재생하며 16~20박에서 2번, 20~24박에서 2번 읽는다 | `[info]`: 20~24박이 옛 자동화대로 움직이는지 | 3.3절의 "범위를 줄이지 않는다"를 결과대로 고른다 |
| A4e 평평한 엔벨로프 | `batch`: 두 포인트가 norm 0.5인 엔벨로프 → 같은 자리에 복제 → 재생 | `[info]`: 값이 0.5에 멈추는지, `automation_state` | 3.3절 절차 8의 "값을 묶기"를 뺀다 |
| A4f undo | 새 트랙에서 `batch`(Session 클립 → 엔벨로프 → 복제) → `transport undo` → 클립과 상태 읽기 → 재생. 이어서 `batch`(놓기) → `batch`(고치기) → `re_enable_automation` → `transport undo` → 재생. undo 앞에는 다른 쓰기를 넣지 않는다 | `[info]`: undo 한 번이 자동화까지 되돌리는지, `re_enable_automation`이 단계를 따로 만드는지 | 3.3절 절차 8과 9의 문구를 결과대로 고른다 |
| A5 클립 덮기 | `create_arrangement_clip`(32~40박)에 `add_notes` → 엔벨로프만 든 Session 클립을 `start_beats=32`로 복제 → `lom_children prop="arrangement_clips"`와 `get_notes` | `[info]`: 노트 클립이 남는지, 바뀌는지 | 3.3절의 "노트가 있는 트랙" 문구를 결과대로 고른다 |
| A6 `CC Control` | MIDI 트랙에 `insert_device "CC Control"` → `get_device` | `[info]`: 파라미터 이름 목록 | 대안 경로의 자료일 뿐이다. 설계는 그대로 |
| A7 출력 라우팅 | `get_track_routing` → `output.types` → 외부 포트가 있으면 `set_track_routing output_type=<포트> output_channel="Ch. 2"` → 다시 읽기 → 원래대로 | 다시 읽은 값이 쓴 값과 같다. 외부 포트가 없으면 `[info]` | 포트가 안 보이면 사용자가 Live 환경설정에서 그 포트의 Track 출력을 켠다. 그래도 안 되면 planner에게 |
| A8 `External Instrument` | `insert_device "External Instrument"` → `get_device`, `lom_describe` | `[info]`: MIDI To, Audio From에 해당하는 프로퍼티나 파라미터가 있는지(없다고 예상) | 없으면 스킬에 "사용자가 장치에서 고른다"라고 적는다. 있으면 planner에게 알린다 |
| A10 `Song.start_time` | 멈춘 채 위치를 쓰고 `start_time`을 읽는다 → `lom_set`으로 `start_time`을 8.0으로 → `transport play` 뒤 위치 → `transport play position=20` 뒤 위치 → `start_time`을 되돌린다 | `[info]`: 재생이 어디서 시작하는지. `start_time`이 처음 값으로 돌아왔는지는 검사한다 | 3.5절의 `transport` 설계를 결과대로 고른다 |
| A9 오디오 클립 엔벨로프 (`--audio`) | 사용자가 오디오 트랙 `CC_EXT_Audio`의 슬롯 0에 `~/.config/ableton-cc/probe/silence_8beats.wav`(스크립트가 만든다)를 끌어다 놓은 뒤 실행. `set_automation`으로 트랙 볼륨 엔벨로프 → `duplicate_clip_to_arrangement` → A2와 같은 읽기 | 값이 움직이고 `automation_state`가 1 | 오디오 트랙에는 Arrangement 자동화를 하지 않는다고 스킬에 적는다 |

표는 스크립트의 순서와 같다. 스크립트는 맨 앞에 A0(bridge가 0.3.x이고 undo 방식이 `deferred_end`인지)을 검사한다. A7은 출력 목록에 외부 포트가 없으면 `[info]`로 끝난다. 12.4.17의 두 차례 실행이 그랬다. A9와 `--midi`는 아직 돌리지 않았다. 결과는 `docs/api-findings.md`의 "Phase 7 확인" 절에 있다.

A9는 사용자가 클립을 놓아야 한다. 지금 메서드로는 Session 오디오 클립을 만들 수 없기 때문이다(`clips.create_session`은 오디오 트랙을 거부하고, `CALL_ALLOWLIST`에 `ClipSlot.create_audio_clip`이 없다). 열린 문제 2를 본다.

`--midi` 실행(`Claude MIDI`를 만들고 설치하고 `scripts/build_browser_index.py`를 돌린 뒤).

| 단계 | 요청 | 통과 기준 | 실패하면 |
|---|---|---|---|
| B1 싣기 | `catalog/browser_index.json`에서 `Claude MIDI`를 찾아 MIDI 트랙에 `load_browser_item` | `loaded.class_name`이 `MxDeviceMidiEffect`[미검증 이름]이고, 파라미터 이름 집합이 `params.json`의 이름에 `Device On`을 더한 것과 같다 | 생성한 MIDI 이펙트가 안 열린다. 대안(CC·Pitch Bend·Pressure는 `CC Control`, Program Change는 Remote Script의 `send_midi`)은 Remote Script를 바꾸므로 planner에게. `CC Control`에는 CC 번호를 고르는 파라미터가 없다(A6). 이 대안에서는 Custom 슬롯의 번호를 사용자가 장치에서 고른다 |
| B2 쓰기 | `set_device {"CC 1 Num": 74, "CC 1": 64}` → 다시 읽기. `{"CC 1": 63.6}`도 써 본다 | 74와 64가 그대로 읽힌다. 63.6을 쓴 결과와 `quantized` 값은 `[info]` | 이름이 안 맞으면 `params.json`의 이름을 고친다 |
| B3 엔벨로프 | 8박 클립에 `CC 1` 0 → 127 엔벨로프 → `fire_clip` → 템포 60에서 2초 간격으로 3번 읽기 → `transport stop`. 같은 클립을 Arrangement에 복제해 A2처럼 한 번 더 | 값이 커진다. `automation_state`가 1 | M4L 파라미터에는 엔벨로프가 안 먹는다. 타임라인 제어를 `CC Control`로 옮길지 planner에게 |
| B4 쓰는 순간 | 재생을 멈춘 채 `set_automation` 첫 포인트를 100으로 → `get_device` | `CC 1`이 100 | 3.3절의 "쓰는 순간 전송" 문구를 뺀다 |
| B5 다시 보내기 | `set_device {"Resend": 1}` → `{"Resend": 0}` | 두 번 모두 쓴 값이 읽힌다 | - |

스크립트는 파라미터 값까지만 본다. MIDI가 실제로 나가는지는 사용자가 본다(6.3절). LOM으로는 장치가 내보낸 MIDI를 읽을 수 없다.

### 3.2 `Claude MIDI`

MIDI 이펙트다(`DEVICE = {"name": "Claude MIDI", "dir": "ClaudeMIDI", "type": "midi_effect", "width": 930}`). 설치 줄은 `"ClaudeMIDI/Claude MIDI.amxd|MIDI Effects/Max MIDI Effect"`다. 포트와 채널은 트랙의 출력 라우팅이 정한다(`set_track_routing`). 장치는 채널 1로만 만든다.

파라미터(`m4l/ClaudeMIDI/params.json`, 41개).

| 이름 | 종류 | 범위 | 기본값 | 뜻 |
|---|---|---|---|---|
| `Program` | int | 0~127 | 0 | Program Change 번호. 선에 나가는 값 그대로다 |
| `Program On` | toggle | off, on | off | off면 Program과 Bank를 보내지 않는다 |
| `Bank MSB` | int | 0~127 | 0 | CC 0 값 |
| `Bank LSB` | int | 0~127 | 0 | CC 32 값 |
| `Bank On` | toggle | off, on | off | on이면 Program 앞에 Bank MSB와 LSB를 보낸다 |
| `Pitch Bend` | float | −1.0~1.0 | 0.0 | 0이 가운데다 |
| `Pressure` | int | 0~127 | 0 | Channel Pressure |
| `CC 1 Num` ~ `CC 16 Num` | int | 0~127 | 0 | 슬롯의 CC 번호. 0이면 슬롯이 꺼진다 |
| `CC 1` ~ `CC 16` | int | 0~127 | 0 | 슬롯의 값 |
| `Resend` | toggle | off, on | off | 값이 바뀔 때마다(어느 쪽으로든) 전부 다시 보낸다 |
| `Send On Load` | toggle | off, on | on | on이면 세트를 열 때 전부 보낸다 |

- 번호를 0으로 채우지 않는다(`CC 1`, `CC 10`). `set_device`의 이름 맞추기는 정확히 같은 이름이 먼저라서 `CC 1`과 `CC 10`이 섞이지 않는다.
- CC 0은 Bank Select이므로 슬롯에서 쓰지 않는다. 그래서 0을 "꺼짐"으로 쓴다.
- Program 번호는 0부터다. 신스 화면이 1부터 세면 1을 뺀다. 스킬에 적는다.
- 음수 범위를 쓰지 않은 까닭: `live.numbox`의 int 형이 음수를 받는지 확인하지 못했다. Pitch Bend만 float 형으로 음수를 쓴다.

패치 구성(`m4l/spec/claude_midi.py`).

```
midiin ─────────────────────────────────────────→ midiout          (노트 통과)
live.thisdevice → delay 1000 → t b b → (1) 저장 상자 전부 bang  (2) [init( → v8
live.* 상자 ─┬→ [i]/[f] 저장 ─┐
             └────────────────┴→ prepend <선택자> → v8.codebox(midi.js)
v8 outlet 0 (바이트 리스트) ────────────────────→ midiout          (두 번째 midiout)
v8 outlet 1 (bang) → delay 20 → [flush( → v8
```

- 파라미터 줄은 `av_common.param_rows`로 만든다(`per_column=7`, 6열). 상자와 저장 상자가 둘 다 `prepend`로 간다. 초기화는 저장 상자를 bang 한다. 파라미터 상자로 들어가는 선은 없다(`test_build.py`가 확인한다).
- 선택자: `program`, `program_on`, `bank_msb`, `bank_lsb`, `bank_on`, `bend`, `pressure`, `cc_num <n>`, `cc <n>`, `resend`, `send_on_load`.
- `t b b`의 오른쪽이 먼저 나간다. 저장 상자를 먼저 bang 하고 `init`을 나중에 보낸다.
- `Resend`를 패치가 되돌리지 않는다. 그래서 "값이 바뀌면 보낸다"로 정했다.

`m4l/ClaudeMIDI/js/midi.js`(ES5, `inlets = 1; outlets = 2;`, `require(` 없음, node 테스트에서 불러올 수 있게 `window.js`와 같은 방식으로 내보낸다).

- `init` 전에는 값을 기억만 한다. outlet 0과 outlet 1 어느 쪽으로도 아무것도 내지 않는다. 세트를 열 때 `live.*` 상자가 값을 내는 순서를 알 수 없기 때문이다.
- `init`: 준비 상태가 된다. 밀린 Program 변경 표시를 지운다. `Send On Load`가 on이면 "전부 보내기"를 한다. off면 아무것도 보내지 않는다.
- 전부 보내기의 순서: Bank MSB, Bank LSB, Program(`Program On`이 on일 때. Bank는 `Bank On`도 on일 때) → 켜진 CC 슬롯 1~16 → Pitch Bend → Pressure.
- `cc <n> <v>`: 반올림하고 0~127로 자른다. 슬롯 번호가 0이 아니고 마지막에 보낸 값과 다르면 `[176, num, v]`를 낸다. 엔벨로프가 같은 정수를 여러 번 내도 한 번만 나간다.
- `cc_num <n> <v>`: 기억만 한다. 번호를 바꾸는 것만으로는 보내지 않는다. 그 슬롯의 "마지막에 보낸 값"을 지운다. 새 번호로 같은 값을 쓸 때도 나가야 하기 때문이다.
- `bend <v>`: −1~1로 자른다. `x = v >= 0 ? 8192 + round(v * 8191) : 8192 + round(v * 8192)`. `[224, x & 127, x >> 7]`. 0이면 `[224, 0, 64]`, 1이면 `[224, 127, 127]`, −1이면 `[224, 0, 0]`. 마지막에 보낸 `x`와 같으면 보내지 않는다.
- `pressure <v>`: `[208, v]`.
- `program`, `bank_msb`, `bank_lsb`, `program_on`: 값을 기억한다. 준비 상태일 때만 "변경 있음"을 표시하고 outlet 1로 bang을 낸다. `delay 20`이 다시 시작되므로 20 ms 안의 변경이 하나로 모인다.
- `flush`: "변경 있음"이 없으면 아무것도 하지 않는다. 있으면 표시를 지우고, `Program On`이 on일 때 `[176, 0, msb]`, `[176, 32, lsb]`(`Bank On`이 on일 때만), `[192, program]`을 이 순서로 낸다. 전부 보내기도 이 표시를 지운다. 그래서 세트를 열 때 Program이 두 번 나가지 않는다.
- `bank_on`, `send_on_load`: 기억만 한다.
- `resend <v>`: 준비 상태이고 값이 앞의 값과 다르면 전부 보내기를 한다.

같은 값을 다시 보내려면(신스를 껐다 켰을 때) `Resend`를 지금과 반대 값으로 쓴다. `set_device {"Program": 5}`를 같은 값으로 다시 써도 `live.*` 상자가 값을 내지 않을 수 있기 때문이다.

[미검증]

- `midiout` 두 개가 한 장치에서 함께 나가는지. 검증: 6.3절(MIDI Monitor에 노트와 CC가 모두 보인다). 실패하면 `midiin → midiout` 통과를 빼고 제어 트랙 구성(3.3절)만 쓴다.
- `midiout`이 리스트 하나를 MIDI 메시지 하나로 내는지(Max 참조 문서에는 그렇게 적혀 있다). 검증: 6.3절. 실패하면 planner에게.
- 트랙 출력 채널이 장치가 낸 채널 1을 바꿔 주는지. 검증: 6.3절(`output_channel="Ch. 2"`일 때 하드웨어나 외부 모니터에서 채널 2).
- 세트를 열 때 저장된 값이 `init` 전에 저장 상자에 들어오는지. 검증: 6.3절(값을 넣고 세트를 저장하고 다시 연다).
- `live.numbox` int 형에 소수를 쓰면 어떻게 읽히는지(B2). JS가 반올림하므로 동작은 같다.

AV에서 배운 것을 그대로 지킨다. `live.toggle`에 bang을 넣지 않는다. shortname과 longname이 같다(생성기가 한다). 생성한 `.amxd`를 Max에서 저장하지 않는다. `install.sh`는 `.amxd`를 복사한다. 새 오브젝트(`midiin`, `midiout`)는 `extract_objects.py`의 `NAMES`에 넣고 `objects.json`을 다시 만든다. `trigger`에는 `a` 형이 없다.

### 3.3 트랙 구성과 Arrangement 자동화 절차

7b probe 두 차례의 결과와 사용자 결정 21~24로 고쳤다(2027-01-01, Live 12.4.17). 근거는 `docs/api-findings.md`의 "Phase 7 확인" 절이다. 괄호 안의 A2, A4b 같은 표시는 그 절의 단계다. M2, M5 같은 표시는 같은 문서의 "MCP 변경 확인" 절과 이 설계 6.3절의 단계다. 재지 않은 것은 [미검증]으로 적었다. `re_enable` 인자와 `transport`의 `position`은 3.5절의 MCP 변경이 들어간 모양이다. 이 변경은 구현됐고 Live에서 확인했다.

트랙 구성.

- **제어 트랙(기본):** `Claude MIDI`만 있는 MIDI 트랙을 따로 만든다. 노트 트랙과 같은 포트, 같은 채널로 출력을 보낸다. 자동화 클립은 제어 트랙에만 놓는다.
- **같은 트랙:** 노트가 있는 트랙의 맨 앞에 `Claude MIDI`를 둔다. `External Instrument`를 쓰는 트랙이면 그 앞이다. 엔벨로프는 노트 클립에 쓴다.
- `External Instrument`의 MIDI To와 Audio From은 사용자가 장치에서 고른다. LOM에는 해당하는 프로퍼티도 파라미터도 없다(A8).
- [미검증] `set_track_routing`으로 출력 포트와 채널을 쓰는 것. probe를 돌린 컴퓨터의 출력 목록에 외부 포트가 없어서 쓰지 못했다(A7). 확인: Live 환경설정에서 MIDI 포트의 Track 출력을 켜고 `smoke_ext.py`를 다시 돌린다.

즉시 전송: `set_device device=<Claude MIDI path> params={...}`. 패치 바꾸기는 `{"Bank MSB": 1, "Bank LSB": 0, "Bank On": 1, "Program": 5, "Program On": 1}` 하나로 쓴다.

타임라인: `set_automation device=<Claude MIDI path> param="CC 1" ...`.

- `set_automation`은 기본으로 파라미터를 첫 포인트 값에 맞춘다(`align_start`). `Claude MIDI`에서는 이때 그 값이 바로 하드웨어로 나간다. 사용자에게 먼저 말한다.
- `mode="linear"`는 0.25박마다 값을 둔다. CC가 계단으로 나간다. 더 고우면 포인트를 직접 준다.
- Arrangement 자동화가 있는 파라미터에 값을 쓰면 자동화가 꺼진다. `automation_state`가 2가 되고 값이 쓴 값에 멈춘다. `set_device`가 그렇다(A4). 멈춘 상태에서 써도 그렇다(M7). `set_automation`도 그렇다(A4b). `align_start`가 파라미터에 값을 쓰기 때문이다.
- 다시 켜기는 `re_enable` 인자로 한다(3.5절). 허락을 묻지 않는다. undo 단계를 더하지 않는다(A4f).
  - `set_automation ... re_enable=true`: 엔벨로프를 쓴 뒤 그 파라미터의 자동화가 꺼져 있으면 다시 켠다. `batch` 안에서는 `batch`가 끝난 뒤에 켠다.
  - `set_device device=<path> re_enable=["<이름>"]`: 값을 쓰지 않는다. 그 파라미터들의 꺼진 자동화를 다시 켜기만 한다.
  - 결과의 `re_enable[].automation_state`가 1이면 켜진 것이다. 1이 아니거나(`null` 포함) 항목에 `error`가 있으면 켜졌다고 보지 않는다. 이때는 `get_device names=["<이름>"]`으로 상태를 읽고, 2이면 `set_device device=<path> re_enable=["<이름>"]`을 부른다. 믹서 파라미터는 `lom_get`으로 읽고, 2이면 고치기의 `batch`를 다시 보낸다.
  - `re_enable`이 든 `batch`에서는 그 op 뒤에 트랙, 장치, 체인을 만들거나 옮기는 op를 두지 않는다. 다시 켜기가 다른 파라미터를 가리킬 수 있기 때문이다. MCP 서버가 거부한다(3.5절. 이 거부는 7b-2b에서 들어간다). 그런 op는 앞에 두거나 앞선 `batch`로 보낸다.
- `set_device`로 값을 쓰는 것과 자동화를 다시 켜는 것은 뜻이 반대다. 다시 켜면 쓴 값은 자동화에 덮인다. 그래서 `re_enable`은 `params`, `on`, `name`과 함께 줄 수 없다. 값을 쓴 채로 두려면 다시 켜지 않는다.
- 믹서 파라미터(볼륨, 팬, 센드)의 엔벨로프는 `set_automation param="live_set tracks N mixer_device volume" re_enable=true`로 같은 길을 쓴다. 볼륨에서 놓기와 고치기가 장치 파라미터와 같게 됐다(M6). 팬과 센드는 재지 않았다. `set_track`으로 볼륨을 써서 꺼진 자동화를 엔벨로프를 다시 쓰지 않고 켜는 인자는 없다. 이때만 `lom_call path="live_set tracks N mixer_device volume" method="re_enable_automation"`을 쓴다. 허락을 묻는다(열린 문제 12).
- `Song.re_enable_automation`은 쓰지 않는다. 세트 전체에 걸리므로 사용자가 일부러 덮어쓴 파라미터까지 돌아간다.
- [미검증] Session 클립이 재생 중일 때 그 엔벨로프의 파라미터에 `set_device`를 써도 꺼지는지. A4는 Arrangement 재생만 쟀다. 확인: `--midi`의 B3에서 클립을 실행한 채 `set_device`를 쓰고 `automation_state`를 읽는다.

Arrangement 자동화. 확인된 바탕은 넷이다.

- 엔벨로프를 쓴 Session 클립을 Arrangement에 복제하면 재생 때 파라미터가 엔벨로프대로 움직인다(A2).
- 복제된 자동화는 사본 클립이 아니라 트랙에 붙는다. 사본은 `has_envelopes`가 거짓이고 `automation_envelopes`가 빈 목록이다(A3). 사본을 지워도 자동화는 남는다(A4c).
- 그래서 Arrangement 자동화는 지금 도구로 읽을 수 없고 골라서 지울 수 없다. `get_automation`과 `clear_automation`은 Session 클립에만 쓸 수 있다. Arrangement에 실제로 든 값은 재생해서 본다(절차 6).
- undo는 복제한 자동화까지 되돌린다. `batch` 하나로 놓았으면 undo 한 번이다(A4f).

규칙.

- 범위를 옮기거나 줄여서 다시 복제하지 않는다. 옛 범위의 자동화가 남는다(A4d: 16~24박 위에 4박짜리를 복제하자 20~24박은 옛 자동화대로 움직였다).
- 자동화를 지우려고 `delete_clip`을 쓰지 않는다. 남는다(A4c).
- 없애는 길은 셋이고 쓰임이 다르다(절차 8). 놓은 직후는 undo다. 값을 묶는 것은 평평한 엔벨로프다. 자동화 자체를 지우는 것은 사용자가 Live에서 한다.

절차.

1. 그 트랙, 그 범위에 Arrangement 클립이 있는지 본다(`lom_children path=<track> prop="arrangement_clips"`).
   - 클립이 없다고 그 범위에 자동화가 없는 것은 아니다(A4c). `get_device names=["<이름>"]`의 `automation_state`를 본다. 값은 정수다. 0은 자동화 없음, 1은 자동화 있음, 2는 덮여서 꺼짐이다. 자동화가 없는 장치는 0으로 읽힌다(`catalog/devices.json`). 0이 아니면 그 파라미터에 자동화가 있다고 본다. 어느 범위에 있는지는 읽을 수 없다.
   - [미검증] Session 클립에만 엔벨로프가 있는 파라미터가 0으로 읽히는지. probe는 복제한 뒤에만 읽었다(1이었다). 확인: `set_automation` 뒤, 복제 전에 한 번 읽는다.
2. 범위가 비어 있으면 `batch` 하나로 한다: `create_scene`(맨 끝, 이름 `AUTO`. 이미 있으면 그 씬의 빈 슬롯을 쓴다) → `create_session_clip`(그 씬의 슬롯, 길이 = 범위) → `set_automation clip="$1.path" ... re_enable=true` → `duplicate_clip_to_arrangement clip="$1.path" start_beats=<시작>`. undo는 한 단계다(A4f).
   - `re_enable=true`는 늘 준다. 그 파라미터에 다른 범위의 Arrangement 자동화가 이미 있으면 `align_start`의 쓰기가 그것을 끄기 때문이다. MCP 서버는 `batch`가 끝난 뒤에 상태를 읽고, 2일 때만 다시 켠다.
   - `batch` 결과에서 `set_automation`의 `re_enable[0].automation_state`를 본다. 1이어야 한다. 자동화가 없던 파라미터는 `called`가 거짓이고 1이다(A1, A2, M5).
   - 트랙과 악기를 만드는 op(`create_track`, `insert_device`)는 같은 `batch`에서 `set_automation`보다 앞에 둔다. 트랙 만들기부터 복제까지 넣은 `batch` 하나가 됐다(M7 `batch`). 뒤에 두면 MCP 서버가 거부한다(3.5절).
   - [미검증] 다른 범위에 자동화가 있을 때 실제로 2가 되는지. A4b는 같은 자리만 쟀다. 읽고 나서 켜므로 어느 쪽이든 절차는 같다.
   - 같은 트랙에 둘째 자동화를 놓을 때. 한 씬에는 트랙마다 슬롯이 하나다. 범위가 같으면 새 클립을 만들지 않는다. 같은 Session 클립에 둘째 파라미터의 엔벨로프를 쓰고 같은 시작으로 다시 복제한다(고치기와 같은 `batch`). 범위가 다르고 겹치지 않으면 씬 `AUTO 2`를 만들어 그 슬롯을 쓴다. 범위가 겹치면 하지 않고 사용자에게 알린다.
   - [미검증] 엔벨로프 둘을 쓴 클립을 복제하면 두 파라미터가 모두 움직이는지. 확인: 6.3절 M6의 `[info]`. [미검증] 겹치는 범위에 다른 클립을 복제하면 먼저 놓은 파라미터의 자동화가 남는지. 재지 않는다. 그래서 겹치는 범위는 하지 않는다.
   - Session 클립은 지우지 않는다. Arrangement 자동화를 읽을 수 없으므로 이 클립이 그 범위에 놓은 자동화의 유일한 기록이다. 사용자가 Live에서 Arrangement 자동화를 고치면 이 클립과 달라진다.
   - 사본 클립도 지우지 않는다. 지워도 자동화는 남는다(A4c). `delete_clip`은 허락이 필요하고 `batch`에 넣을 수 없다.
   - `AUTO` 씬은 곡의 씬과 따로 두어 함께 실행되지 않게 한다. 이 씬을 실행하면 그 트랙에서 Arrangement 대신 Session 클립이 재생된다. 끝 보고에 씬 이름과 이 점을 적는다.
   - **고치기.** `batch` 하나다: `set_automation clip=<AUTO 씬의 그 Session 클립> ... re_enable=true` → `duplicate_clip_to_arrangement clip=<같은 클립> start_beats=<처음과 같은 시작>`.
     - 순서는 probe가 확인한 그대로다. 엔벨로프 쓰기, 복제, 다시 켜기다(A4b, A4f). `align_start`의 쓰기로 상태가 2가 되고, `batch`가 끝난 뒤 MCP 서버가 다시 켠다. MCP 도구로도 그렇게 됐다(M5: `before: 2`, `called: true`, `automation_state: 1`).
     - 결과의 `re_enable[0]`이 `called: true`, `automation_state: 1`이어야 한다. 아니면 재생해도 값이 첫 포인트에 멈춰 있다.
     - undo는 한 단계다. 한 번 되돌리면 Session 클립의 엔벨로프와 Arrangement 자동화가 모두 고치기 전으로 돌아간다(A4f).
     - 다시 복제한 뒤에도 그 자리의 Arrangement 클립은 하나다(A4b).
     - 그 뒤 절차 6으로 새 엔벨로프대로 움직이는지 본다(probe에서 0.74 → 0.45 → 0.19).
   - 시작과 길이는 처음과 같게 둔다(규칙, A4d). 범위를 바꿔야 하면 사용자에게 옛 범위의 자동화를 Live에서 지워 달라고 한 뒤 새 범위에 놓는다.
   - [미검증] 같은 시작에서 더 긴 클립을 복제하면 옛 범위가 모두 바뀌는지. A4d는 줄이는 쪽만 쟀다. 확인 전에는 늘리지도 않는다. 확인: 8박 자동화 위에 16박 클립을 같은 시작으로 복제하고 앞 8박을 재생해 새 엔벨로프를 따르는지 본다.
   - `batch` 밖에서 `set_automation re_enable=true`를 먼저 부르고 복제를 나중에 해도 된다. 이때는 다시 켜기가 복제보다 앞서지만, 복제 뒤에 `automation_state`가 1이고 값이 새 엔벨로프를 따랐다(M8). 그래도 놓기와 고치기는 `batch` 하나로 보낸다. 까닭은 undo뿐이다. 따로 보내면 쓰기 요청마다 undo 단계가 하나씩 생긴다.
   - [미검증] `align_start=false`로 쓰면 자동화가 꺼지지 않는지. 쓰지 않는다. 이 값은 t=0이 엔벨로프를 만들 때의 파라미터 값으로 읽히는 문제를 다시 부른다(`api-findings.md`의 2026-10-23 작업 세션). 확인: A4b를 `align_start=false`로 돌려 `automation_state`와 t=0의 값을 읽는다.
3. 범위에 노트 클립이 있으면 엔벨로프만 든 클립을 그 위에 복제하지 않는다. 노트 클립이 없어진다(A5: 그 범위에 사본 하나만 남고 노트는 0개다). 엔벨로프는 그 노트가 든 Session 클립에 쓰고, 그 클립을 복제한다.
   - [미검증] 사본이 노트 클립의 일부만 덮을 때 나머지가 남는지. A5는 범위가 같은 경우만 쟀다. 사본의 범위를 노트 클립과 같게 잡는다. 더 길어야 하면 절차 4를 따른다.
4. 자동화가 노트 클립보다 길면 그 길이의 Session 클립을 새 슬롯에 만들고, `get_notes`로 읽은 노트를 반복해 `add_notes`로 채운 뒤 엔벨로프를 쓴다.
5. 복제한 길이는 Session 클립의 `length`다. 마지막 포인트는 길이보다 앞에 둔다.
6. 재생 확인. 트랙에 따라 갈린다.
   - **`Claude MIDI`가 있는 트랙:** 기본으로 하지 않는다. 재생은 0박에서 시작한 뒤에 범위로 뛴다. 그 사이 0박 근처의 값이 하드웨어로 나간다. 이것을 피하는 길은 찾지 못했다(A10). 끝 보고에 "재생 확인을 하지 않음"으로 적는다. 사용자가 원하면 0박 근처의 값이 하드웨어로 나간다고 먼저 말하고 아래 순서로 한다.
   - **Live 장치와 믹서 파라미터만 있는 트랙:** 아래 순서로 확인한다.
   - 요청 하나가 0.3~0.4초 걸렸다(쓰기와 읽기 모두. 까닭은 확인하지 않았다). 위치로 뛴 뒤에 읽기가 다섯 번 있다(`transport` 안의 확인 한 번, 값과 위치 두 번씩). 그래서 범위가 재생 시간으로 3초는 되어야 한다(박 × 60 ÷ 템포. 템포 120이면 6박). 더 짧으면 재생 확인을 하지 않고 끝 보고에 "확인하지 못함"으로 적는다.
   - 다시 하기는 두 번까지다. 그래도 통과하지 못하면 멈추고 읽은 값을 그대로 보고한다.
   1. `get_session_state`로 Arrangement 루프를 본다. 켜져 있으면 `set_session_state loop=false`로 끄고, 확인이 끝나면 되돌린다. probe는 루프를 끄고 쟀다. 켠 채로는 재지 않았다.
   2. `transport action=stop` → `transport action=play position=<범위의 시작 박>`. 결과의 `position.jumped`가 참이어야 한다(M2: `time` 16.30). 거짓이면 값을 재지 않고 이 줄부터 다시 한다. 오류에 `playback started`가 있으면 재생은 이미 돌고 있다. `transport action=stop`을 부르고 이 줄부터 다시 한다. 이것도 다시 하기 두 번에 센다. `transport`는 `batch`에 넣을 수 없다(3.5절, M4).
   3. `get_device names=["<이름>"]`을 두 번 이상 읽는다. 믹서 파라미터는 `lom_get path=<파라미터 경로> props=["value", "automation_state"]`로 읽는다. 읽을 때마다 `get_session_state`의 `time`도 읽는다. `time`이 범위 안인 읽기만 쓴다.
   4. 통과 기준: 값이 엔벨로프의 방향대로 바뀌고 `automation_state`가 매번 1이다. 2이고 값이 멈춰 있으면 `set_device device=<path> re_enable=["<이름>"]`으로 다시 켜고 둘째 줄부터 다시 한다(M7). 믹서 파라미터는 고치기의 `batch`를 다시 보낸다. 이때는 undo 단계가 하나 는다.
   5. `transport action=stop`. 루프를 껐으면 되돌린다.
   - 템포는 바꾸지 않는다. probe가 템포를 60으로 둔 것은 재는 간격을 맞추려는 것이었다.
   - 읽은 `time`은 값을 읽은 뒤의 위치다. 요청 하나만큼 늦다(A2).
   - 그 트랙에서 Session 클립이 재생 중이면 Arrangement가 들리지 않는다.
   - 소리와 하드웨어의 움직임은 사용자가 확인한다. 이 절차는 파라미터 값과 `automation_state`만 본다.
   - [미검증] 이 절차가 undo 단계를 더하는지. `play`는 열린 undo 단계를 닫는다. 위치와 루프 쓰기는 bridge가 쓰기 요청으로 다룬다. A4f는 `batch`와 undo 사이에 재생을 넣지 않고 쟀다. 7b-2의 Live 확인에서도 재지 않았다. 확인: 6.3절의 M1a와 M1b(`scripts/smoke_mcp.py`). 확인 전에는 끝 보고의 Cmd+Z 횟수에 단서를 붙인다(절차 9).
7. 마스터와 리턴 트랙의 파라미터는 하지 않는다. 클립 엔벨로프는 그 클립이 있는 트랙의 파라미터만 움직인다. 오디오 트랙은 이미 있는 Session 오디오 클립에만 엔벨로프를 쓴다. [미검증] 그 엔벨로프가 Arrangement로 따라가는지(A9를 돌리지 않았다). 확인: 3.1절의 `--audio`.
8. 없애기. 길은 셋이고 쓰임이 다르다.
   - **놓은 직후: undo.** 놓기나 고치기의 `batch` 하나가 undo 한 단계다. 한 번 되돌리면 Session 클립, 사본 클립, 자동화가 함께 돌아간다(A4f). 그 뒤에 다른 쓰기를 했으면 그 쓰기가 먼저 되돌려진다. `transport action=undo`는 사용자가 원할 때만 쓴다. 보통은 끝 보고에서 Cmd+Z 횟수를 알려 주고 사용자가 누른다.
   - **값을 묶기: 평평한 엔벨로프.** 고치기와 같은 `batch`에 두 포인트가 같은 값인 엔벨로프를 쓴다. 재생하면 값이 그 값에 멈춘다(A4e). 자동화를 지우는 것은 아니다. `automation_state`는 1로 남고, 그 파라미터에 `set_device`를 쓰면 다시 꺼진다.
   - **자동화 자체를 지우기: 사용자가 Live에서.** 그 파라미터를 우클릭해 Delete Automation을 고른다. 그 파라미터의 자동화가 전부 지워진다. 한 범위만 지우려면 자동화 레인에서 그 범위를 골라 지운다. Live 12 매뉴얼의 "Automation and Editing Envelopes" 장에 있는 방법이다. probe에서 해 보지는 않았다.
   - 지우려고 `delete_clip`을 쓰지 않는다. 사본을 지운 뒤 클립 없이 재생해도 값이 움직였고 `automation_state`는 1이었다(A4c).
9. 끝 보고. Arrangement 자동화를 놓거나 고쳤으면 아래를 적는다.
   - 트랙, 파라미터, 범위(시작~끝 박). `AUTO` 씬의 이름과, 그 씬을 실행하거나 지우지 말라는 것.
   - 사용자에게 알릴 말: "이 자동화는 제가 다시 읽을 수 없고 골라서 지울 수도 없습니다. 그 자리의 클립을 지워도 남습니다. 방금 한 것은 Cmd+Z <n>번으로 되돌릴 수 있습니다. 나중에 없애려면 Live에서 그 파라미터를 우클릭해 Delete Automation을 고르세요. 그 파라미터의 자동화가 전부 지워집니다. 값만 멈추고 싶으면 말씀해 주세요. 같은 자리를 한 값으로 덮을 수 있습니다."
   - Cmd+Z 횟수(조작 규칙 2). 보낸 `batch`마다 1번이다. 새로 놓기가 1번, 고치기가 1번이고, 재생 확인에서 고치기의 `batch`를 다시 보냈으면 그것도 센다. 다시 켜기는 단계를 더하지 않는다(A4f). 재생 확인을 했으면 "재생 확인 때문에 한 번 더 눌러야 할 수 있습니다. 되돌린 뒤 그 범위를 재생해 확인해 주세요"를 붙인다. 6.3절의 M1a와 M1b가 끝나면 이 단서를 결과대로 고친다. 둘 다 단계를 더하지 않으면 단서를 지운다. 더하면 단서 대신 횟수에 넣는다: 재생 확인에서 부른 `transport action=play position`마다 M1a의 수, 루프 쓰기마다 M1b의 수를 더한다.
   - 재생 확인을 했는지. `Claude MIDI` 트랙이라 하지 않았으면 "재생 확인을 하지 않음"이라고 적는다.
   - 확인하지 못한 것: 소리, 하드웨어의 움직임, 위의 [미검증] 가운데 이번 작업에 걸린 것.

probe 결과와 결정.

| 단계 | 결과 | 결정 |
|---|---|---|
| A2 | 통과 | 위 절차를 `ableton-external` 5절과 `CLAUDE.md` 규칙 7에 넣는다. `ableton-sound-design` 66행의 "따라간다"는 맞다 |
| A3 | 사본에 엔벨로프가 없다 | Arrangement 자동화는 읽지 않는다. 기록은 `AUTO` 씬의 Session 클립이다 |
| A4 | 꺼지고, 다시 켜진다 | "엔벨로프가 있는 파라미터에는 `set_device`를 쓰지 않는다"를 규칙으로 올리지 않는다. `re_enable` 인자로 다시 켠다(결정 22, 3.5절) |
| A4b | `set_automation`도 끈다 | 절차 2의 놓기와 고치기에 `re_enable=true`를 늘 준다 |
| A4c | 클립을 지워도 남는다 | 절차 8과 9. `delete_clip`으로 지우지 않는다 |
| A4d | 범위를 줄이면 옛 자동화가 남는다 | 규칙: 범위를 옮기거나 줄여 다시 복제하지 않는다(결정 23) |
| A4e | 평평한 엔벨로프가 값을 묶는다. 자동화는 남는다 | 절차 8의 "값을 묶기" |
| A4f | undo 한 번이 자동화까지 되돌린다. 다시 켜기는 단계를 만들지 않는다 | 절차 8의 "놓은 직후", 절차 9의 Cmd+Z 횟수 |
| A5 | 노트 클립이 없어진다 | 절차 3은 "하지 않는다"로 굳었다 |
| A7 | 쓰기를 하지 못했다 | [미검증]으로 남긴다. 포트의 Track 출력을 켜고 다시 돌린다 |
| A8 | 예상대로 LOM에 없다 | 사용자가 장치에서 고른다 |
| A9 | 돌리지 않았다 | 오디오 트랙은 이미 있는 Session 오디오 클립에만 쓴다 |
| 재생 위치 | `play`가 `position`을 무시하고 0박에서 시작한다. 재생 중에 쓴 위치는 통한다 | `transport`가 `play` 다음에 위치를 쓴다(결정 21, 3.5절) |
| A10 | `Song.start_time`은 시작 자리가 아니다. 0박 재생을 피하는 길이 없다 | `Claude MIDI` 트랙은 재생 확인을 기본으로 하지 않는다(결정 24, 절차 6) |
| M2, M4 | `transport action=play position=16`이 멈춘 채로도 재생 중에도 뛴다. `batch` 안의 `transport`는 MCP가 거부한다 | 절차 6의 둘째 줄 그대로다 |
| M5, M6 | 놓기와 고치기의 `batch`가 장치 파라미터와 믹서 볼륨에서 된다. `param`이 LOM 경로로 온다 | 절차 2 그대로다. 믹서의 [미검증]을 지웠다 |
| M7 | 멈춘 상태의 `set_device` 쓰기도 자동화를 끈다. `set_device re_enable`이 다시 켠다 | 절차 6의 넷째 줄 그대로다 |
| M8 | `batch` 밖에서 다시 켜기를 복제보다 먼저 해도 된다 | `batch` 하나로 보내는 까닭은 undo 한 단계뿐이다 |

### 3.4 `ableton-external/SKILL.md`

1. `## 1. 준비`: `Claude MIDI`를 싣는 법(`browser_search "Claude MIDI"` → `load_browser_item`), 출력 라우팅(`get_track_routing` → `set_track_routing`), 포트가 안 보일 때 사용자에게 부탁할 것.
2. `## 2. 트랙 구성`: 3.3절의 두 구성.
3. `## 3. 바로 보내기`: 3.2절의 파라미터 표, 패치 바꾸기 예, `Resend`.
4. `## 4. 타임라인`: `set_automation` 예, 쓰는 순간 전송, 계단, 값을 쓰면 Arrangement 자동화가 꺼지는 두 경우(`set_device`, `set_automation`), `re_enable` 인자의 두 모양과 결과 읽는 법(1이 아니면 켜진 것이 아니다), `set_device`의 쓰기와 다시 켜기를 함께 줄 수 없다는 것, `re_enable`이 든 `batch`에서 그 op 뒤에 트랙·장치·체인을 만들거나 옮기는 op를 두지 않는다는 것.
5. `## 5. Arrangement 자동화`: 3.3절의 바탕 넷, 규칙 셋, 절차 1~9(새로 놓기, 고치기, 노트 클립, 재생 확인, 없애기, 끝 보고). 놓기와 고치기의 `batch` 예를 하나씩 싣는다. Live 장치와 믹서 파라미터에도 같은 절차를 쓴다. [미검증] 줄은 스킬에 옮기지 않고, 확인 전에는 하지 않는다고 적은 것만 "하지 않는다"로 옮긴다.
6. `## 6. Max 패치에 메시지 보내기`: 7c에서 더한다(4.2절).
7. `## 7. 한계`: 호출 하나에 0.3~0.4초 걸린다(12.4.17에서 쟀다). 노브를 실시간으로 돌리는 것이 아니라 엔벨로프를 쓴다. Arrangement에 놓은 자동화는 읽을 수 없고 골라서 지울 수 없다. `Claude MIDI` 트랙은 재생 확인을 기본으로 하지 않는다. NRPN, SysEx, 마스터·리턴 자동화, 독립 Max 패치는 하지 않는다. MIDI가 실제로 나갔는지는 읽을 수 없다.

### 3.5 MCP 서버 변경: `transport`의 `position`, `re_enable`

결정 21과 22의 사양이다. 구현됐고 Live 12.4.17에서 확인했다(2027-01-01, 6.3절). "구현 뒤에 정한 것"이라고 적은 두 가지(`transport` 오류 문구 나누기, `batch`에서 번호를 바꾸는 op 거부)는 아직 코드에 없다(7절의 7b-2b). 바꾸는 곳은 `mcp_server/`뿐이다. Remote Script, 도구 수(56), 허락 목록 세 곳(`.claude/settings.json`, `hooks/hooks.json`, `m4l/ClaudePanel/policy.json`)은 그대로다.

코드에서 확인한 바탕.

- bridge는 `session.transport`와 `lom.call`을 `batch` 안에서 거부한다. 둘 다 `batchable=False`로 등록돼 있다(`handlers/session.py` 188행, `handlers/lom.py` 284행). `handlers/batch.py` 54행이 op를 하나도 실행하기 전에 `batch` 전체를 거부한다.
- 이 변경 전에는 MCP의 `TOOLS["transport"]`가 `undo`와 `redo`만 막았다. 그래서 `batch` 안의 `transport play`가 MCP를 지나 bridge 오류(`session.transport cannot run inside batch`)로 끝났다. MCP 테스트는 가짜 bridge를 써서 이것을 잡지 못했다. 지금은 MCP가 먼저 거부한다(M4).
- 그래서 `batch` 안에서 위치 쓰기나 다시 켜기를 bridge op로 펼칠 수 없다. `batch`가 끝난 뒤의 요청으로만 할 수 있다.
- `lom.call`에 넘기는 경로는 호출자가 준 문자열을 쓰지 않는다. bridge가 돌려준 경로만 쓴다(`automation.set` 결과의 `param`, `devices.get` 결과의 `path`와 `detail[].i`). `live_set`이 넘어가면 `Song.re_enable_automation`이 불리기 때문이다.
- `automation_state`는 정수로 온다(0 없음, 1 켜짐, 2 덮여서 꺼짐). probe 스크립트처럼 이름(`none`, `playing`, `overridden`)으로 와도 읽게 한다.

#### `transport`

파일: `tools/session.py`, `tools/__init__.py`, `tools/_common.py`, `tools/batch.py`.

- 서명은 그대로다: `transport(ctx, action, position: Beats | None = None)`.
- `TOOLS["transport"] = ToolSpec("session.transport", batchable=False)`. `composite`는 그대로 거짓이다.
- `ToolSpec.unbatchable_actions`와 `build_ops`의 그 검사는 쓰는 곳이 없어지므로 지운다.
- `position`은 `session.transport`로 보내지 않는다.

| 호출 | bridge 요청(순서대로) | 결과 |
|---|---|---|
| `position` 없음 | `session.transport {action}` | bridge 결과 그대로 |
| `position` 있고 `action`이 `play`가 아님 | 없음 | 오류 |
| `play`, `position` > 0 | `session.transport {"action": "play"}` → `session.set {"position": p}` → `session.get` | 마지막 `session.get` 상태 + `changed: true` + `position` |
| `play`, `position` = 0 | `session.transport {"action": "play"}` → `session.get`. 시작 자리가 0 근처가 아닐 때만 `session.set {"position": 0}` → `session.get` | 위와 같다 |

- `position` 결과: `{"requested": p, "time": <마지막 상태의 time>, "jumped": <near>}`.
- `near(state, p)`: `state["is_playing"]`이 참이고 `p - 0.001 <= state["time"] <= p + max(2.0, state["tempo"] / 30)`. 창은 재생 2초만큼의 박이고 2박보다 작지 않다.
- `jumped`가 거짓이어도 오류로 올리지 않는다. 호출자가 보고 다시 한다.
- `position`이 0일 때 위치를 쓰지 않는 까닭: `play`는 0박에서 시작했다(A10). 위치를 또 쓰면 0.3초쯤 뒤에 0박으로 다시 뛰어 첫 박이 두 번 난다. `arrange-song` 22행과 `mix-check` 13행의 `transport action=play position=0`은 그대로 둔다.
- 0보다 큰 위치로 갈 때는 `play`와 위치 쓰기 사이에 읽기를 넣지 않는다. 0박 쪽이 재생되는 시간을 요청 하나(0.3~0.4초)로 줄이려는 것이다.

오류 문구.

- `position`과 `play`가 아닌 `action`: `position is only used with action='play'`. 요청을 보내지 않는다.
- `session.transport`(`play`)가 실패: bridge 오류 그대로다. `playback started`를 붙이지 않는다.
- `play` 뒤의 요청이 실패하면 실패한 요청에 따라 문구가 셋으로 갈린다(구현 뒤에 정한 것). 지금 코드는 셋 모두 첫 문구를 낸다. 위치를 쓴 뒤의 읽기만 실패했을 때는 실제로 옮겨졌을 수 있고, `position=0`의 첫 읽기가 실패했을 때는 이미 0박에 있을 수 있다. 그래서 문구는 어느 요청이 실패했는지만 말한다.

| 실패한 요청 | 문구 |
|---|---|
| `session.set {"position": p}` | `playback started, but the playhead was not moved to <p>: <bridge 오류>` |
| 위치를 쓴 뒤의 `session.get` | `playback started and position <p> was written, but the state could not be read back: <bridge 오류>` |
| `position=0`의 첫 `session.get`(위치를 쓰기 전) | `playback started, but the state could not be read, so position <p> was neither checked nor written: <bridge 오류>` |

- `<p>`는 `float`을 그대로 찍은 것이다(`16.0`, `0.0`). `<bridge 오류>`는 `[-32004] busy` 같은 모양이다.
- 구현: `_play_from`이 `play` 뒤에 어느 요청까지 갔는지를 지역 변수 하나로 적고, `except ToolError`에서 그 값으로 문구를 고른다.
- 세 경우 모두 재생은 돌고 있다. 호출자는 `transport action=stop`을 부르고 다시 한다(3.3절 절차 6).
- `batch` 안: 기존 문구 그대로다(`ops[i]: 'transport' cannot run inside batch; call it on its own. Nothing was run.`).

docstring(3줄).

```
Transport control: play, stop, continue, stop_all_clips, undo, redo, tap_tempo. Never runs inside `batch`.
position (beats, play only): Live starts at its own start point and the playhead is then moved there, so the start of the song may sound for about 0.4 s. The result has position {requested, time, jumped}; check jumped.
undo reverts the most recent undo step: the last write request or batch, unless the user edited in Live since. Cmd+Z in Live is the same stack.
```

undo: `session.transport`는 undo 단계로 묶이지 않는다. `session.set`은 쓰기 요청이다. 위치 쓰기가 Cmd+Z 한 번을 차지하는지는 [미검증]이다(6.3절 M1a).

Live에서 확인한 것(12.4.17, 템포 60).

- 멈춘 채 `play position=16`: `position`이 `{requested: 16.0, time: 16.30, jumped: true}`다. 재생 중에 다시 불러도 뛴다(`time` 16.40). 그래서 "멈춘 뒤에 부른다"는 조건을 도구 설명에 넣지 않는다(M2).
- `play position=0`: `time` 0.85, `jumped: true`. 위치를 다시 쓰지 않았다(M3의 앞부분).
- `batch [create_track, transport play]`는 MCP가 거부하고 트랙이 생기지 않는다(M4).

[미검증]

- 사용자가 Arrangement에서 다른 자리를 골라 둔 상태에서도 `play`가 0박에서 시작하는지. probe와 M3은 빈 세트에서만 쟀다. 0이 아니어도 위 흐름은 맞게 동작한다(`position` > 0은 늘 위치를 쓰고, 0은 읽어 보고 쓴다). 확인: 6.3절 M3의 나머지(사용자).
- `position=0`에서 첫 박이 한 번만 나는지. 값으로는 재지 못한다. 확인: 6.3절 M3의 나머지(사용자가 듣는다).

#### `re_enable`

파일: `tools/_common.py`, `tools/automation.py`, `tools/devices.py`, `tools/batch.py`.

공통 함수(`tools/_common.py`).

```python
AUTOMATION_STATES = {"none": 0, "playing": 1, "overridden": 2}

def automation_state(value: Any) -> int | None:
    """int as is; a name from AUTOMATION_STATES (any case) as its number; anything else None."""

def re_enable_automation(ctx: Context, targets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """targets: [{"param": <LOM path from the bridge>, "name": str | None, "before": int | None}], handled in order."""
```

target 하나의 처리.

1. `param`이 문자열이 아니거나 `live_set `으로 시작하지 않으면 요청 없이 `{"param": param, "error": "no LOM path for this parameter"}`.
2. `before`가 없으면 `lom.get {"path": param, "props": ["automation_state"]}`로 읽는다. 결과의 `type`이 `DeviceParameter`가 아니면 `{"param", "error": "not a DeviceParameter"}`이고 `lom.call`을 보내지 않는다.
3. `before`가 2가 아니면 `{"param", "before", "called": false, "automation_state": before}`. `lom.call`을 보내지 않는다. probe가 상태 2에서만 불렀기 때문이다. 상태를 읽지 못했을 때도 이 줄로 온다(`automation_state`가 없거나 모르는 값). 그때 항목은 `{"param", "before": null, "called": false, "automation_state": null}`이고 `error`는 없다. 호출자는 1이 아니면 켜지지 않은 것으로 읽는다(3.3절). `set_device`의 단독 호출은 `devices.get`의 상태가 읽히지 않으면 `lom.get`으로 한 번 더 읽는다.
4. `before`가 2이면 `lom.call {"path": param, "method": "re_enable_automation", "args": []}` → `lom.get`으로 다시 읽기 → `{"param", "before": 2, "called": true, "automation_state": <다시 읽은 값>}`.
5. bridge 오류는 잡아서 `{"param", "error": "<[code] message>"}`로 적고 다음 target으로 간다. 예외를 올리지 않는다. 앞의 쓰기는 이미 끝났고 그 결과를 돌려줘야 하기 때문이다.
6. `name`은 주어졌을 때만 결과에 넣는다.

`set_automation`.

- 서명 끝에 `re_enable: bool = False`를 더한다.
- `automation.set`에는 `re_enable`을 보내지 않는다. 나머지 인자는 지금과 같다. `re_enable`이 거짓이면 요청은 지금과 똑같이 하나다.
- 참이면 `automation.set` 뒤에 `result["re_enable"] = re_enable_automation(ctx, [{"param": result.get("param")}])`을 붙인다.
- 장치 파라미터와 믹서 파라미터 모두 된다. bridge가 돌려주는 `param`은 `lom_path.path_of`로 만든 그 파라미터의 LOM 경로다(`live_set tracks 0 devices 0 parameters 12`, `live_set tracks 0 mixer_device volume`).
- `path_of`가 경로를 만들지 못하면 bridge는 호출자가 준 `param`을 그대로 돌려준다(`handlers/automation.py` 38행). 이름이 돌아오면 위 1번 처리로 항목이 `error`가 된다. 이때 모델은 `set_device device=<path> re_enable=["<이름>"]`으로 다시 켠다. 이 길은 `devices.get`의 `path`와 `i`로 경로를 만들므로 `path_of`에 기대지 않는다. MCP 서버 안에서 이 길로 자동으로 넘어가지는 않는다. `batch` 안에서는 `device`가 `$N.path` 참조일 수 있기 때문이다.
- Live에서 `param`은 경로로 왔다. Operator의 `Volume`은 `live_set tracks 4 devices 0 parameters 4`(M5), 믹서 볼륨은 `live_set tracks 4 mixer_device volume`(M6)이다.
- [미검증] `Claude MIDI`(M4L 장치)의 파라미터에서도 `param`이 경로로 오는지. 확인: 7b-3 뒤에 `smoke_mcp.py --midi`(6.3절 M5의 끝).
- docstring 셋째 줄 끝에 더한다: `re_enable=true: the align_start write switches off this parameter's Arrangement automation, so it is turned back on after the write (inside batch: after the whole batch); result re_enable [{param, before, called, automation_state}] (0 none, 1 on, 2 overridden).`

`set_device`.

- 서명 끝에 `re_enable: Annotated[list[ParamKey] | None, Field(min_length=1, max_length=64)] = None`을 더한다.
- `re_enable`이 없으면 지금과 같다(`devices.set` 하나).
- `re_enable`이 있고 `params`, `on`, `name` 가운데 하나라도 있으면 요청 없이 오류다: `re_enable cannot be combined with params, on or name: turning automation back on discards a value written in the same call. Send them as separate calls.`
- `re_enable`만 있으면 `devices.set`을 보내지 않는다. `devices.get {"device": device, "names": re_enable}` → `detail`의 항목마다 target `{"param": f'{got["path"]} parameters {d["i"]}', "name": d["name"], "before": automation_state(d["automation_state"])}` → 결과 `{"path": got["path"], "re_enable": re_enable_automation(ctx, targets)}`.
- 이름이 맞지 않으면 `devices.get`이 거부하고 그 오류가 그대로 올라간다.
- 함께 줄 수 없게 한 까닭: 같은 파라미터에 값을 쓰고 곧바로 다시 켜면 쓴 값이 자동화에 덮인다. 이름은 느슨하게 맞추므로 두 목록이 같은 파라미터를 가리키는지 보내기 전에 알 수 없다. 호출 하나를 "쓰기"나 "다시 켜기" 가운데 하나로 두면 뜻이 하나다.
- docstring 셋째 줄 끝에 더한다: `re_enable=["Volume"] (alone: no params/on/name) writes nothing and turns those parameters' overridden automation back on; writing a value to a parameter that has Arrangement automation switches that automation off.`
- `get_device` docstring 둘째 줄을 고친다: `names = parameters to expand with min/max/default/items and automation_state (0 none, 1 on, 2 overridden by a written value); pads=true lists drum pads that have chains.`

`batch`.

- `build_ops`는 세 번째 값으로 뒤처리할 op의 index 집합을 돌려준다.
- `set_automation` op: `re_enable`을 wire params에서 뺀다. 불리언이 아니면 `ops[i] (set_automation): re_enable must be true or false. Nothing was run.` 참이면 index를 적는다.
  - 진짜 불리언만 받는다. `"true"`, `1`, `null`은 오류다. `batch`의 params는 pydantic을 지나지 않으므로 MCP 서버가 직접 본다.
  - [미검증] 단독 호출의 `re_enable: bool`이 `"true"`나 `1`을 참으로 바꾸는지. pydantic의 기본 동작이면 바꾼다. 확인: 6.1절 `test_reenable.py`의 (22)가 지금 동작을 고정한다. 바꾸더라도 `batch`는 넓히지 않는다. 잘못 넣은 값은 오류로 끝나는 쪽이 낫다. 단독 호출을 좁히는 일은 하지 않는다. 다른 도구의 불리언 인자와 달라지기 때문이다.
- `set_device` op의 `re_enable`이 `null`이면 없는 것으로 본다. 서명의 기본값이 `None`이기 때문이다. 그 op는 보통의 `devices.set`으로 나간다. `set_automation`은 기본값이 `False`라서 `null`이 오류다. 두 도구 모두 단독 호출과 같다.
- `set_device` op에 `re_enable`이 있으면: 문자열이나 정수 1~64개의 목록이 아니면 `ops[i] (set_device): re_enable must be a list of parameter names or indexes. Nothing was run.` `params`, `on`, `name`이 함께 있으면 `ops[i] (set_device): re_enable cannot be combined with params, on or name. Nothing was run.` wire op는 `{"method": "devices.get", "params": {"device": <device>, "names": <re_enable>}}`이고 index를 적는다. index가 밀리지 않으므로 `$N` 참조는 그대로다.
- bridge `batch`가 돌아온 뒤 적어 둔 index를 작은 것부터 본다. `ok`가 아닌 op는 건너뛴다. `set_automation`은 `result["re_enable"]`을 붙인다. `set_device`는 `item["result"]`를 `{"path", "re_enable"}`로 바꾼다. 단독 호출과 모양이 같다.
- `batch` 안의 `set_device` op는 target에 `before`를 넣지 않는다. 그 `devices.get`은 뒤의 op보다 먼저 돌았으므로 그때의 상태는 낡았다. 공통 함수가 `batch` 뒤에 `lom.get`으로 다시 읽는다.
- 다시 켜기는 `batch` 전체가 끝난 뒤에 한다. 같은 `batch`의 뒤 op가 `$N.re_enable`을 참조할 수 없다.
- `batch` docstring 셋째 줄: 거부 목록의 `transport undo/redo`를 `transport`로 바꾼다. 끝에 `re_enable (set_automation, set_device) runs after the whole batch.`를 더한다. 7b-2b에서 이 문장을 `re_enable (set_automation, set_device) runs after the whole batch, so no op after it may create or move a track, device or chain.`으로 바꾼다.
- `tools/__init__.py` 머리 설명에 한 문장을 더한다: `transport with position and set_automation / set_device with re_enable send follow-up requests.`

번호를 바꾸는 op 거부(구현 뒤에 정한 것. 7b-2b).

- 문제: 다시 켜기는 `batch`가 끝난 뒤에, op가 실행될 때 bridge가 돌려준 경로로 한다. 같은 `batch`의 뒤 op가 트랙, 장치, 체인의 번호를 바꾸면 그 경로가 다른 파라미터를 가리킨다. 그 파라미터가 상태 2이면 사용자가 일부러 덮어쓴 자동화가 켜진다. 다시 켜기는 undo 단계를 만들지 않으므로(A4f) 잘못 켠 것을 Cmd+Z로 되돌릴 수 있다고 볼 근거도 없다.
- 결정: `build_ops`가 보내기 전에 거부한다. 스킬에도 한 줄 적는다(3.3절, 3.4절 4번). 스킬만으로는 모자란다. 플러그인과 패널의 모델이 스킬을 읽지 않고 `batch`를 보낼 수 있기 때문이다.
- `tools/batch.py`에 `RENUMBERING = frozenset({"create_track", "duplicate_track", "insert_device", "move_device", "insert_chain", "load_browser_item"})`을 둔다.
- 규칙: `build_ops`의 op 루프에서, 뒤처리가 남은 op(index가 `re_enable` 집합에 든 op)가 앞에 하나라도 있으면 `RENUMBERING`의 도구를 거부한다. 검사는 모르는 인자 검사 다음, `composite` 분기 앞에 둔다.
- 인자는 보지 않는다. `create_track index=-1`처럼 끝에 더하는 호출도 거부한다. `$N` 참조가 있으면 어느 트랙과 장치인지 보내기 전에 알 수 없다. 규칙이 하나라야 모델이 따르기도 쉽다.
- 오류 문구(`j`는 거부되는 op, `i`는 뒤처리가 남은 op 가운데 가장 앞의 것): `ops[j] (<tool>): cannot come after ops[i], which has re_enable: it can renumber tracks, devices or chains, and re_enable runs after the whole batch on the path ops[i] returned. Put it before ops[i] or send it in an earlier batch. Nothing was run.`
- 거부하지 않는 것.
  - 뒤처리가 남은 op보다 앞에 있는 `RENUMBERING` 도구. 트랙 만들기부터 복제까지 넣은 `batch`가 이 모양이다(M7 `batch`).
  - `re_enable`이 `false`이거나 `null`이거나 없는 op 뒤의 `RENUMBERING` 도구.
  - 나머지 도구 전부. `create_scene`, `duplicate_scene`, `create_session_clip`, `duplicate_clip_to_arrangement`는 파라미터 경로를 바꾸지 않는다. 경로에 든 번호는 트랙, 장치, 체인, 파라미터뿐이다.
- `delete_track`과 `delete_device`도 번호를 바꾸지만 원래 `batch`에 넣을 수 없다.
- [미검증] `simpler_set_sample`은 넣지 않았다. 트랙, 장치, 체인을 만들거나 옮기지 않는다. Simpler의 파라미터 수가 샘플이나 재생 모드에 따라 달라지지 않는다고 보았다. 확인: 6.3절 M12. 달라지면 집합에 더한다.
- 남는 틈: `batch`가 끝난 뒤 다시 켜기 요청이 가기 전(1초 안쪽)에 사용자가 Live에서 트랙이나 장치를 옮기는 경우다. 막지 않는다. bridge가 돌려주는 값에 장치를 가릴 고정 id가 없어서 MCP 서버에서 확인할 길이 없다.
- 새 도구를 더할 때 분류를 빠뜨리지 않게 테스트로 묶는다(6.1절). `batch`에 넣을 수 있는 도구는 모두 `RENUMBERING`이나 테스트의 "번호를 바꾸지 않는다" 목록 가운데 하나에 있어야 한다.

undo: 다시 켜기는 undo 단계를 더하지 않는다. `batch` 뒤에 다시 켜고 undo를 한 번 하면 `batch` 전체가 돌아간다(A4f).

Live에서 확인한 것(12.4.17).

- 놓기 `batch`의 `re_enable`은 `{before: 1, called: false, automation_state: 1}`, 고치기 `batch`는 `{before: 2, called: true, automation_state: 1}`이다(M5). 믹서 볼륨도 같다(M6).
- `set_device re_enable=["Volume"]`이 단독으로도 `batch` 안에서도 `{path, re_enable: [{before: 2, called: true, automation_state: 1}]}`을 돌려준다. `params`와 함께 주면 오류다(M7).
- `batch` 밖에서 `set_automation re_enable=true` 뒤에 복제를 따로 해도 된다(M8).

[미검증]

- 이 인자들이 Claude Code, `produce.sh` 세션, 패널에서 허락을 묻지 않는지. 확인은 MCP 서버를 프로세스 안에서 띄워서 했다. 이 방식은 허락 확인, hook, 패널 정책을 지나지 않는다. 허락 목록 세 곳을 바꾸지 않았으므로 묻지 않을 것으로 본다. 확인: 6.3절의 사용자 확인.
- MCP `batch`와 그 뒤의 다시 켜기가 undo 한 단계인지. A4f는 bridge를 직접 불러 쟀다. 확인: 6.3절 M9.
- `set_track`으로 쓴 믹서 값 때문에 꺼진 자동화를 허락 없이 켜는 길은 이 설계에 없다(열린 문제 12). `set_track`의 쓰기가 실제로 끄는지는 6.3절 M10에서 본다.

## 4. 7c `Claude Hub`와 `max_send`

### 4.1 `Claude Hub`

오디오 이펙트다(`DEVICE = {"name": "Claude Hub", "dir": "ClaudeHub", "type": "audio_effect", "width": 220}`). 소리는 그대로 통과한다. 마스터 트랙에 두기를 권한다. 설치 줄은 두 개다: `"ClaudeHub/Claude Hub.amxd|Audio Effects/Max Audio Effect/Claude Hub"`, `"ClaudeHub/hub.js|Audio Effects/Max Audio Effect/Claude Hub"`. `params.json`의 `params`는 빈 목록이다.

패치.

```
plugin~ → plugout~
live.thisdevice → delay 500 → [script start( → node.script hub.js @watch 0
node.script outlet 1 → print ClaudeHub
node.script outlet 0 → route target msg status
    route outlet 0 → prepend send ────────────────→ forward
    route outlet 1 → route send → (오른쪽 outlet) → forward     (같은 forward)
    route outlet 2 → prepend set → comment(상태 줄)
```

- node에서 `forward`까지의 길에 메시지 상자가 없다. `udpreceive`, `send`, `s` 오브젝트도 없다. `forward`는 하나다.
- `route send`의 왼쪽 outlet(첫 요소가 `send`인 메시지)은 어디에도 잇지 않는다.

`m4l/ClaudeHub/hub.js`(node 표준 라이브러리와 `max-api`만 쓴다. `max-api`를 못 읽으면 서버를 열지 않고 함수만 내보낸다. 테스트는 `createHub({token, outlet, hubFile, post})`로 만든다).

시작.

1. `~/.config/ableton-cc/token`을 읽는다. 없으면 상태 줄에 `no token: run install.sh`를 쓰고 끝낸다.
2. `~/.config/ableton-cc/hub.json`이 있으면 그 포트에 4.2절의 증명 요청을 보낸다. 증명이 맞으면 다른 Hub가 살아 있는 것이다. 이 인스턴스는 열지 않고 상태 줄에 `another Claude Hub is running`을 쓴다. 5초마다 다시 본다. 앞 Hub가 사라지면 자신이 연다.
3. `http.createServer`를 `127.0.0.1`의 포트 0으로 연다. `hub.json`을 임시 파일에 쓰고 이름을 바꾼다(권한 0600): `{"port": 51234, "pid": 4321, "version": 1}`.
4. 끝날 때(`registerShutdownHook`) `hub.json`의 `pid`가 자기 것이면 지운다.

요청.

| 요청 | 인증 | 응답 |
|---|---|---|
| `GET /hello?nonce=<hex 32~128자>` | 없음 | `200 {"hub": "ableton-cc", "version": 1, "proof": "<HMAC-SHA256(token, "ableton-cc-hub:" + nonce)의 hex>"}` |
| `POST /send`, 본문 `{"target": "claude.x", "message": [...]}` | `Authorization: Bearer <token>` | `200 {"ok": true, "target": "claude.x", "count": 3}` |

검사 순서와 오류 응답(`{"ok": false, "error": "<코드>", "detail": "<설명>"}`).

| 순서 | 검사 | 상태 | `error` |
|---|---|---|---|
| 1 | 상대 주소가 `127.0.0.1`이나 `::ffff:127.0.0.1`이고 `Host`가 `127.0.0.1:<포트>` | 403 | `forbidden` |
| 2 | 경로와 메서드가 위 둘 중 하나 | 404 | `not_found` |
| 3 | (`/hello`) nonce가 `^[0-9a-f]{32,128}$` | 400 | `bad_nonce` |
| 4 | (`/send`) 토큰이 같다(`timingSafeEqual`) | 401 | `unauthorized` |
| 5 | 본문이 2048바이트 이하 | 413 | `too_large` |
| 6 | 본문이 JSON 객체이고 키가 `target`, `message`뿐 | 400 | `bad_request` |
| 7 | 4.2절의 `target`, `message` 규칙 | 400 | `bad_target`, `bad_message` |
| 8 | Max로 내보내기(`outlet`)가 성공 | 503 | `max_failed` |

내보내기: `await outlet("target", target)` 다음에 `await outlet("msg", ...message)`. 요청은 한 줄로 세워 하나씩 처리한다. 두 요청의 `target`과 `msg`가 섞이지 않는다. `message`의 숫자는 숫자로, 문자열은 심벌로 간다.

[미검증]

- `route msg`를 지난 메시지가 `forward`에서 받는 쪽에 요소 그대로 닿는지(숫자 하나, 심벌 하나, 리스트, 심벌로 시작하는 메시지). 검증: 6.3절의 `[receive claude.test] → [print]`.
- node의 문자열이 Max에서 심벌 하나가 되는지. 허용 문자에 공백이 없어서 나뉠 일은 없다.
- `node.script`가 장치 폴더의 `hub.js`를 찾는지(`Claude Panel`의 `agent.js`는 됐다).

### 4.2 `max_send`

```python
Target = Annotated[str, Field(pattern=r"^claude\.[A-Za-z0-9_-]{1,48}$",
                              description="receive name inside the user's patch, e.g. 'claude.cutoff'")]
Atom = StrictInt | StrictFloat | StrictStr   # pydantic의 느슨한 변환은 true를 1로 바꾼다. 그래서 strict 형을 쓴다

def max_send(ctx: Context, target: Target,
             message: Annotated[list[Atom], Field(min_length=1, max_length=32)]) -> dict[str, Any]:
    """Send one Max message to every [receive claude.<name>] in the user's own Max for Live patches, through the Claude Hub device, e.g. target="claude.cutoff", message=[0.5] or message=["mode", "saw", 2].
    One-way: the result only says the Hub took the message. Max does not report whether a receiver with that name exists, and nothing comes back. Not a Live undo step: Cmd+Z does not revert it.
    Needs the Claude Hub device on a track. target must start with "claude."; message is 1-32 numbers or words (letters, digits, _ . : / + - # = @ %), not starting with "send"."""
```

`message` 규칙(MCP 도구와 `hub.js`가 같은 규칙으로 둘 다 검사한다).

- 요소는 1~32개다. 각 요소는 정수(절댓값 2147483647 이하), 유한한 실수, 문자열 중 하나다. 불리언과 null은 거부한다. `hub_client`의 검사 함수도 `isinstance(x, bool)`을 먼저 본다(파이썬에서 `bool`은 `int`의 하위 형이다).
- 소수부가 0인 실수(`1.0`)는 Max에 정수로 닿을 수 있다. 실수가 꼭 필요한 받는 쪽은 패치에서 `[float]`로 받는다.
- 문자열은 `^[A-Za-z0-9_.:/+#=@%-]{1,64}$`다. `;`, `,`, 공백, 따옴표, `$`, `\`, 중괄호가 들어가지 않는다.
- 숫자로 읽히는 문자열(`"12"`, `"0.5"`)은 거부한다. 숫자로 주라고 알린다.
- 첫 요소가 문자열 `send`면 거부한다.

흐름(`mcp_server/src/ableton_cc/hub_client.py`, 표준 라이브러리, 시간 제한 2초).

1. 인자를 검사한다.
2. `~/.config/ableton-cc/hub.json`을 읽는다.
3. `GET /hello?nonce=<무작위 16바이트의 hex>`를 토큰 없이 보낸다.
4. `proof`를 `hmac.compare_digest`로 확인한다.
5. 맞을 때만 `POST /send`에 토큰을 실어 보낸다.

반환: `{"sent": true, "target": "claude.cutoff", "message": [0.5], "delivered": "unknown"}`.

오류(`ToolError`).

| 경우 | 메시지 |
|---|---|
| `hub.json`이 없다 | `Claude Hub is not running: put the "Claude Hub" device on a track (docs/ext-setup.md)` |
| 포트가 닫혀 있다 | `Claude Hub is not running (stale hub.json): reload the "Claude Hub" device` |
| 증명이 틀리다 | `the process on the Hub port is not Claude Hub; nothing was sent` |
| 인자 규칙 위반 | `message[2]: ';' is not allowed` 같은 자리와 이유 |
| Hub가 4xx, 5xx | `Claude Hub refused: <error>: <detail>` |

`TOOLS`: `"max_send": ToolSpec("hub", composite=True, batchable=False)`. bridge를 부르지 않는다. 읽기 전용이 아니고 `destructive`도 아니다. `batch`의 docstring 거부 목록에 `max_send`를 더한다.

### 4.3 권한과 범위 문구

- `max_send`를 ask 목록 세 곳에 넣는다: `.claude/settings.json`의 `permissions.ask`(`mcp__ableton__max_send`), `hooks/hooks.json`의 matcher(플러그인 접두사 이름), `m4l/ClaudePanel/policy.json`의 `confirm`.
- `hooks/hooks.json`의 설명: `Ask before ableton-cc tools that delete from the Live set, call the Live API directly, or send a message into a Max patch.`
- `hooks/hooks.json`의 이유: `ableton-cc: this tool deletes from the Live set, calls the Live API directly, or sends a message into a Max patch. Confirm before it runs.`
- `CLAUDE.md` 규칙 첫 줄 뒤에 더할 문장: "**예외:** `max_send`는 LOM이 아니라 `Claude Hub` 장치를 거친다. 사용자가 `[receive claude.<이름>]`을 둔 M4L 패치에만 메시지를 보내고, `claude.`로 시작하지 않는 이름으로는 보내지 않는다."
- `docs/PLAN.md`의 "범위" 문장은 Phase 7 요약에 같은 예외를 적는 것으로 갈음한다.

## 5. 문구

### 5.1 `CLAUDE.md`

| 자리 | 7a | 7b | 7c |
|---|---|---|---|
| 구성 `mcp_server/` | - | - | "도구 57개" |
| 구성 `.claude/` | "스킬 7개" | "스킬 8개" | - |
| 구성 `m4l/` | - | "외장 악기용 `ClaudeMIDI/`(`docs/design/phase-7.md`, 설치·확인은 `docs/ext-setup.md`)"를 더한다 | "Max 메시지용 `ClaudeHub/`"를 더한다 |
| 구성 `catalog/` | "플러그인 파라미터(`plugins/<slug>.json`)"를 더한다 | - | - |
| 규칙 첫 줄 | - | - | 4.3절의 예외 문장 |
| 조작 규칙 2 | - | 예외 문장 뒤에 "`transport`는 `batch`에 넣을 수 없다."를 더한다 | - |
| 조작 규칙 7 | - | 아래 문구 | - |
| 조작 규칙 9 | 지식에 `ableton-instruments`(악기별 파라미터 문서)를 더한다 | 지식에 `ableton-external`(외장 악기·Arrangement 자동화)를 더한다 | `ableton-external` 설명에 "`max_send`"를 더한다 |
| 조작 규칙 10(새로) | 아래 문구 | - | - |
| 검증 명령 | - | `uv run --python 3.11 scripts/smoke_ext.py`(`--midi`, `--audio`), `scripts/smoke_mcp.py`(6.3절. 실행 명령은 구현자가 정해 적는다), `node --test`에 `m4l/ClaudeMIDI/js/` | `node --test`에 `m4l/ClaudeHub/` |

조작 규칙 7:

> 7. 자동화는 Session 클립 엔벨로프에 쓴다. Arrangement에는 엔벨로프를 쓴 Session 클립을 `duplicate_clip_to_arrangement`로 복제해서 놓는다(Arrangement 클립 엔벨로프를 직접 쓰지 않고 자동화 녹음도 하지 않는다). `set_automation`은 t=0을 첫 포인트 값에 맞춘다(`align_start`). 마지막 포인트는 클립 길이보다 앞에 둔다(길이와 같으면 0.25박 앞으로 옮겨진다). Arrangement 자동화가 있는 파라미터에 `set_device`나 `set_automation`으로 값을 쓰면 그 자동화가 꺼진다. `re_enable` 인자로 다시 켠다. Arrangement에 놓은 자동화는 읽을 수 없고 골라서 지울 수 없다. 놓은 직후에는 Cmd+Z로 없앤다. 범위를 옮기거나 줄여 다시 복제하지 않는다. 절차는 `ableton-external` 5절에 있다.

조작 규칙 10:

> 10. 악기 파라미터를 쓰기 전에 그 악기의 문서가 있는지 본다(`device_catalog`의 `guides`, 또는 장치 결과의 `guide`·`chain_guides`). 있으면 `device_catalog guide="<이름>"`으로 읽고 나서 쓴다. 악기를 싣고 바로 `set_device`를 하는 `batch`도 문서를 먼저 읽고 보낸다. 플러그인은 문서의 Configure 목록에 있는 이름이 `get_device`에 없으면 쓰지 않고 사용자에게 Configure를 부탁한다.

`batch` 안에서는 모델이 `insert_device`의 결과를 보기 전에 `set_device`가 나간다. 그래서 규칙은 "쓰기 전에 문서가 있는지 본다"이고, 결과의 `guide`는 놓쳤을 때 알려 주는 표시다.

### 5.2 MCP `INSTRUCTIONS`

- 7a: 6번 줄을 더한다. `6. Instruments: before setting an instrument's parameters (also before a batch that loads it and sets it), check device_catalog for its guide and read it with device_catalog guide="<name>". Device results carry "guide" or "chain_guides" as a reminder. Parameter names that look alike mean different things on different instruments.`
- 7b: 4번 줄을 통째로 바꾼다. `4. Write tools return the re-read result: check it. Clip envelopes are written on Session clips only; the last point must be before the clip end (a point at the end is moved 0.25 beat earlier). To automate in Arrangement, copy that clip with duplicate_clip_to_arrangement in the same batch and give set_automation re_enable=true: a value written to a parameter switches its Arrangement automation off. Arrangement automation cannot be read back or deleted with these tools; undo right after placing it.`
- 7b: 2번 줄 끝에 더한다. `transport never runs inside batch.`
- 7c: 첫 줄의 `(56 tools)`를 `(57 tools)`로 바꾼다. 7번 줄을 더한다. `7. max_send sends a message to [receive claude.<name>] in the user's own Max for Live patch through the Claude Hub device. It is one-way and is not a Live undo step.`
- `get_device`, `insert_device`, `load_browser_item`의 docstring에 반 문장을 더한다: `; "guide" names the instrument guide to read with device_catalog`.

### 5.3 README(세 파일을 같이 고친다)

제목과 코드 블록은 더하지 않는다. 표의 행과 문장만 고친다. 영어 기준 문구다.

| 자리 | 시점 | 문구 |
|---|---|---|
| 구성 표 `MCP server` | 7c | `57 tools` |
| 구성 표 스킬 | 7a | `8 skills` ... `sound design, instrument guides, mixing, setup` |
| 구성 표 스킬 | 7b | `9 skills` ... `instrument guides, external gear, mixing, setup` |
| 구성 표 hook | 7c | `Asks you before a tool deletes something, calls the Live API directly, or sends a message into a Max patch.` |
| 구성 표 M4L | 7b, 7c | `Claude MIDI` (sends CC, program change, pitch bend and aftertouch to hardware), `Claude Hub` (passes messages to your own Max for Live patches)를 더한다 |
| 스킬 표 | 7a | `/ableton-cc:ableton-instruments` : `Per-instrument guides: which parameter does what` |
| 스킬 표 | 7b | `/ableton-cc:ableton-external` : `Hardware synths over MIDI, automation in Arrangement, messages to Max patches` |
| What it cannot do 셋째 줄 | 7b | `Record automation, or edit Arrangement clip envelopes directly. Automation is written to a Session clip envelope, and that clip can be copied into Arrangement. Once it is there, Claude cannot read it back or remove it, except by undo right after placing it.` |
| Permissions | 7c | `these 8 tools`. 줄을 더한다: `1 tool that sends a message into a Max for Live patch: max_send` |
| 302행 | 7c | `listing its 57 tools` |

`permissions.allow` JSON 블록은 그대로다. `max_send`는 읽기 도구가 아니다.

### 5.4 스킬

`ableton-sound-design/SKILL.md`.

- 24행(7a): "서드파티 플러그인은 Configure 목록의 파라미터만 보인다. 문서가 있는 플러그인은 `ableton-instruments`의 Configure 목록을 사용자에게 올려 달라고 한다."
- 45행(7a): "**악기 파라미터를 바꾸기 전에 그 악기의 문서를 읽는다.** `device_catalog`의 `guides`에 그 악기가 있으면 `device_catalog guide="<이름>"`으로 읽는다. 싣고 바로 설정하는 batch도 문서를 먼저 읽고 보낸다. 장치 결과의 `guide`는 문서가 있다는 표시다. 문서가 없는 장치는 `device_catalog device="..."`로 이름을 확인한다. 아래 이름과 다르면 카탈로그에 나온 이름을 쓴다."
- 66행(7b): "Arrangement 자동화 녹음은 하지 않는다. Arrangement에 자동화를 놓는 절차는 `ableton-external` 5절에 있다. Arrangement 자동화가 있는 파라미터에 값을 쓰면 그 자동화가 꺼진다."

`arrange-song/SKILL.md` 22행과 `mix-check/SKILL.md` 13행의 `transport action=play position=0`은 고치지 않는다. 3.5절의 변경 뒤에도 0박에서 한 번만 시작한다.

패널(`m4l/ClaudePanel/agent/src/skills.ts`): `KNOWLEDGE_SKILLS`에 `ableton-instruments`(7a), `ableton-external`(7b)를 더한다. `prompt.ts`의 지식 스킬 설명에 한 줄씩 더한다. `prompt.ts`의 규칙 5는 `CLAUDE.md` 규칙 7을 옮긴 것이므로 7b에서 같이 고친다: `5. Automation: write envelopes on Session clips (no Arrangement clip envelopes, no automation recording). set_automation aligns t=0 to the first point's value; keep the last point before the clip end (a point at the end is moved 0.25 beat earlier). To automate in Arrangement, copy the clip with duplicate_clip_to_arrangement in the same batch and give set_automation re_enable=true. Arrangement automation cannot be read back or deleted: undo right after placing it, and never copy again to a moved or shorter range.` 규칙 1 끝에 `transport never runs inside batch.`를 더한다. `test/tools.test.ts`의 개수를 7, 8로 고친다. 번들을 다시 만든다(`npm --prefix m4l/ClaudePanel/agent run build`).

## 6. 테스트와 Live 확인

### 6.1 새 테스트

| 파일 | 확인 | 통과 기준 |
|---|---|---|
| `mcp_server/tests/test_instrument_guides.py` | 2.6절 | 전부 통과 |
| `mcp_server/tests/test_guides.py` | `guide_for`(live, plugin 이름, 없는 것), `attach`(네 도구), 랙(가짜 클라이언트로 요청 수 8 이하, Drum Rack은 0번, `lom.get` 실패 시 결과 그대로), `batch` 결과, `device_catalog guide=`(본문, 없는 이름, 인자 둘), `ABLETON_CC_SKILLS_DIR` | 전부 통과 |
| `mcp_server/tests/test_hub_client.py` | 가짜 Hub(스레드 HTTP 서버): 증명이 맞으면 전송, 틀리면 오류이고 토큰이 든 요청이 0건, `hub.json` 없음, 닫힌 포트, 인자 규칙(접두사, 첫 요소 `send`, `;`, `,`, 공백, 33개, 65자, 불리언, NaN, 숫자 문자열) | 전부 통과 |
| `mcp_server/tests/test_transport.py` | 가짜 bridge에 온 요청의 순서와 params를 본다. (1) `play`만: `session.transport {"action": "play"}` 하나. (2) `play position=16`: `session.transport {"action": "play"}`(position 키 없음) → `session.set {"position": 16.0}` → `session.get`. 가짜 상태가 time 16.6, tempo 120, 재생 중이면 `position == {"requested": 16.0, "time": 16.6, "jumped": true}`, `changed`가 참. (3) 같은 호출에 time 1.4: `jumped`가 거짓이고 오류가 아니다. (4) `play position=0`, time 0.6: 요청이 `session.transport`, `session.get` 둘뿐이고 `jumped`가 참. (5) `play position=0`, 첫 time 33.0: `session.set {"position": 0.0}` → `session.get`이 이어지고 결과는 마지막 읽기다. (6) `stop position=4`: 오류, 요청 0건. (7) `play` 뒤의 실패는 3.5절의 표대로 문구가 갈린다(7b-2b에서 고친다). 가짜 bridge가 `[-32004] busy`로 실패할 때 오류에 아래 문자열이 그대로 있어야 한다. `position=16`, `session.set` 실패: `playback started, but the playhead was not moved to 16.0: [-32004] busy`, 요청은 `play`, `session.set`. `position=16`, `session.get` 실패: `playback started and position 16.0 was written, but the state could not be read back: [-32004] busy`, 요청은 `play`, `session.set`, `session.get`. `position=0`, 첫 `session.get` 실패: `playback started, but the state could not be read, so position 0.0 was neither checked nor written: [-32004] busy`, 요청은 `play`, `session.get`. `position=0`, 첫 읽기의 time이 33.0이고 `session.set` 실패: 첫 문구에 `0.0`. `position=0`, 첫 읽기의 time이 33.0이고 둘째 `session.get` 실패: 둘째 문구에 `0.0`. `play` 자체가 실패: 오류에 `playback started`가 없다. (8) `batch` 안의 `transport`(`play`, `stop`, `undo`): 오류에 `ops[0]`과 `transport`, 요청 0건 | 전부 통과 |
| `mcp_server/tests/test_reenable.py` | 가짜 bridge에 온 요청의 순서와 params를 본다. `set_automation`: (1) `re_enable=true`, 상태 2: `automation.set`(`re_enable` 키 없음) → `lom.get {"path": P, "props": ["automation_state"]}` → `lom.call {"path": P, "method": "re_enable_automation", "args": []}` → `lom.get`. `re_enable == [{"param": P, "before": 2, "called": true, "automation_state": 1}]`이고 쓰기 결과의 다른 키는 그대로다. (2) 상태 1: `lom.call`이 없고 `called`가 거짓. (3) P가 `live_set tracks 0 mixer_device volume`일 때도 같다. (4) 상태가 `"overridden"`으로 와도 2로 읽는다. (5) `lom.call`이 실패: 도구는 성공하고 항목에 `error`. (6) 결과에 `param`이 없거나 `live_set `으로 시작하지 않음: 항목에 `error`, `lom.*` 요청 0건. (7) `lom.get`의 `type`이 `DeviceParameter`가 아님: `lom.call` 0건. `set_device`: (8) `re_enable=["Volume", 3]`: `devices.get {"device": D, "names": ["Volume", 3]}` → 상태 2인 것만 `lom.call {"path": "D parameters 12"}` → `lom.get`. `devices.set`은 0건. 결과는 `{"path": D, "re_enable": [...]}`이고 항목에 `name`이 있다. (9) `re_enable`과 `params`(또는 `on`, `name`): 오류, 요청 0건. `batch`: (10) `set_automation re_enable=true` → `duplicate_clip_to_arrangement`: 첫 요청이 `batch`이고 wire ops에 `re_enable`이 없다. 그 뒤에 `lom.get`, `lom.call`, `lom.get`. `results[0].result.re_enable`이 있다. (11) `set_device re_enable` op의 wire op가 `devices.get`이고 결과가 `{"path", "re_enable"}`로 바뀐다. `batch` 뒤에 `lom.get`으로 상태를 다시 읽는다(`devices.get`의 상태를 쓰지 않는다). (12) `ok`가 아닌 op는 뒤처리가 없다. (13) `set_device`에 `re_enable`과 `params`가 함께 있으면 `batch` 요청 0건. (14) `re_enable`이 불리언이 아닌 `set_automation` op(`"true"`, `1`, `null`, 목록): 요청 0건. `set_device` op의 `re_enable: null`은 보통의 `devices.set`으로 나간다. 아래는 7b-2b에서 더한다. (15) `RENUMBERING`의 도구마다: `[set_automation re_enable=true, <도구>]`는 오류에 `ops[1] (<도구>): cannot come after ops[0], which has re_enable`과 `Nothing was run.`이 있고 요청 0건. (16) `[set_device re_enable=["Volume"], create_track]`도 같다. (17) `[set_automation re_enable=true, set_device re_enable=["Volume"], insert_device]`: 오류가 `ops[2]`와 `ops[0]`을 짚는다. (18) `[create_track, insert_device, create_session_clip, set_automation re_enable=true, duplicate_clip_to_arrangement]`: `batch` 요청이 나가고 뒤처리가 돈다. (19) `set_automation`의 `re_enable`이 `false`이거나 없을 때와 `set_device`의 `re_enable`이 `null`일 때, 그 뒤의 `create_track`: `batch` 요청이 나간다. (20) 분류: `TOOLS`에서 `batchable`인 이름의 집합이 `RENUMBERING`과 테스트 안의 `KEEPS_NUMBERS`를 합친 것과 같고 두 집합이 겹치지 않는다. `RENUMBERING`은 3.5절의 여섯 이름과 같다. (21) `set_automation re_enable=true`에서 `lom.get`의 `automation_state`가 `null`이거나 모르는 문자열: 항목이 `before: null`, `called: false`, `automation_state: null`이고 `error`가 없다. `lom.call`은 0건. (22) 단독 호출 `set_automation re_enable="true"`와 `re_enable=1`이 지금 어떻게 되는지를 그대로 고정한다(3.5절의 [미검증]) | 전부 통과 |
| `m4l/ClaudeMIDI/js/midi.test.js` | `init` 전에는 두 outlet 모두 0건, `init`의 순서, `init` 뒤의 `flush`는 0건(Program이 두 번 나가지 않는다), `Send On Load` off면 `init`과 그 뒤 `flush` 모두 0건, `cc_num`을 바꾼 뒤 같은 값도 나간다, 꺼진 슬롯 0건, `cc`의 바이트와 중복 제거, `bend`의 세 값, `pressure`, `flush`의 순서와 `Bank On` off, `Program On` off면 0건, `resend`는 값이 바뀔 때만, 범위 밖 값 자르기 | 전부 통과 |
| `m4l/tests/test_midi_build.py` | 머리가 `mmmm`, 파라미터 41개가 `params.json`과 같다, `midiin → midiout`, JS outlet 0이 다른 `midiout`으로, JS outlet 1 → `delay 20` → JS, `pgmout`·`ctlout`·`bendout`·`touchout`이 없다 | 전부 통과 |
| `m4l/ClaudeHub/hub.test.js` | 4.1절의 검사 순서와 오류 코드, 증명 값, 동시 요청 둘의 내보내기 순서(t1, m1, t2, m2), `hub.json`의 권한과 지우기(자기 `pid`일 때만), 두 번째 인스턴스가 열지 않는다 | 전부 통과 |
| `m4l/tests/test_hub_build.py` | 머리가 `aaaa`, `node.script hub.js`, node outlet 0 → `route target msg status`, outlet 0 → `prepend send` → `forward`, outlet 1 → `route send`의 오른쪽 outlet → 같은 `forward`, `forward`가 하나, node와 `forward` 사이에 `message` 상자가 없다, `udpreceive`·`send`·`s`가 없다 | 전부 통과 |

### 6.2 고칠 테스트

| 파일 | 7a | 7b | 7c |
|---|---|---|---|
| `test_plugin.py` `PROJECT_SKILLS` | `ableton-instruments` | `ableton-external` | - |
| `test_tools.py` | `device_catalog`의 `SAMPLES`에 `guide` | `SAMPLES["transport"]`를 `({"action": "stop"}, {"action": "stop"})`로, `UNBATCHABLE`에 `transport`, `test_batch_maps_tools_to_methods_and_labels_results`의 `transport` op를 `fire_scene`(`scenes.fire`)으로. `set_automation`과 `set_device`의 `SAMPLES`는 그대로 둔다(`re_enable`을 주지 않으면 bridge params가 지금과 같아야 한다). `EXPECTED_TOOL_COUNT`는 56 그대로 | `EXPECTED_TOOL_COUNT = 57`, `UNBATCHABLE`에 `max_send`, ask 집합에 `max_send`(324행 근처), `SAMPLES`에 `max_send` |
| `test_http_mode.py` | - | - | 202행의 ask 집합, 204행의 `56` |
| `agent/test/tools.test.ts` | 7 | 8 | - |
| `agent/test`의 정책 테스트 | - | - | `confirm`에 `max_send` |

단계마다 돌리는 명령: `cd mcp_server && uv run pytest`, `uv run --python 3.11 m4l/gen/build.py` → `uv run --python 3.11 --with pytest pytest m4l/tests`, `node --test m4l/AVRender/js/ m4l/AVSend/js/ m4l/ClaudePanel/js/ m4l/ClaudeMIDI/js/ m4l/ClaudeHub/`, `npm --prefix m4l/ClaudePanel/agent test`, `claude plugin validate .`.

### 6.3 Live 확인

구현자가 스크립트로 하는 것(Live가 켜져 있고 빈 세트일 때).

- `uv run --python 3.11 scripts/smoke_ext.py`(A0~A8, A4b~A4f, A10), `--midi`(B1~B5).
- 회귀: `scripts/smoke_live.py`, `scripts/smoke_sound.py`.
- `get_device`, `insert_device`, `load_browser_item`에 `guide`가 붙는지. Instrument Rack 프리셋 하나에 `chain_guides`가 붙는지.

3.5절의 MCP 변경 확인: `scripts/smoke_mcp.py`. `smoke_ext.py`는 bridge를 직접 부르므로 이 변경을 지나지 않는다. 첫 확인(2027-01-01)은 작업 세션의 임시 스크립트로 했고 그 스크립트는 레포에 없다. 같은 확인을 되풀이해야 하므로 레포에 둔다. 되풀이하는 때는 7b-2b 뒤, 7b-3 뒤(`--midi`), Live를 업데이트한 뒤다.

- MCP 서버를 프로세스 안에서 띄운다. `create_server()`와 `mcp.Client`를 쓴다(`mcp_server/tests/conftest.py`의 `client`와 같은 방식). bridge는 진짜 Live다(127.0.0.1:9890, `~/.config/ableton-cc/token`).
- 모든 조작을 MCP 도구로 부른다. 빈 세트 확인과 정리도 그렇다. bridge를 직접 부르지 않는다.
- `mcp` 패키지가 필요하다. 그래서 다른 smoke 스크립트와 달리 `mcp_server`의 환경에서 돈다. 실행 명령은 구현자가 정해 `CLAUDE.md`의 검증 명령에 적는다(예: `uv run --project mcp_server python scripts/smoke_mcp.py`. 이 예는 돌려 보지 않았다).
- 관례는 `smoke_ext.py`와 같다. 빈 세트가 아니면 묻는다(`--yes`로 건너뛴다). 임시 트랙 이름은 `CC_MCP_`로 시작한다. 템포를 60으로 두고 끝에 되돌린다. 자동화 클립을 두는 씬의 이름은 `CC_MCP_AUTO`다. 끝에 재생을 멈추고, 루프를 되돌리고, `CC_MCP_`로 시작하는 트랙과 씬을 지운다. 다른 것은 지우지 않는다. 줄마다 `[pass]`, `[fail]`, `[info]`를 찍고 끝에 개수를 찍는다. `[fail]`이 있으면 종료 코드가 1이다.
- `transport action=undo`를 쓴다(M1a, M1b, M9). 이 스크립트가 만든 임시 트랙에만 쓴다. `smoke_ext.py`의 A4f와 같은 방식이다. undo 앞에 `can_undo`를 보고, 정한 횟수를 넘기지 않는다.
- 이 방식은 Claude Code의 허락 확인, hook, 패널 정책을 지나지 않는다. 소리도 듣지 않는다. 그 둘은 아래 "사용자가 하는 것"에 있다.
- 순서는 아래 표대로다. M4, M1a, M1b를 먼저 한다. 그 뒤에 준비를 한다: `create_track`(`CC_MCP_Op`) → `insert_device Operator`. undo가 준비한 트랙까지 가지 않게 하려는 것이다.
- "재생 확인"은 3.3절 절차 6의 둘째~다섯째 줄이다(값을 세 번 읽는다).

| 번호 | 부르는 것 | 통과 기준 | 2027-01-01 |
|---|---|---|---|
| M4 `batch` 거부 | `batch [create_track, transport play]` | MCP 오류에 `ops[1]`과 `transport`가 있고 트랙 수가 그대로다 | 통과 |
| M1a 위치 쓰기의 undo | `create_track`(`CC_MCP_U1`) → `transport action=play position=8` → `transport action=stop` → 그 트랙이 없어질 때까지 `transport action=undo`(많아야 4번) | `[info]`: 누른 횟수에서 1을 뺀 수. 0이면 위치 쓰기가 단계를 더하지 않는다. 4번에도 남으면 그렇게 적고 트랙을 지운다. 결과대로 3.3절 절차 9를 고친다 | 하지 않았다 |
| M1b 루프 쓰기의 undo | `create_track`(`CC_MCP_U2`) → `set_session_state loop=<반대>` → `set_session_state loop=<원래>` → M1a와 같은 undo | `[info]`: 누른 횟수에서 1을 뺀 수를 2로 나눈 것이 루프 쓰기 하나의 단계 수다 | 하지 않았다 |
| M2 위치 | 멈춘 채 `transport action=play position=16`. 재생 중에 한 번 더 | 두 번 모두 `position.jumped`가 참이고 `time`이 16~18이다. 이어서 `get_session_state`의 `time`이 커진다 | 통과(`time` 16.30, 16.40) |
| M3 위치 0(앞부분) | 멈춘 채 `transport action=play position=0` | `jumped`가 참이고 `time`이 2보다 작다 | 통과(`time` 0.85) |
| M5 놓기와 고치기 | 3.3절 절차 2의 놓기 `batch`(Operator `Volume` 0 → 1, 8박, 16박에 복제) → 재생 확인 → 고치기 `batch`(1 → 0) → 재생 확인 | 놓기: `re_enable[0]`이 `called: false`, `automation_state: 1`이고 값이 커진다. 고치기: `before: 2`, `called: true`, `automation_state: 1`이고 값이 작아진다. 두 번 모두 `re_enable[0].param`이 `live_set `으로 시작한다 | 통과 |
| M9 undo | 고치기 `batch`를 한 번 더 보낸다(0 → 1로 뒤집는다) → `transport action=undo` 한 번 → 재생 확인 | 값이 작아진다(그 `batch`를 보내기 전의 방향). `[info]`: `automation_state` | 하지 않았다 |
| M7 `set_device` | `set_device {"Volume": {"norm": 0.5}}`(멈춘 채) → `get_device names=["Volume"]` → `set_device re_enable=["Volume"]` → 재생 확인. 그다음 `set_device params=... re_enable=...` | 쓴 뒤 `automation_state`가 2다. 다시 켠 결과가 `before: 2`, `called: true`, `automation_state: 1`이다. 값이 다시 움직인다. 함께 준 호출은 오류다 | 통과 |
| M7 `batch` | `set_device`로 다시 끈 뒤 `batch [set_device re_enable=["Volume"]]`. 새 트랙에서 `batch [create_track, insert_device, create_session_clip, set_automation re_enable=true, duplicate_clip_to_arrangement]` | 첫째: 결과가 `{path, re_enable: [{before: 2, called: true, automation_state: 1}]}`이다. 둘째: 모든 op가 `ok`이고 `re_enable[0].automation_state`가 1이다 | 통과 |
| M8 순서 | `batch` 없이 `set_automation re_enable=true`(올라가는 엔벨로프) → `duplicate_clip_to_arrangement` → `get_device names=["Volume"]` → 재생 확인 | 복제 뒤 `automation_state`가 1이고 값이 커진다 | 통과 |
| M6 믹서 | 같은 트랙, 같은 Session 클립에 `param="live_set tracks N mixer_device volume"`의 엔벨로프를 더 쓰고 같은 시작(16박)으로 다시 복제한다(`batch` 하나). 재생 확인 → 방향을 뒤집어 한 번 더 → 재생 확인. 값은 `lom_get`으로 읽는다 | M5와 같다. `[info]`: Operator `Volume`도 M8의 엔벨로프대로 계속 움직이는지와 그 `automation_state`(3.3절 절차 2의 [미검증]) | 통과(첫 확인에서 클립을 어떻게 두었는지는 적혀 있지 않다) |
| M10 `set_track` | M6 뒤에 `set_track volume_db=-6` → `lom_get`으로 `automation_state` → M6의 고치기 `batch`를 다시 보낸다 | `[info]`: 쓴 뒤의 상태(2로 본다). 고치기 뒤에 `automation_state`가 1이다. 결과를 열린 문제 12에 적는다 | 새 단계 |
| M11 번호 거부 | `batch [set_automation re_enable=true(M5의 클립), create_track]` | 오류에 `ops[1] (create_track)`과 `ops[0]`이 있고 트랙 수가 그대로다. 7b-2b 뒤에 통과해야 한다 | 새 단계 |
| M12 Simpler | 새 트랙에 `insert_device Simpler` → `get_device`의 파라미터 이름 목록 → `simpler_set_sample`(스크립트가 쓴 무음 wav, `playback_mode=1`) → 목록 → `playback_mode=2` → 목록 | `[info]`: 세 목록이 순서까지 같은지(경로는 파라미터 번호로 만든다). 다르면 `simpler_set_sample`을 `RENUMBERING`에 더한다(3.5절) | 새 단계 |
| M5 `--midi` | `--midi`를 줬을 때만. 새 MIDI 트랙에 `Claude MIDI`를 싣고 `CC 1`로 놓기 `batch`를 보낸다. 재생하지 않는다 | `re_enable[0].param`이 `live_set `으로 시작하고 `automation_state`가 1이다. 7b-3 뒤에 통과해야 한다 | 장치가 아직 없다 |

M1a, M1b, M9, M10, M12는 스크립트를 레포에 넣은 뒤 처음 돌릴 때 결과가 나온다. 결과는 `api-findings.md`의 "MCP 변경 확인" 절에 더한다.

사용자가 하는 것.

| 단계 | 할 일 | 통과 기준 |
|---|---|---|
| 7a | Serum 2에서 문서의 Configure 목록을 올린다. AU와 VST3 각각 | `get_device`에 그 이름들이 보인다. `name`, `class_name`, `class_display_name`을 `api-findings.md`에 적는다 |
| 7a | Configure한 장치를 지우고 다시 싣는다. 기본 설정으로 저장한 뒤 새로 싣는다. `.adg`로 저장한 뒤 싣는다 | 세 경우에 목록이 남는지 적는다(2.5절의 [미검증]) |
| 7a | `scripts/produce.sh`에서 Operator, Wavetable, Serum 2에 "컷오프 낮추고 어택 느리게" | 모델이 문서를 읽고 맞는 파라미터를 바꾼다. 소리가 그렇게 바뀐다 |
| 7b | `Claude MIDI` 뒤에 Live의 `MIDI Monitor`를 싣고 `--midi`를 돌린다 | CC 74가 올라가는 것, `Resend` 때 전체가 다시 나가는 것, 클립의 노트가 함께 지나가는 것이 보인다 |
| 7b | 값을 넣고 세트를 저장하고 다시 연다 | `Send On Load`가 on이면 켜진 값이 한 번 나간다. off면 아무것도 나가지 않는다 |
| 7b | 하드웨어(없으면 IAC Driver와 외부 MIDI 모니터)로 출력 채널을 `Ch. 2`로 | 채널 2로 나간다 |
| 7b | `produce.sh`에서 "패치 5번으로", "8마디 컷오프 스윕", "Arrangement 16마디에 스윕을 놓아줘", "그 스윕을 반대로 고쳐줘", "그 스윕 없애줘" | 하드웨어가 그대로 움직인다. 고칠 때 허락을 묻지 않는다. 없앨 때 모델이 Cmd+Z나 Live에서 지우는 길을 안내하고 `delete_clip`을 쓰지 않는다. `Claude MIDI` 트랙에서는 재생 확인을 하지 않고 그렇게 보고한다 |
| 7b | `--audio`(A9) | 3.1절 |
| 7b | M3의 나머지. Arrangement의 9마디를 눌러 둔 뒤 모델에게 `transport action=play`와 `transport action=play position=0`을 한 번씩 시킨다 | `play`만 했을 때의 `time`을 적는다. `position=0`은 `jumped`가 참이고 첫 박이 한 번만 들린다 |
| 7b | 허락. Claude Code, `produce.sh` 세션, 패널에서 `set_automation re_enable=true`가 든 `batch`와 `set_device re_enable=[...]`을 한 번씩 부르게 한다 | 세 곳 모두 허락을 묻지 않는다. `smoke_mcp.py`는 이것을 보지 못한다 |
| 7b | Cmd+Z. 모델이 놓기 `batch`를 보낸 직후 Live에서 Cmd+Z를 한 번 누른다 | Session 클립, 사본 클립, 자동화가 함께 없어진다(M9를 손으로 한 것) |
| 7c | M4L 장치에 `[r claude.test] → [print]`를 두고 `max_send target="claude.test" message=["hello", 1, 0.5]` | Max Console과 Live `Log.txt`(`bash scripts/live_log.sh`)에 `hello 1 0.5`가 찍힌다. 숫자 하나, 심벌 하나도 해 본다 |
| 7c | `Claude Hub`를 두 개 싣는다. 하나를 지운다 | 둘째에 `another Claude Hub is running`이 뜬다. 지운 뒤 5초 안에 남은 것이 열고 `max_send`가 된다 |
| 7c | `max_send`를 부를 때 | Claude Code와 패널이 모두 허락을 묻는다 |

## 7. 구현 순서

각 단계 뒤에 적힌 것이 통과해야 다음으로 간다.

1. **7a-1 형식.** `guides.py`, `SKILL.md`, `instruments/operator.md`, `test_instrument_guides.py`. → `uv run pytest tests/test_instrument_guides.py`. 사용자가 `operator.md`의 형식을 승인한다.
2. **7a-2 MCP.** `device_catalog`의 `guide`, `attach`(네 도구와 `batch`), `test_guides.py`, `INSTRUCTIONS` 6번 줄. → `cd mcp_server && uv run pytest`.
3. **7a-3 내장 악기 9개.** 하나씩 쓰고 테스트를 돌린다. → `test_instrument_guides.py`.
4. **7a-4 Serum 2.** `dump_plugin_catalog.py` → 사용자가 Configure → 덤프 → `serum-2.md`. Configure 목록은 덤프 전에 초안으로 사용자에게 준다. → 테스트, 6.3절의 7a 확인.
5. **7a-5 문서와 개수.** `ableton-sound-design` 24·45행, `CLAUDE.md`, README 세 개, 패널 `skills.ts`, `test_plugin.py`, `plugin.md`, 버전 0.3.0. → 6.2절의 명령 전부. Live에서 `guide` 확인.
6. **7b-1 probe.** `smoke_ext.py`의 A 단계. 끝났다(2027-01-01, 두 차례). A0, A1, A2, A4, A4b가 통과했다. A7은 출력 목록에 외부 포트가 없어 `[info]`로 끝났다. 결과는 `api-findings.md`에 있다.
7. **7b-2 MCP 변경.** 3.5절. `tools/_common.py`(`re_enable_automation`, `ToolSpec`) → `tools/session.py`(`transport`) → `tools/automation.py`, `tools/devices.py` → `tools/batch.py` → `tools/__init__.py`. 테스트는 `test_transport.py`, `test_reenable.py`, `test_tools.py`의 세 곳. → `cd mcp_server && uv run pytest`. 끝났다(2027-01-01). 637 passed, 9 skipped. Live에서 M2, M4, M5, M6, M7, M8과 M3의 앞부분이 통과했다. 결과는 `api-findings.md`의 "MCP 변경 확인" 절에 있다. undo 단계(지금의 M1a, M1b), M9, M3의 나머지, 허락 확인은 하지 않았다.
   - **7b-2b 뒤처리.** (1) `tools/session.py`의 `_play_from`: 오류 문구를 셋으로 나눈다(3.5절). (2) `tools/batch.py`: `RENUMBERING`과 `build_ops`의 거부, docstring 끝 문장(3.5절). (3) `test_transport.py`의 (7), `test_reenable.py`의 (15)~(20)(6.1절). (4) `scripts/smoke_mcp.py`(6.3절). → `cd mcp_server && uv run pytest`. Live에서 `smoke_mcp.py`를 돌린다. M1a, M1b, M9, M10, M12의 결과를 `api-findings.md`에 적는다. M1a와 M1b의 결과는 7b-4에서 스킬의 끝 보고 문구에 3.3절 절차 9대로 옮긴다. M9가 실패하거나 M12의 목록이 다르면 planner에게.
8. **7b-3 장치.** `claude_midi.py`, `params.json`, `midi.js`, 테스트, `NAMES`, `install.sh`. → m4l 테스트와 node 테스트. `install.sh`, `build_browser_index.py`, `smoke_ext.py --midi`, `smoke_mcp.py --midi`(6.3절 M5 `--midi`). B1이 실패하면 planner에게.
9. **7b-4 스킬과 문서.** `ableton-external/SKILL.md`(1~5, 7절), `ableton-sound-design` 66행, `CLAUDE.md` 규칙 2와 7, `INSTRUCTIONS` 2번과 4번 줄, README, `docs/ext-setup.md`, 패널(`skills.ts`, `prompt.ts`의 규칙 1과 5), 버전 0.3.1. 문구는 3.3절과 5절대로 쓴다. → 6.2절의 명령 전부. 6.3절의 7b 확인.
10. **7c-1 Hub.** `claude_hub.py`, `hub.js`, 테스트, `NAMES`(`forward`), `install.sh`. → m4l 테스트, `node --test m4l/ClaudeHub/`.
11. **7c-2 도구.** `hub_client.py`, `tools/max.py`, `TOOLS`, `register_all`, `batch` docstring, `test_hub_client.py`, 개수 테스트. → `cd mcp_server && uv run pytest`.
12. **7c-3 권한과 문서.** ask 세 곳, hook 문구, `CLAUDE.md` 예외, `INSTRUCTIONS`, README, `ableton-external` 6절, 패널 번들, 버전 0.3.2. → 6.2절의 명령 전부. 6.3절의 7c 확인.

## 8. 완료 기준

- 6.1절과 6.2절의 테스트가 모두 통과한다. `claude plugin validate .`가 통과한다.
- 악기 문서 11개가 있고 색인과 맞는다.
- `smoke_ext.py`의 A0, A1, A2, A4, A4b, B1~B5가 통과한다. A7은 외부 MIDI 포트가 출력 목록에 보이는 컴퓨터에서 통과한다. 보이지 않으면 끝나지 않은 것으로 `docs/progress.md`에 적는다. `[info]` 단계의 결과가 `api-findings.md`에 있다.
- `scripts/smoke_mcp.py`가 레포에 있고 6.3절의 M 단계가 모두 돌았다. 결과가 `api-findings.md`에 있다. M2, M3의 앞부분, M4, M5, M6, M7, M8, M9, M11은 통과해야 한다. M5 `--midi`는 7b-3 뒤에 통과해야 한다. M1a, M1b, M10, M12는 `[info]`이고, 결과가 3.3절 절차 9와 3.5절에 반영돼 있어야 한다.
- 6.3절에서 사용자가 하는 확인이 끝났거나, 끝나지 않은 것이 `docs/progress.md`에 이름으로 적혀 있다.
- 9절의 [미검증] 항목마다 결과가 `api-findings.md`에 있다.

## 9. 미검증 항목

7b probe로 확인이 끝난 것(12.4.17). 결과는 `api-findings.md`에 있다.

| 항목 | 검증 | 결과 |
|---|---|---|
| 복제한 Arrangement 클립의 엔벨로프가 재생 때 파라미터를 움직인다 | A2 | 움직인다 |
| 엔벨로프가 있는 파라미터에 `set_device`를 쓰면 자동화가 꺼지고 `re_enable_automation`으로 돌아온다 | A4 | 그렇다. `set_automation`도 끈다(A4b) |
| 엔벨로프만 든 클립을 복제하면 그 범위의 노트 클립이 바뀐다 | A5 | 없어진다 |
| `Clip.automation_envelopes`가 돌려주는 것 | A3 | 사본에는 엔벨로프가 없다 |
| 사본 클립을 지우면 자동화가 없어지는지 | A4c | 남는다 |
| 범위를 줄여 다시 복제하면 옛 자동화가 없어지는지 | A4d | 남는다 |
| 평평한 엔벨로프가 값을 묶는지 | A4e | 묶는다. 자동화는 남는다 |
| undo가 복제한 자동화까지 되돌리는지, 다시 켜기가 undo 단계를 만드는지 | A4f | 되돌린다. 만들지 않는다 |
| `Song.start_time`이 재생 시작 자리인지 | A10 | 아니다 |
| `CC Control`의 파라미터 목록 | A6 | 17개. CC 번호를 고르는 파라미터는 없다 |
| `External Instrument`의 MIDI To와 Audio From이 LOM에 없다 | A8 | 없다 |

7b-2의 Live 확인으로 끝난 것(12.4.17, MCP 서버를 프로세스 안에서 띄워 불렀다).

| 항목 | 검증 | 결과 |
|---|---|---|
| `transport action=play position`이 멈춘 채로도 재생 중에도 뛰는지 | M2 | 뛴다(`time` 16.30, 16.40) |
| 멈춘 채 `play position=0`이 위치를 다시 쓰지 않고 0박 근처에 있는지 | M3의 앞부분 | 그렇다(`time` 0.85) |
| `batch` 안의 `transport`를 MCP가 거부하는지 | M4 | 거부한다. 트랙이 생기지 않는다 |
| `automation.set` 결과의 `param`이 LOM 경로로 오는지(Live 장치, 믹서 볼륨) | M5, M6 | 온다 |
| 믹서 볼륨의 자동화가 `re_enable`로 다시 켜지는지 | M6 | 켜진다. 팬과 센드는 재지 않았다 |
| 멈춘 상태의 `set_device` 쓰기가 자동화를 끄는지, `set_device re_enable`이 켜는지 | M7 | 끈다. 켠다 |
| `set_automation re_enable=true`를 복제보다 먼저 해도 되는지 | M8 | 된다 |

아직 확인하지 않은 것.

| 항목 | 검증 | 실패하면 |
|---|---|---|
| 재생 위치 쓰기와 루프 쓰기가 undo 단계를 더하는지 | 6.3절 M1a, M1b(`smoke_mcp.py`) | 3.3절 절차 9의 Cmd+Z 횟수에 넣는다 |
| MCP `batch`와 그 뒤의 다시 켜기가 undo 한 단계인지 | 6.3절 M9(`smoke_mcp.py`), 사용자의 Cmd+Z | planner에게 |
| Arrangement에서 다른 자리를 골라 둔 뒤에도 `play`가 0박에서 시작하는지. `position=0`에서 첫 박이 한 번만 나는지 | 6.3절 M3의 나머지(사용자) | 설계는 그대로다. 결과만 적는다 |
| `re_enable`이 Claude Code, `produce.sh` 세션, 패널에서 허락을 묻지 않는지 | 6.3절의 사용자 확인 | 허락 목록 세 곳을 다시 본다. planner에게 |
| `Claude MIDI`의 파라미터에서도 `param`이 LOM 경로로 오는지 | 6.3절 M5 `--midi`(7b-3 뒤) | 모델이 `set_device re_enable`로 켠다(3.5절). 스킬에 그렇게 적는다 |
| `set_track`의 쓰기가 믹서 자동화를 끄는지 | 6.3절 M10 | 열린 문제 12의 문장을 고친다 |
| `simpler_set_sample`이 Simpler의 파라미터 목록을 바꾸지 않는지 | 6.3절 M12 | `RENUMBERING`에 더한다 |
| 믹서의 팬과 센드에서도 다시 켜기가 되는지 | M6을 `panning`과 `sends 0`으로 | 그 파라미터는 Arrangement 자동화를 하지 않는다고 스킬에 적는다 |
| 엔벨로프 둘을 쓴 클립을 복제하면 두 파라미터가 모두 움직이는지 | 6.3절 M6의 `[info]` | 한 트랙에는 한 범위에 파라미터 하나만 놓는다고 스킬에 적는다. planner에게 |
| 겹치는 범위에 다른 클립을 복제하면 먼저 놓은 파라미터의 자동화가 남는지 | 재지 않는다 | 겹치는 범위는 하지 않는다(지금과 같다) |
| 단독 호출의 `re_enable`이 `"true"`나 `1`을 참으로 바꾸는지 | `test_reenable.py`의 (22) | 설계는 그대로다. 결과만 적는다 |
| 다른 범위에 자동화가 있는 파라미터에 엔벨로프를 쓰면 상태가 2가 되는지 | M5 뒤에 32박에 새 범위를 놓고 `re_enable[0].before`를 본다 | 절차는 그대로다 |
| 같은 시작에서 더 긴 클립을 복제하면 옛 범위가 모두 바뀌는지 | 3.3절 절차 2 | 늘리지 않는다를 규칙에 더한다 |
| Session 클립에만 엔벨로프가 있는 파라미터의 `automation_state`가 0인지 | `set_automation` 뒤, 복제 전에 읽는다 | 절차 1의 "0이 아니면 자동화가 있다"를 고친다 |
| Session 클립이 재생 중일 때 `set_device`가 그 엔벨로프를 끄는지 | B3에서 클립을 실행한 채 쓰고 읽는다 | 스킬 4절에 적는다 |
| `align_start=false`로 쓰면 자동화가 꺼지지 않는지 | A4b를 `align_start=false`로 | 쓰지 않는다(지금과 같다) |
| 사본이 노트 클립의 일부만 덮을 때 나머지가 남는지 | A5를 길이가 다른 클립으로 | 범위를 노트 클립과 같게 잡는다(지금과 같다) |
| Arrangement 루프가 켜진 채 재생 확인이 되는지 | 루프를 켜고 절차 6 | 끄고 한다(지금과 같다) |
| Live에서 Delete Automation으로 자동화가 지워지는지 | 사용자가 한 번 해 본다 | 끝 보고 문구를 고친다 |
| 생성한 `midi_effect` `.amxd`가 MIDI 트랙에 실리고 파라미터가 LOM에 보인다 | B1 | planner에게(대안은 Remote Script를 바꾼다) |
| M4L 파라미터의 엔벨로프가 재생 때 값을 움직이고 패치에 닿는다 | B3, 사용자의 MIDI Monitor | planner에게 |
| `set_automation`의 `align_start`가 `Claude MIDI` 값을 바로 바꾼다 | B4 | 스킬 문구를 뺀다 |
| MIDI 트랙 출력 라우팅에 하드웨어 포트와 채널이 나오고 `set_track_routing`으로 쓰인다 | A7(12.4.17 실행에서는 외부 포트가 목록에 없었다) | 사용자가 환경설정에서 포트의 Track 출력을 켠다. 그래도 안 되면 planner에게 |
| 오디오 클립의 엔벨로프가 Arrangement로 따라간다 | A9(`--audio`, 아직 돌리지 않았다) | 오디오 트랙은 하지 않는다 |
| `midiout` 두 개가 함께 나간다. 리스트 하나가 메시지 하나다 | 사용자의 MIDI Monitor | 통과 경로를 빼고 제어 트랙만 쓴다 |
| 트랙 출력 채널이 장치의 채널 1을 바꾼다 | 사용자(하드웨어나 IAC) | 장치에 `Channel` 파라미터를 더할지 planner에게 |
| `External Instrument` 앞에 둔 `Claude MIDI`의 CC와 Program Change가 그 장치의 MIDI To로 나간다(이때는 트랙 출력 라우팅이 쓰이지 않는다) | 사용자(하드웨어나 IAC) | "같은 트랙" 구성에서 `External Instrument`를 빼고 제어 트랙 구성만 권한다 |
| 세트를 열 때 저장된 값이 `init` 전에 들어온다 | 사용자(저장 후 다시 열기) | `delay`를 늘리거나 planner에게 |
| 플러그인의 이름이 `class_display_name`과 `name` 중 어디에 오는지, VST3의 `class_name` | 7a Serum 2 확인 | `guide_for`의 비교 대상을 고친다 |
| Configure 목록이 인스턴스마다 따로인지, 기본 설정이나 `.adg`로 남는지 | 7a Serum 2 확인 | 스킬에 "인스턴스마다 사용자가 올린다" |
| `forward`가 `route`를 지난 메시지를 요소 그대로 전한다 | 사용자(`[r claude.test]`) | 열린 문제 3의 `messnamed`로 planner에게 |
| `node.script`가 장치 폴더의 `hub.js`를 찾는다 | 사용자(상태 줄) | `Claude Panel`과 같은 폴더 구성을 다시 본다 |

## 10. 열린 문제

계획의 결정은 바꾸지 않았다. 아래는 다르게 판단한 점과 사용자가 정할 것이다.

1. **probe 순서.** 계획은 `smoke_ext.py`를 7b-A 구현 앞에 둔다. 그런데 probe 두 항목(생성한 MIDI 이펙트가 실리는지, M4L 파라미터 엔벨로프)은 `Claude MIDI`가 있어야 한다. 그래서 스크립트를 두 번에 나눴다. 계획의 대안 갈림(안 열리면 planner에게)은 그대로다.
2. **오디오 트랙의 빈 자동화 클립.** 지금 메서드로는 Session 오디오 클립을 만들 수 없다. "Remote Script는 바꾸지 않는다"를 지키면 A9는 사용자가 클립을 놓아야 하고, 오디오 트랙에는 이미 있는 클립에만 엔벨로프를 쓸 수 있다. `handlers/lom.py`의 `CALL_ALLOWLIST`에 `ClipSlot.create_audio_clip` 한 줄을 더하면 풀린다([미검증] 12.4에 이 메서드가 있는지). 사용자 결정이 필요하다.
3. **`forward`와 `messnamed`.** `forward`는 `send <이름>`으로 목적지가 바뀐다. 설계는 세 군데에서 막았다. `v8.codebox`의 `messnamed(target, ...)`를 쓰면 목적지 상태가 없어서 이 위험이 없다. 계획이 `forward`로 정했으므로 바꾸지 않았다. `forward` 확인이 실패하면 이쪽으로 바꾸기를 권한다.
4. **토큰 전송.** 계획대로 증명을 확인한 뒤 토큰을 `Authorization`에 실어 보낸다. 토큰을 아예 보내지 않고 요청 본문의 HMAC을 보내는 방법이 더 좁다. 계획의 문장이 "토큰을 보내기 전에 확인"이라서 바꾸지 않았다.
5. **문자열 허용 문자.** 계획은 `;`와 `,`를 거부한다고만 했다. 설계는 허용 문자 목록을 써서 공백과 한글도 거부한다. 공백이 든 문자열(파일 경로 등)을 보내야 하면 사용자가 알려 주어야 한다.
6. **`Claude MIDI` 파라미터.** 계획의 파라미터 목록은 제안이었다. 설계는 `Program On`, `Bank On`, `Send On Load`를 더했고 Pitch Bend를 −1~1로 했다. 세트를 열 때 CC 16개가 0으로 나가 신스가 조용해지는 일을 막으려는 것이다.
7. **랙의 추가 읽기.** `_compact_chain`에 `class_name` 한 필드를 더하면 추가 읽기 8번이 없어진다. Remote Script를 바꾸는 일이라 하지 않았다.
8. **버전.** 계획은 7c에서 버전을 다시 정한다고 했다. 설계는 `plugin.md` 12절대로 단계마다 올린다(0.3.0, 0.3.1, 0.3.2). 세 단계를 한 번에 올린다면 0.3.0 하나로 충분하다.
9. **플러그인 디렉터리 등록.** `.amxd` 2개와 `catalog/plugins/*.json`이 늘어난다. Anthropic 플러그인 디렉터리에 등록할 때 걸릴 수 있는 파일(256 KiB를 넘는 파일, 바이너리)이 더 늘어난다. 등록을 정할 때 함께 본다.
10. **하드웨어 문서.** 하드웨어 신스의 CC 표는 같은 형식(종류 `hardware`)으로 나중에 더한다. 이름 대조 대상이 `Claude MIDI`의 슬롯 번호이므로 테스트 규칙을 그때 정한다.
11. **`batch` 안의 `transport`.** MCP 표는 `batch` 안의 `transport play`를 허용했지만 bridge는 `session.transport`를 `batch`에서 거부한다(3.5절). 전부터 있던 어긋남이다. 3.5절에서 MCP 쪽을 bridge에 맞췄고 구현됐다(M4). bridge를 고쳐 `batch` 안의 재생을 허용하는 길은 Remote Script를 바꾸므로 하지 않았다.
12. **`set_track` 뒤의 믹서 자동화.** 볼륨 자동화가 있는 트랙에 `set_track volume_db`를 쓰면 그 자동화가 꺼질 것으로 본다([미검증] `set_track`으로는 재지 않았다. 믹서 볼륨에 `align_start`가 값을 쓰자 상태가 2가 됐고(M6), 멈춘 상태의 `set_device` 쓰기도 껐다(M7). 확인: 6.3절 M10). `mix-check`가 이 쓰기를 한다. 허락 없이 다시 켜는 인자는 `set_automation`과 `set_device`에만 있다. 믹서 쪽은 엔벨로프를 다시 쓰거나 `lom_call`(허락을 묻는다)을 써야 한다. `set_track`에도 `re_enable`을 더할지는 사용자가 정한다. 결정 22가 두 도구를 짚었으므로 넣지 않았다.
13. **0박 재생.** `play`는 0박에서 시작하고 위치는 재생 중에만 쓸 수 있다. MCP에서 고치면 요청 하나(0.3~0.4초)만큼 0박 쪽이 재생된다. Remote Script의 `session.transport`가 `start_playing` 다음 tick에 위치를 쓰면 이 시간이 tick 하나로 줄 것으로 본다([미검증]). Remote Script를 바꾸는 일이라 하지 않았다. `Claude MIDI` 트랙의 재생 확인을 기본으로 되돌리려면 이 길이 필요하다.
14. **요청 하나의 시간.** 12.4.17에서 요청 하나가 0.3~0.4초 걸렸다. 전에 적은 값은 약 100 ms였다. 까닭을 확인하지 않았다. 3.3절 절차 6의 "3초"와 3.5절의 "약 0.4초"가 이 값에 기댄다. 빨라지면 두 곳을 고친다.
15. **`batch` 뒤의 다시 켜기가 쓰는 경로.** 다시 켜기는 `batch`가 끝난 뒤 경로로 파라미터를 찾는다. 그 사이에 번호가 바뀌면 다른 파라미터를 가리킨다. `batch` 안의 op는 MCP가 막았다(3.5절의 `RENUMBERING`). 사용자가 그 1초 안에 Live에서 트랙을 옮기는 경우는 막지 못한다. bridge가 `batch` 안에서 `re_enable_automation`을 받으면 이 틈이 없어진다. Remote Script를 바꾸는 일이라 하지 않았다.
