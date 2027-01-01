# Phase 7a 확장 설계: 내장 장치 전체의 문서 (악기, 오디오 이펙트, MIDI 이펙트)

작성: fable-planner, 2027-01-01. 구현: Opus 5.6(high) 여러 개. 기준: Live 12.4.17, bridge 0.3.0(바꾸지 않는다), MCP 서버 0.3.0, 도구 56개(그대로).
산출물: 장치 문서 75개(이미 있는 악기 문서 10개와 합쳐 85개), 색인 `INDEX.md`, 다시 만든 `catalog/devices.json`, `scripts/smoke_guides.py`.
목표: 모델이 Live에 딸려 오는 모든 악기와 이펙트의 파라미터 이름, 뜻, 쓰는 법을 문서로 확인하고 쓴다. "모든"은 테스트가 지킨다.

사용자 요청(2027-01-01): "Ableton에 있는 모든 내장악기와 모든 내장 이펙터들의 매뉴얼을 확인하고, 사용 방법과 방법들을 알고 tool을 사용할 수 있도록 만들어줘."

이 문서는 `docs/design/phase-7.md`의 2.1, 2.3, 2.4, 2.6절(색인 자리, 행 형식, `guide`를 붙이는 규칙, 테스트)을 아래대로 바꾼다. `phase-7.md` 자체는 고치지 않는다. 2.2절(악기 문서 형식), 2.5절(플러그인), 2.7절(출처 규칙)은 그대로 잇는다. Live가 꺼진 상태에서 썼다. Live에서 확인할 것은 [미검증]으로 적고 13절에 모았다.

## 0. 핵심 결정

근거로 쓴 사실(레포와 매뉴얼에서 확인했다).

- `catalog/devices.json`(12.4.6)에는 장치 65개가 있다. `scripts/dump_device_catalog.py`는 이름 목록을 코드에 적어 두고 쓴다(`INSTRUMENTS`, `MIDI_EFFECTS`, `AUDIO_EFFECTS`).
- `catalog/browser_index.json`(12.4.6)의 `instruments`, `audio_effects`, `midi_effects` 루트에는 맨 위 단계의 `device: true` 항목이 85개 있다(23, 47, 15).
- 둘의 차이. 브라우저에만 있는 것 21개: `Drum Sampler`, `Auto Pan-Tremolo`, `CC Control`, 그리고 Max for Live 장치 18개. 카탈로그에만 있는 것 1개: `Frequency Shifter`.
- Live 12 매뉴얼의 장: 26 "Instrument, Drum and Effect Racks", 30 "Live Audio Effect Reference"(30.1 Amp ~ 30.42 Vocoder, 42개. `Auto Pan-Tremolo`가 30.3이고 `Frequency Shifter`는 없다), 31 "Live MIDI Effect Reference"(8개. `CC Control`이 31.2다), 32 "Live Instrument Reference"(`Drum Sampler`가 32.4다), 34 "Max for Live Devices"(18개. 브라우저의 M4L 18개와 이름이 모두 같다).
- `CC Control`은 `insert_device`로 실린다(`MidiCcControl`, 17개. `api-findings.md` A6). M4L 장치는 `insert_device`로 실리지 않고 `browser.load`로 실린다. 실리면 `live.*` 파라미터가 LOM에 보인다(`api-findings.md` Phase 4의 AV 장치, 7b의 B1).
- `get_session_overview`와 `get_mixer_snapshot`은 장치를 이름으로만 돌려준다(`handlers/session.py`). `get_track`은 `class_name`을 준다.
- 기존 악기 문서는 되풀이되는 파라미터를 줄이지 않고 이름을 모두 적는다(`operator.md`의 `A Coarse`, `B Coarse`, `C Coarse`, `D Coarse`).

정한 것.

1. **범위는 브라우저의 세 분류에 보이는 장치 85개다.** 네이티브 67개와 M4L 18개다. M4L 18개를 넣는 근거: 사용자의 브라우저에서 내장 장치와 같은 자리에 있고, 공식 매뉴얼 34장이 다룬다. M4L 묶음(M)은 맨 나중에 하고, 카탈로그 덤프가 안 되는 장치만 제외 목록으로 옮긴다(사용자가 정할 것 1).
2. **`Frequency Shifter`는 문서를 쓰지 않는다.** Live 12 매뉴얼과 브라우저에 없는 옛 장치다. 제외 목록의 첫 항목이다. 카탈로그에는 남긴다(14절).
3. **스킬을 새로 만들지 않고 이름도 바꾸지 않는다.** `ableton-instruments` 안에 둔다. 설명과 제목만 "장치"로 넓힌다. 스킬 수(7), 패널 `SKILL_NAMES`(7), `PROJECT_SKILLS`는 그대로다(사용자가 정할 것 2).
4. **폴더는 셋이다.** `instruments/`(그대로), `audio-effects/`, `midi-effects/`. 문서 이름(slug)은 세 폴더를 통틀어 하나뿐이다.
5. **색인은 `SKILL.md`에서 `INDEX.md`로 옮긴다.** 85행이 `SKILL.md`에 있으면 스킬을 읽을 때마다, 패널 번들에도 그만큼 실린다. `SKILL.md`에는 분류별 문서 이름만 세 줄로 남긴다. MCP 서버와 테스트는 `INDEX.md`를 읽는다.
6. **색인 행에 `분류` 칸을 더하고 종류에 `m4l`을 더한다.** M4L 장치는 `class_name`이 모두 같아서(`MxDevice...`) 플러그인처럼 이름으로 찾는다.
7. **문서 형식은 셋이고 테스트가 색인에서 정한다.** 악기(지금 형식 그대로), 이펙트(`## 쓰임새` 한 절을 더한다), 구조(랙 넷과 External 둘: `## 구조`, `## 도구로 하는 일`, `## 절차`). 문서에 형식을 적는 줄은 두지 않는다. 짧은 형식은 따로 두지 않는다. 절은 같고 행 수만 준다.
8. **되풀이 표기를 새로 만들지 않는다.** `1 Frequency A`, `2 Frequency A`, …처럼 이름을 모두 적는다. 모델이 이름을 글자 그대로 베끼는 규칙을 지키려는 것이다(`A Fix On `처럼 끝에 공백이 있는 이름도 있다). 이름이 195개인 `operator.md`가 이 방식으로 20000자 안에 있다. 테스트의 이름 대조는 지금 방식 그대로다. [미검증] 가장 큰 새 문서(Impulse 164개)가 20000자 안에 드는지. 넘으면 뜻 칸을 줄이고, 그래도 넘으면 작업자가 보고하고 planner가 정한다.
9. **새 문서는 카탈로그의 파라미터를 전부 다룬다.** `Device On`만 빼고 모든 이름이 기능 표에 있어야 한다. 이미 있는 악기 문서 10개는 지금 비율을 하한으로 고정하고 이번에 고치지 않는다(6절).
10. **`guide`를 붙이는 도구는 늘리지 않는다.** `get_device`, `insert_device`, `load_browser_item`, `get_track`, `batch` 그대로다. `get_session_overview`와 `get_mixer_snapshot`에는 붙이지 않는다(이름만 있어서 붙이려면 Remote Script를 바꿔야 하고, 가장 자주 읽는 결과가 길어진다).
11. **랙의 `chain_guides`는 이름으로 먼저 찾는다.** 지금 규칙은 체인에서 문서가 있는 첫 장치에서 멈춘다. 이펙트에 문서가 생기면 `[Arpeggiator, Operator]` 체인에서 Arpeggiator만 나오고 Operator가 빠진다. 그래서 체인의 장치 이름을 색인의 삽입 이름과 맞추고(읽기 0번), 악기를 못 찾은 Instrument Rack 체인만 `lom.get`으로 더 읽는다(4.3절).
12. **카탈로그의 이름 목록은 Live의 브라우저에서 얻는다.** 코드에 적어 둔 목록은 없앤다. `devices.insert`가 거부하면 `browser.load`로 싣는다. 항목에 싣는 방법(`via`)을 적는다(5절).
13. **문서를 쓰는 작업자는 Live를 만지지 않는다.** Live는 하나이고 임시 트랙을 만들면 트랙 번호가 밀린다. 카탈로그 만들기(X0)와 Live 확인(X4)은 한 작업자가 차례로 한다.
14. **Live 확인은 `scripts/smoke_guides.py`가 한다.** 문서마다 장치를 싣고, 파라미터 이름이 카탈로그와 같은지 보고, 레시피를 `devices.set`으로 써 본다. 통과는 "거부 없이 들어갔다"이다. 소리는 사용자가 확인한다(7절).
15. **규칙 문구를 "악기"에서 "장치"로 넓힌다.** 문서는 장치마다 세션에 한 번 읽는다(10절).
16. **Remote Script와 도구 수는 그대로다.** 바꾸는 코드는 `guides.py`, `catalog.py`(로컬 인덱스를 먼저 읽는다), `tools/devices.py`(`device_catalog`의 `via`), docstring, 스크립트 셋, 테스트다.
17. **레포의 `catalog/browser_index.json`은 공개용이다(2027-01-01 보완).** 이 저장소는 공개다. 이 파일을 쓰는 코드는 언제나 거른다. `user_library`는 이 프로젝트가 설치하는 장치만 남기고, `plugins`, `samples`, `packs`, `user_folders` 루트는 넣지 않는다. 거르지 않은 인덱스는 레포 밖 `~/.config/ableton-cc/browser_index.json`에만 쓰고, MCP 서버는 그 파일이 있으면 그것을 쓴다(5.1절). 사용자 답을 기다리지 않고 "제외"가 기본이다.

사용자가 정할 것(답이 없으면 권장안대로 간다).

| # | 정할 것 | 권장안 | 답이 없을 때 |
|---|---|---|---|
| 1 | M4L 장치 18개(34장)를 넣을지 | 넣는다. 묶음 M으로 맨 나중에 | 넣는다. M을 시작하기 전까지 뺄 수 있다. 빼면 18개가 제외 목록으로 간다 |
| 2 | 스킬 이름을 `ableton-devices`로 바꿀지 | 이번에는 바꾸지 않는다. `phase-7.md`와 README의 슬래시 명령이 이 이름을 쓴다. 바꾼다면 7b, 7c가 끝난 뒤 한 번에 한다 | 바꾸지 않는다 |
| 3 | 플러그인 버전 | 병합할 때의 값에서 patch를 하나 올린다(지금 0.3.0이면 0.3.1). `phase-7.md`가 7b에 0.3.1, 7c에 0.3.2를 적어 두었으므로 먼저 들어가는 쪽이 0.3.1을 쓰고 나머지가 하나씩 밀린다 | 권장안대로. 숫자는 병합하는 사람이 정한다 |
| 4 | 이미 있는 악기 문서 10개도 파라미터를 전부 다루게 고칠지 | 이번에는 하한만 고정한다 | 고치지 않는다 |
| 5 | 형식 예시(`compressor.md`, `audio-effect-rack.md`)를 사용자가 승인할지 | coordinator가 검토하고 사용자에게는 경로만 알린다. 56개가 넘는 문서를 기다리게 하지 않는다 | coordinator 검토로 간다 |
| 6 | `main`에 이미 올라간 인덱스(12.4.6)의 개인 항목(`user_library` 31개, `plugins` 42개)을 지울지 | 지금 파일에서는 지운다. X0에서 거른 인덱스로 바꾸면 HEAD에서 사라진다. git 기록에는 남는다. 기록을 다시 쓰는 일(force push)은 하지 않는다 | 권장안대로. 기록까지 지우려면 사용자가 따로 말한다. 이 작업에서는 아무도 기록을 다시 쓰지 않는다 |
| 7 | 공개 인덱스에 설치한 팩의 프리셋 이름(`sounds`, `drums`, 장치 분류 루트 안)이 남는 것 | 남긴다. Ableton이 배포한 이름이고 사용자가 지은 이름이 아니다. 이 루트들을 비우면 새로 설치한 사용자의 `browser_search roots=["sounds"]`가 아무것도 찾지 못한다(Live로 넘어가는 길이 없다). 팩과 기본 라이브러리를 가르려면 `browser.list`가 `BrowserItem.source`를 돌려줘야 하고, 그것은 Remote Script를 바꾸는 일이다 | 남긴다 |

## 1. 파일 배치

```
.claude/skills/ableton-instruments/SKILL.md               변경: 설명, 제목, 1~5절 (2.1절)
.claude/skills/ableton-instruments/INDEX.md               신규: 색인 표와 제외 표 (2.2절)
.claude/skills/ableton-instruments/instruments/<slug>.md  신규 13개 (묶음 S 5개, M 8개). 기존 10개는 X0 뒤 이름만 맞춘다
.claude/skills/ableton-instruments/audio-effects/<slug>.md  신규 47개
.claude/skills/ableton-instruments/midi-effects/<slug>.md   신규 15개
.claude/skills/ableton-sound-design/SKILL.md              변경: 12행, 45행 (10.4절)
.claude/skills/ableton-mix/SKILL.md                       변경: 33행 (10.4절)
catalog/devices.json                                      다시 생성 (12.4.17)
catalog/browser_index.json                                다시 생성: 공개용으로 거른 것만 (5.1절)
scripts/dump_device_catalog.py                            변경 (5절)
scripts/build_browser_index.py                            변경: 기본은 로컬 파일, --public은 걸러서 레포 파일 (5.1절)
mcp_server/src/ableton_cc/catalog.py                      변경: 로컬 인덱스를 먼저 읽는다, index_info의 file (5.1절)
mcp_server/tests/conftest.py, test_catalog.py, test_browser_tools.py   변경: ABLETON_CC_LOCAL_INDEX, 로컬 우선, file (5.1절)
scripts/smoke_guides.py                                   신규 (7절)
mcp_server/src/ableton_cc/guides.py                       변경 (4절)
mcp_server/src/ableton_cc/tools/devices.py                변경: device_catalog의 via·browser, docstring (4.4절, 10.2절)
mcp_server/src/ableton_cc/tools/browser.py, tracks.py     변경: docstring의 "instrument guide", browser_search의 첫 줄 (10.2절)
mcp_server/src/ableton_cc/server.py                       변경: INSTRUCTIONS 6번 줄 (10.2절)
mcp_server/tests/test_instrument_guides.py                변경 (6.1절)
mcp_server/tests/test_guides.py                           변경 (6.2절)
mcp_server/tests/test_catalog_sources.py                  신규 (6.3절)
m4l/ClaudePanel/agent/src/skills.ts, prompt.ts            변경: 주석 한 줄, 설명 한 줄 (10.5절)
CLAUDE.md, README.md, README.ko.md, README.ja.md          변경 (10.1절, 10.3절)
docs/design/plugin.md                                     변경: 12절에 한 줄 (10.6절)
docs/api-findings.md, docs/progress.md                    변경: X0와 X4의 결과
mcp_server/pyproject.toml, .claude-plugin/plugin.json     변경: 버전 (사용자가 정할 것 3)
```

파일 이름 `test_instrument_guides.py`와 `instruments/`는 그대로 둔다. Remote Script, `hooks/`, 허락 목록, `test_plugin.py`의 `PROJECT_SKILLS`, 패널 `tools.test.ts`의 개수는 바뀌지 않는다.

## 2. 스킬과 색인

### 2.1 `SKILL.md`

- `description`: `Live 내장 악기·오디오 이펙트·MIDI 이펙트마다 파라미터 이름과 뜻을 매뉴얼 기준으로 정리한 장치 문서. 장치(Operator, Compressor, EQ Eight 등)의 파라미터를 set_device나 set_automation으로 바꾸기 전에 읽는다. "컷오프 낮춰줘", "컴프 어택 느리게", "리버브 길게", "이 신스 소리 바꿔줘"처럼 특정 장치의 값을 만지는 요청이면 쓴다.`
- 제목: `# Ableton 장치 문서`.
- `## 1. 규칙`: "악기"를 "장치"로 바꾼다. 두 줄을 더한다. "같은 세션에서 이미 읽은 문서는 다시 읽지 않는다." "문서의 `싣기` 줄이 `load_browser_item`이면 `insert_device`로 싣지 않는다. `device_catalog device="<삽입 이름>"`의 `browser` 값을 쓴다."
- `## 2. 문서 목록`: 색인 표를 지우고 아래 세 줄만 둔다. 이름은 `INDEX.md`와 같아야 한다(테스트). 그 아래에 "색인은 `INDEX.md`에 있다. MCP 서버가 읽는다. 목록에 없는 장치(플러그인, 사용자의 M4L 장치, `INDEX.md`의 제외 표)는 `device_catalog`와 `get_device`로 이름을 확인하고 쓴다."

```
- 악기: `analog`, `collision`, ...
- 오디오 이펙트: `amp`, `audio-effect-rack`, ...
- MIDI 이펙트: `arpeggiator`, `cc-control`, ...
```

- `## 3. 공통 규칙`: 지금 줄을 두고 네 줄을 더한다.
  - 같은 기능이 이펙트마다 다른 이름이다. 예는 문서가 다 쓰인 뒤 카탈로그에서 고른다(카탈로그에서 확인한 것: EQ Three는 `GainLo`, `FreqLo`이고 EQ Eight는 `1 Gain A`, `1 Frequency A`다. `ableton-sound-design`에 적혀 있는 것: Echo는 `Dry Wet`, Delay는 `Dry/Wet`).
  - 리턴 트랙의 이펙트는 Dry/Wet을 100 %로 둔다. 문서 `## 쓰임새`의 `Dry/Wet` 줄에 그 장치의 이름이 있다.
  - 랙은 매크로보다 체인 안의 장치에 쓴다. `chain_guides`의 `device` 경로가 그 장치다. 랙 문서(`instrument-rack`, `drum-rack`, `audio-effect-rack`, `midi-effect-rack`)에 체인과 패드를 다루는 절차가 있다.
  - M4L 모듈레이터(LFO, Envelope Follower, Shaper 등)가 무엇을 움직일지는 장치 화면의 Map 버튼으로 사용자가 정한다.
- `## 4. 문서 형식`: 3절의 요약(형식 셋과 절 이름).
- `## 5. 문서 추가 절차`: 지금 절차에서 "색인에 행을 더한다"를 "`INDEX.md`에 행을 더하고 `SKILL.md` 2절의 목록에 이름을 더한다"로 바꾼다.

### 2.2 `INDEX.md`

제목 한 줄, 설명 두 줄, 표 둘이다. 형식은 고정이다.

```
## 색인

| 키 | 종류 | 분류 | 삽입 이름 | 문서 |
|---|---|---|---|---|
| `Operator` | live | instrument | `Operator` | `operator` |
| `Compressor2` | live | audio_effect | `Compressor` | `compressor` |
| `MidiArpeggiator` | live | midi_effect | `Arpeggiator` | `arpeggiator` |
| `LFO` | m4l | audio_effect | `LFO` | `lfo` |

## 제외

| 삽입 이름 | 이유 |
|---|---|
| `Frequency Shifter` | Live 12 매뉴얼과 브라우저에 없는 옛 장치다. `Shifter`가 대신한다 |
```

- `키`: `live`면 `class_name`. `m4l`과 `plugin`이면 브라우저의 이름이다(`m4l`은 삽입 이름과 같다).
- `종류`: `live`, `m4l`, `plugin`, `hardware`.
- `분류`: `instrument`, `audio_effect`, `midi_effect`. 카탈로그의 `type`과 같다. 폴더는 `instruments`, `audio-effects`, `midi-effects`다.
- `문서`: 삽입 이름을 소문자로 바꾸고 글자와 숫자가 아닌 것을 `-`로 바꾼 것이다(`EQ Eight` → `eq-eight`, `Auto Pan-Tremolo` → `auto-pan-tremolo`, `DS HH` → `ds-hh`). 플러그인은 지금처럼 따로 정한다.
- 색인 행의 정규식: ``^\| `([^`]+)` \| (live|m4l|plugin|hardware) \| (instrument|audio_effect|midi_effect) \| `([^`]+)` \| `([a-z0-9-]+)` \|$``.
- 제외 행의 정규식: ``^\| `([^`]+)` \| ([^|]+) \|$``. 색인 행은 이 식에 맞지 않는다(칸 수가 다르다).
- X1에서 8절의 85행을 한 번에 넣는다. 파일이 아직 없는 행은 `guide_for`가 `None`을 돌려주므로 서버는 그대로 돈다(`test_guides.py`의 `ghost`가 이 경우다).
- 플러그인 문서(`phase-7.md` 7a-4의 Serum 2)도 이제 `SKILL.md`가 아니라 이 표에 5칸으로 넣는다: ``| `Serum 2` | plugin | instrument | `Serum 2` | `serum-2` |``. 파일은 `instruments/serum-2.md`다. `SKILL.md` 2절의 목록에도 이름을 더한다.

## 3. 문서 형식

형식은 색인에서 정해진다.

| 형식 | 대상 | 절(순서 고정) |
|---|---|---|
| 악기 | 분류가 `instrument`이고 구조 대상이 아닌 것 | `식별`, (`Configure에 올릴 파라미터`), `신호 흐름`, `기능 → 파라미터`, `헷갈리는 이름`, `레시피`, `한계` |
| 이펙트 | 분류가 `audio_effect`나 `midi_effect`이고 구조 대상이 아닌 것 | `식별`, `쓰임새`, `신호 흐름`, `기능 → 파라미터`, `헷갈리는 이름`, `레시피`, `한계` |
| 구조 | 키가 `InstrumentGroupDevice`, `DrumGroupDevice`, `AudioEffectGroupDevice`, `MidiEffectGroupDevice`, `ProxyInstrumentDevice`, `ProxyAudioEffectDevice` | `식별`, `쓰임새`, `구조`, `도구로 하는 일`, `기능 → 파라미터`, `헷갈리는 이름`, `절차`, `한계` |

`phase-7.md` 2.2절의 표 규칙(이름은 백틱, 쉼표와 공백으로 나누기, `없음`, 4칸, `|` 금지, `[미검증]`)은 모든 형식에 그대로다. 더하는 규칙.

- `## 식별`: `키`, `종류`, `버전`, `출처`, `확인한 날`. 카탈로그의 `via`가 `load_browser_item`인 장치는 `- 싣기: load_browser_item`을 더한다(테스트). 나머지는 이 줄을 쓰지 않는다.
- `## 쓰임새`(이펙트와 구조): 아래 네 줄이 이 순서로 있다. 각 한두 문장이다.
  - `- 쓰는 곳:` 무엇을 하려고 쓰는 장치인지.
  - `- 놓는 자리:` 트랙에 직접 넣는지 리턴에 두는지, 다른 장치의 앞인지 뒤인지. MIDI 이펙트는 악기 앞이다.
  - `- 레벨:` 이 장치가 음량을 바꾸는지와 그것을 맞추는 파라미터. 없으면 `바꾸지 않는다`. MIDI 이펙트는 `해당 없음`.
  - `- Dry/Wet:` 원음과 섞는 파라미터의 이름(백틱). 없으면 `없음`.
- `## 신호 흐름`: 한 문단. 이펙트는 입력에서 출력까지 어떤 단을 어떤 순서로 지나는지.
- `## 기능 → 파라미터`: `Device On`을 뺀 카탈로그의 모든 이름이 있어야 한다. 되풀이되는 단위(밴드, 탭, 슬롯)는 기능 하나에 한 행을 쓰고 이름을 단위 순서대로 모두 적는다. 매뉴얼에 없고 이름으로도 뜻을 알 수 없는 파라미터는 행을 쓰고 뜻 칸에 `뜻을 확인하지 못했다 [미검증]`이라고 적는다. 장치 화면에만 있는 기능(사이드체인 입력 고르기, 디스플레이, 파일 넣기)은 `없음` 행으로 적는다.
- `## 레시피`: `set_device`의 `params` 객체를 json 블록으로. 장치 하나 안의 설정만 쓴다. `Device On` 말고 파라미터가 없는 장치(Spectrum, Tuner)는 json 블록 없이 `레시피가 없다.` 한 줄을 쓴다. 나머지는 하나 이상, 보통 둘에서 넷이다.
- `## 구조`(구조 형식): 한두 문단. 체인, 패드, 매크로, 라우팅이 LOM에서 어떻게 보이는지(`get_device`의 `chains`, `pads=true`, 체인 경로).
- `## 도구로 하는 일`(구조 형식): 3칸 표 `| 하려는 일 | 도구 | 비고 |`. 도구로 안 되는 일은 도구 칸에 `없음`을 쓰고 비고에 사용자가 하는 방법을 적는다(매크로 매핑, 패드에 샘플 넣기, External의 MIDI To·Audio From).
- `## 절차`(구조 형식): 이름 한 줄, 설명 한 줄, 그리고 `batch`의 `ops` 배열을 json 블록으로. 하나 이상. 트랙은 `"track": 0`처럼 예시 값으로 쓴다.
- 크기: 테스트의 상한은 20000자다. 목표는 파라미터 12개 이하 3500자, 40개 이하 9000자, 그보다 많으면 16000자다. 문서는 세션마다 읽히므로 매뉴얼의 배경 설명을 옮기지 않는다.

다른 스킬과의 경계.

| 자리 | 쓰는 것 | 쓰지 않는 것 |
|---|---|---|
| 장치 문서 | 그 장치 하나의 사실: 이름, 범위, 뜻, 헷갈리는 이름, LOM에 없는 것, 장치 하나의 레시피 | 여러 장치를 잇는 체인, 믹스 목표 값, 작곡 |
| `ableton-sound-design` | 싣고 쓰는 절차, 값 형식, 여러 장치의 체인 레시피 | 장치별 파라미터 설명(문서를 가리킨다) |
| `ableton-mix` | 믹스에서 겨냥할 값(로우컷 주파수, 게인 리덕션), 측정 순서 | 파라미터 이름 풀이(문서를 가리킨다) |

예시(형식만 보인다. 범위와 뜻은 자리표시이고 작업자가 카탈로그와 매뉴얼로 채운다).

````
# Erosion

## 식별
- 키: `Erosion2`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 6개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.17 Erosion, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-02. Live에서 소리로 확인한 줄은 없다.

## 쓰임새
- 쓰는 곳: (한두 문장)
- 놓는 자리: (한두 문장)
- 레벨: 바꾸지 않는다
- Dry/Wet: 없음

## 신호 흐름
(한 문단)

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| (기능) | `Amount` | (카탈로그의 범위) | (뜻) |
| (기능) | `Frequency`, `Filter Width` | (범위) | (뜻) |
| (기능) | `Noise Blend` | (범위) | (뜻) |
| (기능) | `Stereo Width` | (범위) | (뜻) |

## 헷갈리는 이름
- (다른 장치의 같은 이름과 무엇이 다른지)

## 레시피
(이름 한 줄, 설명 한 줄)

```json
{"Amount": {"norm": 0.3}}
```

## 한계
- (LOM에 없는 기능)
````

## 4. `guides.py`와 `device_catalog`

### 4.1 색인 읽기

```python
INDEX_FILE = "INDEX.md"
FOLDERS = {"instrument": "instruments", "audio_effect": "audio-effects", "midi_effect": "midi-effects"}
PLUGIN_CLASSES = ("PluginDevice", "AuPluginDevice")                                   # 그대로
M4L_CLASSES = ("MxDeviceInstrument", "MxDeviceAudioEffect", "MxDeviceMidiEffect")
INDEX_ROW = re.compile(...)     # 2.2절

@dataclass(frozen=True)
class GuideRow:
    key: str; kind: str; group: str; name: str; slug: str

def load_index() -> list[GuideRow]          # guide_dir() / INDEX_FILE. 없으면 []. SKILL.md의 표는 읽지 않는다
def guide_path(row: GuideRow) -> Path       # guide_dir() / FOLDERS[row.group] / f"{row.slug}.md"
def available() -> list[str]                # 그대로(파일이 있는 행의 slug, 정렬)
def guide_for(class_name, name=None, class_display_name=None) -> str | None
def row_by_name(name) -> GuideRow | None    # 종류가 live나 m4l이고 삽입 이름이 같은 행(앞뒤 공백을 떼고 대소문자를 가리지 않는다). 파일이 없으면 None
def read_guide(ref) -> dict                 # 반환에 "group"을 더한다. 나머지는 그대로
```

`guide_for`의 순서.

1. `class_name`이 `PLUGIN_CLASSES`에 있으면 종류 `plugin` 행을 이름으로 찾는다(지금과 같다).
2. `M4L_CLASSES`에 있으면 종류 `m4l` 행에서 키가 `class_display_name`이나 `name`과 같은 것을 찾는다(대소문자를 가리지 않는다). 사용자의 M4L 장치와 이 프로젝트의 장치(`Claude MIDI` 등)는 행이 없어서 `None`이다.
3. 나머지는 종류 `live` 행에서 키가 `class_name`과 같은 것을 찾는다(지금과 같다).

[미검증] M4L 악기의 `class_name`이 `MxDeviceInstrument`인지, 내장 M4L 장치의 `name`이나 `class_display_name`이 브라우저 이름과 같은지. 검증: X0의 덤프가 세 값을 카탈로그에 적는다. 다르면 `M4L_CLASSES`와 비교 대상을 그 값대로 고친다. 둘 다 브라우저 이름과 다르면 planner에게.

### 4.2 `guide`를 붙이는 자리

`phase-7.md` 2.4절의 표 그대로다(`get_device`, `insert_device`, `load_browser_item`, `get_track`, `batch`). `attach`가 예외를 밖으로 내지 않는 것도 그대로다. `get_track`은 장치마다 `guide` 하나가 더해질 뿐이다(20자 안팎). `get_session_overview`, `get_mixer_snapshot`, `set_device`에는 붙이지 않는다.

### 4.3 랙의 `chain_guides`

```python
RACK_CLASSES = ("InstrumentGroupDevice", "AudioEffectGroupDevice", "MidiEffectGroupDevice")   # Drum Rack은 뺀다
MAX_RACK_CHAINS = 4       # 그대로
MAX_CHAIN_NAMES = 4       # 체인마다 이름으로 보는 장치 수
MAX_CHAIN_READS = 2       # 체인마다 lom.get으로 읽는 장치 수(Instrument Rack만)
MAX_RACK_READS = 8        # 그대로. batch 하나가 함께 쓴다
MAX_CHAIN_GUIDES = 8
```

1. 장치 요약의 `class_name`이 `RACK_CLASSES`에 있고 `chains`가 목록일 때만 한다. 앞에서 4개 체인을 본다.
2. 체인마다 `devices`(이름 목록)의 앞 4개를 `row_by_name`으로 찾는다. 찾으면 `{"device": "<체인 path> devices <j>", "name": <이름>, "guide": <문서>}`를 모은다. 요청을 보내지 않는다.
3. `InstrumentGroupDevice`만: 2에서 분류가 `instrument`인 문서를 찾지 못한 체인은, 이름으로 못 찾은 자리를 앞에서부터 `lom.get`으로 읽는다(props는 지금과 같다). 체인마다 2번, 모두 합쳐 남은 예산까지다. `guide_for`로 찾고, 악기 문서를 찾으면 그 체인은 멈춘다.
4. 모은 것을 체인 번호, 장치 번호 순으로 늘어놓는다. 8개를 넘으면 분류가 `instrument`가 아닌 것을 뒤에서부터 뺀다.
5. 하나도 없으면 키를 넣지 않는다. 랙 안의 랙은 내려가지 않는다. `get_track`에서는 하지 않는다(그 결과에는 `chains`가 없다).

- Drum Rack을 뺀 까닭: 패드가 많고 `chains`가 요약에 다 오지 않는다. `drum-rack` 문서가 패드를 읽는 법(`get_device pads=true`)을 알려 준다.
- 이름으로 찾으면 사용자가 이름을 바꾼 장치는 놓치고, 다른 장치에 내장 장치의 이름을 붙였으면 잘못 짚는다. 결과는 읽을 문서를 알려 주는 표시일 뿐이고, 이름이 틀린 쓰기는 `set_device`가 통째로 거부한다.
- [미검증] 랙 프리셋 안 장치의 `name`이 장치 이름 그대로인지(Simpler가 샘플 이름으로 오는지 등). 검증: X4의 R1. 악기는 3번의 읽기가 받쳐 준다.

### 4.4 `device_catalog`

- 목록(`query`나 인자 없음): 카탈로그 항목의 `via`가 `load_browser_item`일 때만 항목에 `"via": "load_browser_item"`을 넣는다.
- `device="<이름>"`: 위와 같은 때 `"via"`와 `"browser": {"uri", "root", "name_path"}`를 넣는다. `load_browser_item`의 인자 이름과 같다.
- `guide="<이름>"`: 반환에 `"group"`이 더해진다. 없는 이름의 오류 문구(`no guide '<값>'; available: ...`)는 그대로다.
- 서명과 나머지 반환은 그대로다.

## 5. 카탈로그 다시 만들기: `scripts/dump_device_catalog.py`

이름 목록을 브라우저에서 얻는다. `INSTRUMENTS`, `MIDI_EFFECTS`, `AUDIO_EFFECTS` 상수는 지운다.

1. 루트 `instruments`, `audio_effects`, `midi_effects`마다 `browser.list {"root": r, "name_path": [], "depth": 1, "max_items": 2000, "time_budget": 2.0, "loadable_only": true}`를 부른다. `pending`이 있으면 `build_browser_index.py`의 `build_root`처럼 이어서 부른다. `device`가 참이고 `path`의 길이가 1이고 `uri`가 내장 장치의 모양인 항목만 쓴다: `query:Synths#<이름>`, `query:AudioFx#<이름>`, `query:MidiFx#<이름>`(이름은 URL 인코딩, 뒤에 `:`가 없다. 12.4.6의 85개가 모두 이 모양이다). 다른 모양의 항목(User Library의 장치 등)은 덤프하지 않고 이름을 파일에도 출력에도 쓰지 않는다. 건너뛴 개수만 찍는다. `--skip <이름>`으로 준 이름도 그렇게 건너뛴다.
2. `LEGACY = ["Frequency Shifter"]`를 오디오 이펙트 목록 끝에 더한다. 브라우저에 없지만 `insert_device`로 실리는 이름이다.
3. 장치마다: 악기와 MIDI 이펙트는 `CC_CATALOG_MIDI`, 오디오 이펙트는 `CC_CATALOG_AUDIO` 트랙에 싣는다.
   - 먼저 `devices.insert {"track", "name", "index": -1}`. 되면 `via`는 `insert_device`다.
   - `BridgeError`면 `browser.load {"uri", "root", "name_path": <항목의 path>, "track"}`. `loaded`가 `null`이면(`pending`) 0.5초 간격으로 `tracks.get`을 10초까지 읽어 새 장치를 찾는다. 되면 `via`는 `load_browser_item`이다. `LEGACY` 이름은 이 길이 없다.
   - `class_name`이 `MxDevice`로 시작하면 `devices.dump`를 0.5초 간격으로 되풀이해 파라미터 수가 두 번 잇달아 같을 때 쓴다(10번까지).
   - `devices.dump` → 항목 → `devices.delete`. 둘 다 실패하면 지금처럼 `failed`에 적고 트랙을 비운다.
4. 항목: 지금 키(`class_name`, `class_display_name`, `type`, `parameters`)에 `name`(실린 장치의 `name`), `via`, 그리고 `via`가 `load_browser_item`일 때 `browser: {"uri", "root", "name_path"}`를 더한다.
5. 맨 위에 `"sources": {"browser": {"instruments": n, "audio_effects": n, "midi_effects": n}, "legacy": [...]}`를 더한다.
6. `failed`가 비어 있지 않으면 종료 코드 1이다. 파일은 쓴다.

같은 자리에서 `scripts/build_browser_index.py --public`도 돌린다(5.1절). `--public` 없이 돌린 결과는 레포에 쓰이지 않는다. 두 레포 파일의 `live_version`이 같아야 한다(6.3절).

카탈로그에 개인 항목이 들어갈 길: 항목의 `browser`는 위 1의 모양인 `uri`와 길이 1인 `name_path`뿐이라서 파일 경로나 User Library 이름이 들어가지 않는다. `failed[].name`도 같은 목록에서만 온다. 테스트가 이 모양을 지킨다(6.3절).

[미검증]

- `Drum Sampler`가 12.4.17에서 `devices.insert`로 실리는지. 12.4.6에서는 브라우저에 있는데도 거부됐다. 안 되면 `browser.load`로 실리는지. 둘 다 안 되면 planner에게(제외 목록으로 옮길지 정한다).
- M4L 장치를 `browser.load`로 실은 직후 `loaded`가 오는지, 파라미터가 곧바로 다 보이는지. 이 프로젝트가 만든 `.amxd`는 됐다. 위 3의 기다림이 이 경우를 받는다.
- 브라우저의 세 루트에 팩이나 사용자의 장치가 맨 위 단계로 끼는지. 12.4.6의 인덱스에는 없었다. 8절의 표에 없는 이름이 덤프되면 커밋하기 전에 멈추고 planner에게 개수와 출처(Ableton의 팩인지, 사용자가 만든 것인지)만 알린다. 사용자가 만든 것이면 `--skip`으로 빼고 이름을 제외 표, `api-findings.md`, 커밋 메시지 어디에도 적지 않는다. Ableton의 팩 장치면 제외 표에 적는다(사용자가 정할 것 7과 같은 기준).
- 사용자가 만든 장치가 내장 장치와 같은 모양의 `uri`로 올 수 있는지. 12.4.6의 인덱스에서 `query:UserLibrary#`로 시작하는 `uri`는 `user_library` 루트에만 있었다(이 컴퓨터 한 대의 결과다).
- 12.4.17에서 파라미터 이름이 바뀐 장치가 있는지. X0 뒤에 기존 테스트를 돌리면 이미 있는 악기 문서 10개에서 드러난다. 드러난 이름은 X1에서 고친다.

### 5.1 브라우저 인덱스: 공개용과 로컬 (`scripts/build_browser_index.py`, `catalog.py`)

확인한 것.

- `build_browser_index.py`의 기본 루트는 `instruments`, `drums`, `audio_effects`, `midi_effects`, `max_for_live`, `plugins`, `sounds`, `user_library`다. `samples`, `packs`, `user_folders`는 기본값에 없지만 `--roots`로 줄 수 있다. `clips`는 bridge의 루트가 아니다.
- `main`의 인덱스(12.4.6)에는 `user_library` 31개(프로젝트와 백업의 `.als` 이름 등)와 `plugins` 42개(설치한 플러그인 목록)가 있다. 절대 경로(`/Users/...`)와 `file:` 주소는 없다. `uri`는 모두 `query:`로 시작하고, User Library 항목은 `query:UserLibrary#...`다.
- 빼면 기능이 준다. `browser_search`는 인덱스를 먼저 보고, 하나도 못 찾았을 때만 Live에 묻는다(`browser.find`). Live가 걷는 루트(`FIND_ROOTS`)에 `user_library`와 `sounds`가 없다.
  - `user_library`: 인덱스에 없으면 `roots=["user_library"]`와 `live=true`를 함께 줘야 Live에 묻고, 그 검색은 0.5초 안에 끝나야 한다(인덱스를 만들 때 이 루트는 41초 걸렸다). 사실상 사용자의 User Library 항목을 찾지 못한다.
  - `plugins`: Live가 걷는 루트에 있어서 인덱스에 없어도 찾는다. 다만 같은 말이 든 프리셋이 인덱스에 있으면 Live에 묻지 않아 플러그인이 가려진다. `roots=["plugins"]`를 주면 찾는다.
  - `load_browser_item`은 인덱스를 쓰지 않는다. bridge가 `root`, `name_path`, `uri`로 Live에서 찾는다.
- 그래서 파일을 둘로 나눈다.

파일.

| 파일 | 내용 | 누가 쓰나 | git |
|---|---|---|---|
| `catalog/browser_index.json` | 공개용. 아래 규칙으로 거른 것 | `build_browser_index.py --public` | 커밋한다. 플러그인에 실린다 |
| `~/.config/ableton-cc/browser_index.json` | 로컬. 거르지 않은 전체 | `build_browser_index.py`(기본) | 레포 밖이라 커밋될 수 없다. 플러그인 캐시가 바뀌어도 남는다 |

불변 규칙: 레포의 `catalog/browser_index.json`에 쓰는 코드 경로는 하나이고 언제나 거른다. 어떤 인자로도 거르지 않은 내용이 레포 파일에 쓰이지 않는다.

`scripts/build_browser_index.py`.

```
uv run --python 3.11 scripts/build_browser_index.py                     # 로컬 파일. 기본 루트 전부. --roots로 samples, packs도 된다
uv run --python 3.11 scripts/build_browser_index.py --public            # 레포 파일. 걸러서 쓴다
uv run --python 3.11 scripts/build_browser_index.py --public --from-file catalog/browser_index.json   # Live 없이 있는 파일을 걸러 다시 쓴다
```

- 로컬 경로는 `ABLETON_CC_LOCAL_INDEX`가 있으면 그 값이고, 없으면 `~/.config/ableton-cc/browser_index.json`이다. 권한은 0600이다.
- `--public`의 루트는 `PUBLIC_ROOTS = ["instruments", "drums", "audio_effects", "midi_effects", "max_for_live", "sounds"]`와 `user_library`다. `user_library`는 늘 함께 걷는다(남길 장치를 찾고, 아래 규칙 5에 쓴다. 걸은 이름은 메모리에만 있고 파일에 쓰지 않는다). `--roots`에 `plugins`, `samples`, `packs`, `user_folders`가 있으면 아무것도 쓰지 않고 종료 코드 2로 끝난다.
- `--from-file <경로>`는 `--public`과만 쓴다. Live에 접속하지 않고 그 파일의 `items`를 같은 규칙으로 거른다. `live_version`과 `generated_at`은 그 파일의 값을 둔다.
- 허용 목록은 `scripts/install.sh`의 `M4L_DEVICES`에서 `.amxd`로 끝나는 줄로 만든다(`agent.js` 줄은 뺀다). 줄 `"<폴더>/<이름>.amxd|<대상>"`마다 허용 경로는 `["Presets", *<대상>을 "/"로 나눈 것, "<이름>"]`이다. 지금은 `AV Render`, `AV Send`, `Claude Panel`, `Claude MIDI`이고 7c에서 `Claude Hub`가 더해진다. 커밋된 `Claude MIDI` 항목의 `path`가 이 모양이다(`["Presets", "MIDI Effects", "Max MIDI Effect", "Claude MIDI"]`).
- 거르는 규칙(`public_items(items, allowed)`. 순서대로).
  1. `root`가 `PUBLIC_ROOTS`에도 없고 `user_library`도 아니면 뺀다.
  2. `root`가 `user_library`면 `path`가 허용 경로와 같은 것만 남긴다.
  3. `root`가 `max_for_live`면 빈 틀 셋(`path`가 `["Max Audio Effect", "Max Audio Effect"]`, `["Max Instrument", "Max Instrument"]`, `["Max MIDI Effect", "Max MIDI Effect"]`)과 이름이 허용 목록의 장치 이름인 항목만 남긴다. 사용자가 만든 M4L 장치가 가장 보이기 쉬운 루트라서 `user_library`처럼 허용 목록으로 막는다. 이 루트는 Live가 걷는 루트라서(`FIND_ROOTS`) 인덱스에 없는 것도 `browser_search`가 찾는다.
  4. 나머지 루트에서 `uri`가 `query:UserLibrary#`로 시작하면 뺀다. 이름이 허용 목록의 장치 이름과 같을 때만 남긴다.
  5. 나머지 루트에서, `user_library` 루트의 항목(허용 목록 제외, 폴더를 가리지 않고 전부)과 `name`이 같은 항목을 뺀다. 사용자가 저장한 프리셋이 장치 분류 안에 다른 `uri`로 보일 때를 막는다. 세 분류 루트의 맨 위 내장 장치(5절 1의 모양)는 이 규칙에서 뺀다. 6.3절의 "브라우저를 다 덤프했는지"가 그 항목에 기대기 때문이다. 기본 라이브러리의 같은 이름이 함께 빠질 수 있다. 그 항목은 로컬 인덱스나 Live 검색으로 찾는다.
  6. 문자열 값에 `/Users/`, `/home/`, `\Users\`, `file:`이 든 항목을 뺀다.
- `--public`의 `--roots` 검사는 Live에 접속하기 전에 한다.
- 공개 파일의 맨 위에 `"public": true`와 `"filter": {"version": 1, "user_library_allowed": [<허용 경로>], "dropped": {<루트>: n}}`를 쓴다. `roots`에는 쓴 루트만 있고 `items`는 쓴 개수다.
- 요약 출력은 루트마다 `걸은 수, 쓴 수, 뺀 수`뿐이다. 뺀 항목의 이름은 찍지 않는다. 이 출력이 `api-findings.md`에 옮겨지기 때문이다. `--show-dropped`를 주면 stderr에 이름을 찍는다. 그 출력은 문서, 커밋, 보고에 옮기지 않는다.
- 허용 목록의 장치가 인덱스에 없으면(이 컴퓨터에 설치하지 않았다) `[info]`로 그 이름을 찍는다. 허용 목록의 이름은 레포에 이미 있는 것이다.

`mcp_server/src/ableton_cc/catalog.py`.

- `local_index_path()`: `ABLETON_CC_LOCAL_INDEX`(빈 문자열이면 로컬을 쓰지 않는다) 또는 `~/.config/ableton-cc/browser_index.json`. 호출할 때마다 읽는다.
- `load_browser_index()`: 로컬 파일이 있고 객체로 읽히면 그것을 돌려준다. 없거나 읽지 못하면 `catalog/browser_index.json`이다. 둘을 합치지 않는다. 로컬이 전체이기 때문이다.
- `index_info()`: 반환에 `"file": "local"`이나 `"public"`을 더한다. `browser_search` 결과의 `index.file`로 어느 쪽을 썼는지 보인다. 로컬을 썼고 그 `generated_at`이 공개 파일의 것보다 이르면 `"older_than_public": true`도 넣는다. 로컬 파일은 지우거나 다시 만들기 전까지 공개 파일을 가리기 때문이다. 이 값이 보이면 모델은 사용자에게 `build_browser_index.py`를 다시 돌리라고 알린다.
- `tests/conftest.py`의 자동 픽스처가 `ABLETON_CC_LOCAL_INDEX`를 임시 폴더의 없는 파일로 둔다. 테스트가 개발자의 실제 로컬 인덱스를 읽지 않는다.
- 플러그인만 설치한 사용자는 공개 인덱스만 있다. User Library와 플러그인까지 찾으려면 위 첫 명령을 한 번 돌린다(`INDEX_HINT`의 명령 그대로다). `scripts/smoke_ext.py`는 레포 파일에서 `Claude MIDI`를 찾는다. 허용 목록에 있으므로 그대로 된다.

이 규칙의 대상이 아닌 것: `catalog/plugins/<slug>.json`(Serum 2 등)은 사용자가 그 플러그인의 문서를 만들라고 요청했을 때 하나씩 만드는 파일이다(`phase-7.md` 2.5절). 브라우저를 훑어 나온 목록이 아니므로 커밋한다.

[미검증]

- 사용자가 저장한 프리셋이 장치 분류 루트(`instruments`, `audio_effects` 등)나 `max_for_live` 루트에도 보이는지, 보인다면 어떤 `uri`인지. `max_for_live`는 규칙 3의 허용 목록이 막고, 나머지 루트는 규칙 4(`uri`)와 5(이름)가 받는다. 검증: X0b의 `--public` 요약에서 규칙 3, 4, 5로 뺀 개수를 본다.
- `user_library`에 설치된 이 프로젝트 장치의 `path`가 모두 위 모양인지. `Claude MIDI` 하나만 확인했다. `Claude Panel`은 폴더가 한 단계 더 있다(`.../Claude Panel/Claude Panel`). 검증: X0b의 `[info]` 줄(설치했는데 없다고 나오면 모양이 다른 것이다). 다르면 허용 경로를 만드는 규칙을 그 모양대로 고친다.
- `max_for_live` 루트의 빈 틀 셋의 `path`가 12.4.17에서도 같은지. 12.4.6의 인덱스에서는 이 루트에 그 셋뿐이었다. 다르면 X0b의 요약에서 이 루트의 쓴 수가 3보다 작다.

## 6. 테스트

### 6.1 `test_instrument_guides.py`

`INDEX`는 `INDEX.md`에서 읽는다. 맨 위에 `COMPLETE = False`를 둔다. X4에서 `True`로 바꾼다.

| 확인 | 통과 기준 |
|---|---|
| 색인과 파일 | 세 폴더의 `*.md` 파일 이름 집합 ⊆ 색인의 문서 이름 집합. 키와 문서 이름에 중복이 없다. 파일이 행의 분류에 맞는 폴더에 있다 |
| 다 썼는지 | 색인의 모든 행에 파일이 있다. `COMPLETE`가 거짓이면 `xfail(strict=True)`다. 다 썼는데 `COMPLETE`를 안 바꾸면 실패한다 |
| 문서별(`test_guide[<slug>]`) | 파일이 없으면 `COMPLETE`가 거짓일 때 `xfail`, 참일 때 실패. 있으면 아래 전부 |
| 절 | 제목이 `# <삽입 이름>`. 3절의 표에서 그 형식의 절이 그 순서로 있다 |
| 식별 | 다섯 키가 있고 `키`, `종류`가 색인과 같다. 카탈로그의 `via`가 `load_browser_item`이면 `싣기: load_browser_item`이 있고, 아니면 `싣기` 줄이 없다. 카탈로그 항목에 `via`가 없으면(옛 카탈로그) `insert_device`로 본다 |
| 쓰임새 | 이펙트와 구조 형식: `쓰는 곳`, `놓는 자리`, `레벨`, `Dry/Wet` 네 줄이 그 순서로 있다. `Dry/Wet` 줄의 백틱 이름은 그 장치의 파라미터다 |
| 색인과 카탈로그 | `live`: 키가 카탈로그에서 그 삽입 이름의 `class_name`과 같다. `m4l`: 키가 삽입 이름과 같고 카탈로그의 `class_name`이 `M4L_CLASSES`에 있다. 분류가 카탈로그의 `type`과 같다 |
| 표 형식과 이름 | 지금과 같다(4칸, 파라미터 칸 정규식, 모든 이름이 카탈로그에 있다). 카탈로그 항목은 `live`와 `m4l` 모두 삽입 이름으로 찾는다 |
| 전부 다루는지 | 종류가 `live`와 `m4l`인 문서만 본다(플러그인은 Configure 목록이 경계다). 표의 이름 집합 ⊇ 카탈로그의 이름 집합 − {`Device On`} − `UNWRITABLE[slug]`. 빠진 이름을 오류에 모두 적는다. `LEGACY_COVERAGE = {slug: 비율}`에 있는 문서(기존 10개)는 비율이 그 값 이상이면 통과다. 값은 X1에서 재서 적는다 |
| 쓸 수 없는 이름 | `UNWRITABLE = {slug: {이름: 이유}}`는 표의 칸에 쓸 수 없는 이름(빈 이름, 백틱이나 `|`가 든 이름)만 담는다. 처음에는 비어 있다. 작업자가 보고하면 기반 담당이 더한다. 여기 있는 이름은 그 문서의 `## 한계`에 인덱스(`get_device`의 `i`)로 적혀 있어야 한다 |
| 레시피 | 지금 검사(객체, 키, 숫자 범위)에 더한다: `{"item": x}`의 `x`가 그 파라미터의 `items`에 있다. `{"norm": v}`는 0~1이다. `Device On`뿐인 장치는 json 블록이 없어야 하고, 나머지는 하나 이상이다 |
| 도구로 하는 일 | 구조 형식: 3칸 표. 도구 칸은 `없음`이거나 백틱 이름이고 그 이름이 `ableton_cc.tools.TOOLS`에 있다 |
| 절차 | 구조 형식: json 블록이 하나 이상이고 목록이다. 항목마다 `tool`이 `TOOLS`에 있고 `batchable`이며 `params`가 객체다 |
| 크기, PDF | 지금과 같다 |
| `SKILL.md` 목록 | `## 2. 문서 목록`의 세 줄에 있는 백틱 이름이 분류별로 색인과 같다 |
| 제외 | 제외 표의 이름은 색인에 없고, 카탈로그의 `devices`나 `failed`에 있다 |

기존 악기 문서가 새 `item` 검사에 걸리면 X1에서 그 레시피를 고친다.

### 6.2 `test_guides.py`

- 픽스처의 색인을 `INDEX.md`에 5칸으로 쓴다. 문서는 분류 폴더에 둔다. `Compressor2`(audio_effect), `MidiArpeggiator`(midi_effect), `LFO`(m4l, audio_effect) 행을 더한다.
- `guide_for`: `("MxDeviceAudioEffect", "LFO", "Max Audio Effect")`와 `("MxDeviceAudioEffect", "x", "LFO")`는 `lfo`. `("MxDeviceAudioEffect", "Claude Hub")`는 `None`. `("LFO", "LFO")`(M4L 클래스가 아님)는 `None`.
- `get_track`: 이펙트에도 `guide`가 붙고 요청은 `tracks.get` 하나다.
- 랙(4.3절). 통과 기준은 요청의 수와 순서다.
  - `[["Arpeggiator", "Operator", "Reverb"], ["Wavetable"], []]`(Instrument Rack): `chain_guides`가 `arpeggiator`, `operator`, `wavetable` 세 개이고 `lom.get`은 0번이다.
  - `[["My Synth", "Compressor"]]`(Instrument Rack, 0번 자리의 `lom.get`이 `Operator`를 돌려준다): `operator`(읽기)와 `compressor`(이름) 두 개이고 `lom.get`은 1번이다.
  - 이름이 하나도 안 맞는 6체인 × 3장치: `lom.get`이 체인 4개 × 2번 = 8번이고 순서가 지금 테스트와 같다.
  - `AudioEffectGroupDevice`의 `[["Compressor", "Nope"]]`: `compressor` 하나, `lom.get` 0번. `MidiEffectGroupDevice`도 같다. `DrumGroupDevice`는 결과가 그대로이고 0번이다.
  - 이름이 맞는 이펙트 10개와 악기 1개: 8개만 남고 악기가 들어 있다.
  - `lom.get`이 실패해도 이름으로 찾은 것은 남고 도구는 성공한다.
  - `batch`: 예산 8번을 함께 쓴다(지금 테스트의 뜻 그대로).
- `device_catalog`: `via`가 있는 항목만 목록에 `via`가 있다. `device=`는 `browser`를 돌려준다. `guide=`의 반환에 `group`이 있다.

### 6.3 `test_catalog_sources.py`(신규)

카탈로그에 `sources` 키가 없으면(X0 전의 12.4.6 파일) 이 파일의 검사는 모두 `xfail`이다. `test_instrument_guides.COMPLETE`가 참인데 `sources`가 없으면 실패다. X0 뒤에는 아래가 실제로 돈다.

| 확인 | 통과 기준 |
|---|---|
| 같은 판 | `catalog/devices.json`과 `catalog/browser_index.json`의 `live_version`이 같다 |
| 브라우저를 다 덤프했는지 | `browser_index.json`에서 루트가 셋 중 하나이고 `path`의 길이가 1이고 `device`가 참인 이름 ⊆ `devices`의 키 ∪ 제외 표의 이름 |
| 실패가 숨지 않는지 | `failed`의 이름 ⊆ 제외 표의 이름 |
| "모든" | `devices`의 키 ⊆ 색인의 삽입 이름 ∪ 제외 표의 이름. 이 검사는 `COMPLETE`와 상관없이 X1부터 통과해야 한다(색인에 행이 먼저 들어간다) |
| 항목 | 모든 항목에 `via`가 있다. `load_browser_item`이면 `browser`의 세 키가 있다 |

공개 검사. 위의 `xfail` 조건과 상관없이 늘 돈다. 지금 `main`의 인덱스로는 실패하므로, 이 검사와 거른 인덱스를 같은 커밋에 넣는다(X0). 레포의 두 카탈로그 파일을 경로로 직접 읽는다(`conftest.py`가 바꾸는 `ABLETON_CC_CATALOG_DIR`를 따르지 않는다). 허용 경로는 테스트가 `scripts/install.sh`를 읽어 5.1절과 같은 방법으로 만든다. 테스트 코드와 픽스처에 실제 개인 항목의 이름을 쓰지 않는다.

| 확인 | 통과 기준 |
|---|---|
| 공개 표시 | `catalog/browser_index.json`의 `public`이 참이다 |
| 루트 | `items`의 `root` 집합과 `roots`의 키 ⊆ `PUBLIC_ROOTS` ∪ {`user_library`}. `plugins`, `samples`, `packs`, `user_folders`가 없다 |
| `user_library` | 이 루트 항목의 `path` 집합 ⊆ 허용 경로(같다가 아니다. 설치하지 않은 장치는 없어도 된다) |
| `max_for_live` | 이 루트의 항목은 빈 틀 셋이거나 이름이 허용 목록의 장치 이름이다 |
| 나머지 루트 | `uri`가 `query:UserLibrary#`로 시작하는 항목은 이름이 허용 목록에 있는 것뿐이다 |
| 경로 | `items`의 어떤 문자열에도 `/Users/`, `/home/`, `\Users\`, `file:`이 없다 |
| `devices.json` | `browser`가 있는 항목마다 `uri`가 `^query:(Synths|AudioFx|MidiFx)#[^:#/]+$`에 맞고, `root`가 세 분류 루트 중 하나이고, `name_path`가 `[<그 항목의 키>]`다. `browser`가 없는 옛 카탈로그는 그대로 통과한다. `failed`의 이름과 `devices`의 키가 색인이나 제외 표에 있는지는 위 표의 검사가 본다(X0b 뒤) |
| 거르는 함수 | 테스트가 `scripts/`를 `sys.path`에 넣고 `build_browser_index`를 불러온다(`bridge_rpc`는 표준 라이브러리만 쓴다. 불러올 때 Live에 접속하지 않는다). `public_items`를 가짜 항목으로 부른다: 규칙 1~6마다 빠지는 항목 하나와 남는 항목 하나. `main(["--public", "--roots", "plugins"])`는 접속 없이 종료 코드 2이고 파일이 바뀌지 않는다(지금 `main()`은 인자를 받지 않는다. `main(argv=None)`으로 바꾼다) |
| 로컬 우선 | (`test_catalog.py`) 로컬 파일이 있으면 `load_browser_index`가 그것을 돌려주고 `index_info`의 `file`이 `local`이다. 없으면 `public`이다. `ABLETON_CC_LOCAL_INDEX`가 빈 문자열이면 로컬을 읽지 않는다. 로컬의 `generated_at`이 공개 파일보다 이르면 `older_than_public`이 참이다 |

단계마다 돌리는 명령: `cd mcp_server && uv run pytest`, `npm --prefix m4l/ClaudePanel/agent test`, `claude plugin validate .`.

## 7. Live 확인: `scripts/smoke_guides.py`

틀은 `scripts/smoke_ext.py`와 같다(PEP 723 머리, 표준 라이브러리, `BridgeClient`, `[pass|fail|warn|info]`, 빈 세트 확인과 `--yes`). bridge를 직접 부른다. 임시 트랙은 `CC_GUIDE_MIDI`, `CC_GUIDE_AUDIO`이고 끝에 지운다. 인자: `--only <slug,...>`, `--skip-structure`. `[fail]`이 있으면 종료 코드 1. 결과를 `docs/guide-smoke-results.json`에 쓰고, 요약을 `docs/api-findings.md`의 "장치 문서 확인" 절에 옮긴다.

한 번에 하나만 돌린다. 실행은 undo 기록을 채운다. 끝나면 세트를 저장하지 않고 닫는다.

문서마다(`live`, `m4l`).

| 단계 | 요청 | 통과 기준 | 실패하면 |
|---|---|---|---|
| D1 싣기 | 카탈로그의 `via`대로 `devices.insert`나 `browser.load` | 장치가 실린다 | 카탈로그를 다시 만든다. 그래도 안 되면 planner에게 |
| D2 이름 | `devices.dump` | 이름 집합이 카탈로그와 같다 | 카탈로그가 낡았다. X0를 다시 한다 |
| D3 레시피 | 레시피마다 장치를 새로 싣고 `devices.set {"device", "params": <레시피>}` | 거부 없이 들어간다(`devices.set`은 하나라도 틀리면 아무것도 바꾸지 않는다) | 문서의 레시피를 고친다 |
| D4 읽기 | `devices.get {"device", "names": <레시피의 키>}` | `[info]`: 이름, 쓴 값, 읽힌 표시. `{"text": ...}`로 쓴 값과 읽힌 표시가 다르면 `[warn]` | `[warn]`은 작성자가 보고 레시피의 값을 고치거나 그대로 둔다 |

구조 문서(손으로 짠 단계. 문서의 `## 절차`와 같은 순서로 부른다).

| 단계 | 요청 | 통과 기준 |
|---|---|---|
| R1 Instrument Rack | `devices.insert` 랙 → 체인 2개 더하기 → 체인에 `Arpeggiator`, `Operator`, `Reverb` → 랙을 `devices.get` | 체인과 장치가 읽힌다. `[info]`: `chains[].devices`의 이름(4.3절의 [미검증]) |
| R2 Audio Effect Rack | 체인 2개 → 체인에 `Compressor`, `Reverb` → 체인 볼륨과 이름 쓰기 | 쓴 값이 읽힌다 |
| R3 MIDI Effect Rack | 체인 1개 → `Arpeggiator` | 장치가 읽힌다 |
| R4 Drum Rack | 빈 랙에 체인 더하기 → 체인에 `Simpler`(되면 `Drum Sampler`도) → `devices.get pads=true` | `[info]`: 되는지, 어느 패드(노트)에 놓이는지, 노트를 바꾸는 프로퍼티가 `lom.describe`에 보이는지 |
| R5 매크로 | 랙의 파라미터 이름, `lom.describe` | `[info]`: 매크로 수와 이름, 매핑에 해당하는 프로퍼티가 있는지(없다고 본다) |
| R6 External | `External Audio Effect`의 파라미터와 `lom.describe`(`External Instrument`는 `smoke_ext.py` A8이 이미 봤다) | `[info]` |
| R7 사이드체인 | `Compressor`, `Glue Compressor`, `Gate`, `Multiband Dynamics`, `Auto Filter`, `Vocoder`, `Corpus`에 `lom.describe` | `[info]`: 입력 라우팅 프로퍼티(`input_routing_type` 등)가 있는지 |
| R8 M4L | M4L 장치 하나씩의 `name`, `class_name`, `class_display_name` | `[info]`. 4.1절의 [미검증]과 맞는지 |

R4~R7의 결과는 해당 문서의 `## 도구로 하는 일`과 `## 한계`에 옮긴다. 작업자는 그 줄을 먼저 `[미검증]`으로 쓰고, X4에서 결과대로 고친다. R4에서 패드에 장치를 놓는 길이 확인되면 `CLAUDE.md` 조작 규칙 5의 "드럼 패드에 샘플 넣기"를 고칠지 planner에게 알린다. 이 설계는 그 규칙을 바꾸지 않는다.

사용자가 하는 것.

| 할 일 | 통과 기준 |
|---|---|
| X0 앞: Live 12.4.17에서 빈 세트를 연다. X4 앞에도 | 스크립트가 돈다 |
| `scripts/produce.sh`에서 "드럼 트랙에 컴프 걸고 어택 느리게", "EQ Eight로 100 Hz 아래 깎아줘", "리턴에 Hybrid Reverb 올리고 길게", "Echo로 핑퐁 딜레이", "LFO 올려줘" | 모델이 문서를 읽고 맞는 이름을 쓴다. 소리가 그렇게 바뀐다. LFO는 `load_browser_item`으로 싣고 Map을 사용자에게 부탁한다 |
| 패널에서 같은 요청 하나 | `device_catalog guide=`를 부르고 쓴다 |

## 8. 장치 전체 표와 묶음

파라미터 수와 `class_name`은 12.4.6 카탈로그의 값이다(`Device On` 포함). `X0`는 지금 카탈로그에 없어서 X0에서 채우는 값이다. 종류 `m4l`은 매뉴얼 34장으로 본 것이고 X0의 `class_name`으로 굳힌다. `있음`은 이미 있는 문서다.

악기(23).

| 장치 | `class_name` | 수 | 종류 | 문서 | 묶음 |
|---|---|---|---|---|---|
| Analog | `UltraAnalog` | 172 | live | `analog` | 있음 |
| Collision | `Collision` | 140 | live | `collision` | 있음 |
| Drift | `Drift` | 66 | live | `drift` | 있음 |
| Drum Rack | `DrumGroupDevice` | 17 | live | `drum-rack` | S |
| Drum Sampler | X0 | X0 | live | `drum-sampler` | S |
| DS Clang | X0 | X0 | m4l | `ds-clang` | M |
| DS Clap | X0 | X0 | m4l | `ds-clap` | M |
| DS Cymbal | X0 | X0 | m4l | `ds-cymbal` | M |
| DS FM | X0 | X0 | m4l | `ds-fm` | M |
| DS HH | X0 | X0 | m4l | `ds-hh` | M |
| DS Kick | X0 | X0 | m4l | `ds-kick` | M |
| DS Snare | X0 | X0 | m4l | `ds-snare` | M |
| DS Tom | X0 | X0 | m4l | `ds-tom` | M |
| Electric | `LoungeLizard` | 34 | live | `electric` | 있음 |
| External Instrument | `ProxyInstrumentDevice` | 2 | live | `external-instrument` | S |
| Impulse | `InstrumentImpulse` | 164 | live | `impulse` | S |
| Instrument Rack | `InstrumentGroupDevice` | 18 | live | `instrument-rack` | S |
| Meld | `InstrumentMeld` | 129 | live | `meld` | 있음 |
| Operator | `Operator` | 195 | live | `operator` | 있음 |
| Sampler | `MultiSampler` | 70 | live | `sampler` | 있음 |
| Simpler | `OriginalSimpler` | 63 | live | `simpler` | 있음 |
| Tension | `StringStudio` | 108 | live | `tension` | 있음 |
| Wavetable | `InstrumentVector` | 93 | live | `wavetable` | 있음 |

오디오 이펙트(47, 그리고 제외 1).

| 장치 | `class_name` | 수 | 종류 | 문서 | 묶음 |
|---|---|---|---|---|---|
| Align Delay | X0 | X0 | m4l | `align-delay` | M |
| Amp | `Amp` | 10 | live | `amp` | C |
| Audio Effect Rack | `AudioEffectGroupDevice` | 18 | live | `audio-effect-rack` | X1 |
| Auto Filter | `AutoFilter2` | 45 | live | `auto-filter` | D |
| Auto Pan-Tremolo | X0 | X0 | live | `auto-pan-tremolo` | D |
| Auto Shift | `AutoShift` | 44 | live | `auto-shift` | D |
| Beat Repeat | `BeatRepeat` | 18 | live | `beat-repeat` | B |
| Cabinet | `Cabinet` | 6 | live | `cabinet` | C |
| Channel EQ | `ChannelEq` | 7 | live | `channel-eq` | A |
| Chorus-Ensemble | `Chorus2` | 16 | live | `chorus-ensemble` | D |
| Compressor | `Compressor2` | 23 | live | `compressor` | X1 |
| Corpus | `Corpus` | 39 | live | `corpus` | D |
| Delay | `Delay` | 27 | live | `delay` | B |
| Drum Buss | `DrumBuss` | 14 | live | `drum-buss` | A |
| Dynamic Tube | `Tube` | 10 | live | `dynamic-tube` | C |
| Echo | `Echo` | 53 | live | `echo` | B |
| Envelope Follower | X0 | X0 | m4l | `envelope-follower` | M |
| EQ Eight | `Eq8` | 84 | live | `eq-eight` | A |
| EQ Three | `FilterEQ3` | 10 | live | `eq-three` | A |
| Erosion | `Erosion2` | 6 | live | `erosion` | C |
| External Audio Effect | `ProxyAudioEffectDevice` | 4 | live | `external-audio-effect` | S |
| Filter Delay | `FilterDelay` | 35 | live | `filter-delay` | B |
| Frequency Shifter | `FrequencyShifter` | 19 | live | 제외 | - |
| Gate | `Gate` | 18 | live | `gate` | A |
| Glue Compressor | `GlueCompressor` | 17 | live | `glue-compressor` | A |
| Grain Delay | `GrainDelay` | 11 | live | `grain-delay` | B |
| Hybrid Reverb | `Hybrid` | 54 | live | `hybrid-reverb` | B |
| LFO | X0 | X0 | m4l | `lfo` | M |
| Limiter | `Limiter` | 13 | live | `limiter` | A |
| Looper | `Looper` | 9 | live | `looper` | B |
| Multiband Dynamics | `MultibandDynamics` | 38 | live | `multiband-dynamics` | A |
| Overdrive | `Overdrive` | 7 | live | `overdrive` | C |
| Pedal | `Pedal` | 10 | live | `pedal` | C |
| Phaser-Flanger | `PhaserNew` | 31 | live | `phaser-flanger` | D |
| Redux | `Redux2` | 10 | live | `redux` | C |
| Resonators | `Resonator` | 37 | live | `resonators` | E |
| Reverb | `Reverb` | 33 | live | `reverb` | B |
| Roar | `Roar` | 91 | live | `roar` | C |
| Saturator | `Saturator` | 19 | live | `saturator` | C |
| Shaper | X0 | X0 | m4l | `shaper` | M |
| Shifter | `Shifter` | 36 | live | `shifter` | D |
| Spectral Resonator | `Transmute` | 20 | live | `spectral-resonator` | E |
| Spectral Time | `Spectral` | 27 | live | `spectral-time` | B |
| Spectrum | `SpectrumAnalyzer` | 1 | live | `spectrum` | A |
| Tuner | `Tuner` | 1 | live | `tuner` | A |
| Utility | `StereoGain` | 12 | live | `utility` | A |
| Vinyl Distortion | `Vinyl` | 14 | live | `vinyl-distortion` | C |
| Vocoder | `Vocoder` | 24 | live | `vocoder` | D |

MIDI 이펙트(15).

| 장치 | `class_name` | 수 | 종류 | 문서 | 묶음 |
|---|---|---|---|---|---|
| Arpeggiator | `MidiArpeggiator` | 21 | live | `arpeggiator` | E |
| CC Control | `MidiCcControl` | 17(12.4.17) | live | `cc-control` | E |
| Chord | `MidiChord` | 29 | live | `chord` | E |
| Envelope MIDI | X0 | X0 | m4l | `envelope-midi` | M |
| Expression Control | X0 | X0 | m4l | `expression-control` | M |
| MIDI Effect Rack | `MidiEffectGroupDevice` | 18 | live | `midi-effect-rack` | S |
| MIDI Monitor | X0 | X0 | m4l | `midi-monitor` | M |
| MPE Control | X0 | X0 | m4l | `mpe-control` | M |
| Note Echo | X0 | X0 | m4l | `note-echo` | M |
| Note Length | `MidiNoteLength` | 10 | live | `note-length` | E |
| Pitch | `MidiPitcher` | 9 | live | `pitch` | E |
| Random | `MidiRandom` | 7 | live | `random` | E |
| Scale | `MidiScale` | 20 | live | `scale` | E |
| Shaper MIDI | X0 | X0 | m4l | `shaper-midi` | M |
| Velocity | `MidiVelocity` | 10 | live | `velocity` | E |

묶음.

| 묶음 | 주제 | 문서 수 | 파라미터 합 | 매뉴얼 | X0를 기다리는 문서 |
|---|---|---|---|---|---|
| X1 | 형식 예시(기반 담당) | 2 | 41 | 30장, 26장 | - |
| A | 다이내믹스, EQ, 유틸리티 | 11 | 215 | 30장 | - |
| B | 딜레이, 리버브, 루프 | 9 | 267 | 30장 | - |
| C | 왜곡, 색채 | 10 | 183 | 30장 | - |
| D | 필터, 모듈레이션, 피치, 보코더 | 8 | 235 + 1개 | 30장 | `auto-pan-tremolo` |
| E | 공명, MIDI 이펙트 | 10 | 180 | 30장, 31장 | `cc-control`(12.4.17의 이름은 `api-findings.md` A6에 있다) |
| S | 랙, External, 드럼 악기 | 7 | 223 + 1개 | 26장, 30장, 32장 | `drum-sampler` |
| M | Max for Live 장치 | 18 | X0 | 34장 | 전부 |

새 문서는 75개다(2 + 11 + 9 + 10 + 8 + 10 + 7 + 18). 묶음끼리 파일이 겹치지 않는다. 묶음 S는 도구 사용법을 쓰므로 `mcp_server/src/ableton_cc/tools/devices.py`의 `insert_chain`, `set_chain`, `get_device pads`와 `phase-7.md` 3.3절의 External 줄을 먼저 읽는다.

## 9. 묶음 작업자 지시문

coordinator가 묶음마다 아래 틀에 묶음 이름과 장치 목록(8절)을 넣어 보낸다.

```
Ableton_CC(<레포 경로>)의 장치 문서 묶음 <묶음>을 쓴다. 설계는 docs/design/phase-7-device-guides.md다.

쓸 파일: .claude/skills/ableton-instruments/<폴더>/<slug>.md (아래 목록만)
<장치 | 폴더 | slug | 매뉴얼 장(8절 묶음 표의 장. 절은 장 안에서 장치 이름으로 찾는다)>

고치면 안 되는 것: 위 목록 밖의 모든 파일. INDEX.md, SKILL.md, guides.py, 테스트, 카탈로그도 고치지 않는다. Live를 조작하는 도구와 스크립트(mcp__ableton__*의 쓰기 도구, scripts/smoke_*.py, dump_*.py)를 부르지 않는다.

먼저 읽을 것
1. docs/design/phase-7-device-guides.md 3절(형식), 8절(장치 표), 이 지시문.
2. 형식 예시: audio-effects/compressor.md (구조 형식은 audio-effects/audio-effect-rack.md).
3. .claude/skills/ableton-instruments/instruments/electric.md (문체와 자세한 정도).

문서 하나를 쓰는 순서
1. 파라미터를 본다: mcp__ableton__device_catalog device="<삽입 이름>" (Live 없이 된다). 도구가 없으면 catalog/devices.json에서 그 장치의 구간만 읽는다. 이름, min, max, items, samples가 사실의 기준이다.
2. 매뉴얼을 읽는다: WebFetch로 https://www.ableton.com/en/live-manual/12/<장>/ (live-audio-effect-reference, live-midi-effect-reference, live-instrument-reference, max-for-live-devices, instrument-drum-and-effect-racks). 한 번에 100000자만 읽히므로 offset을 100000씩 올려 그 장치의 절을 찾는다. 질문은 "이 절의 컨트롤마다 무엇을 하는지 네 말로 요약해라"로 하고 원문을 그대로 달라고 하지 않는다. WebFetch의 답은 작은 모델이 쓴 것이다. 이름과 숫자는 카탈로그와 대조하고, 카탈로그에 없는 이름은 쓰지 않는다.
3. 매뉴얼의 컨트롤 이름을 LOM 이름에 잇는다. 화면의 이름이 LOM 이름과 다르면 뜻 칸에 "장치 화면의 이름은 X다"라고 적는다.
4. 3절의 형식대로 쓴다. Device On을 뺀 모든 파라미터가 표에 있어야 한다. 매뉴얼에 없거나 이름으로 짐작한 뜻에는 [미검증]을 붙인다. 매뉴얼의 문장, 표, 그림을 옮기지 않는다.
5. 레시피의 값은 카탈로그의 범위와 items 안에서 고른다. 단위가 있는 값은 {"text": "..."}, 항목은 {"item": "..."}로 쓴다.
6. 검사: cd mcp_server && uv run pytest "tests/test_instrument_guides.py::test_guide[<slug>]"
   테스트가 틀렸다고 보면 고치지 말고 보고에 적는다.

보고(SubagentHandback 하나)
- 쓴 파일과 글자 수, 문서마다 테스트 결과.
- 문서마다: 표에 넣은 파라미터 수 / 카탈로그의 수, [미검증] 줄의 수와 그 가운데 Live에서 확인해야 할 것.
- 매뉴얼에서 절을 찾지 못한 장치, 카탈로그에 없어서 쓰지 못한 장치.
- 다른 스킬(ableton-sound-design, ableton-mix)의 문장과 어긋나는 사실(예: 파라미터 이름이 다르다).
- 설계나 테스트에서 고쳐야 한다고 본 것.
```

## 10. 문구

`CLAUDE.md` 조작 규칙 7, `INSTRUCTIONS` 4번 줄, `prompt.ts`의 규칙 5는 다른 설계가 고치므로 건드리지 않는다.

### 10.1 `CLAUDE.md`

- 구성 `.claude/` 줄: 그대로(스킬 7개).
- 구성 `catalog/` 줄을 바꾼다: "`catalog/`: 장치 카탈로그(`devices.json`. 이름 목록은 Live의 브라우저에서 얻는다)와 공개용 브라우저 인덱스(`browser_index.json`. User Library는 이 프로젝트가 설치하는 장치만 있고 플러그인 목록은 없다). Live에서 생성한다. 거르지 않은 인덱스는 레포 밖 `~/.config/ableton-cc/browser_index.json`에 쓰고, 있으면 그것이 먼저 읽힌다."
- 검증 명령의 카탈로그 줄을 바꾼다: "카탈로그 생성(Live 열린 상태): `uv run --python 3.11 scripts/dump_device_catalog.py` → `catalog/devices.json`. `scripts/build_browser_index.py`는 로컬 인덱스(`~/.config/ableton-cc/browser_index.json`)를 만든다. 레포의 `catalog/browser_index.json`은 `--public`으로만 만든다(개인 항목을 거른다)."
- 규칙 절에 한 줄을 더한다: "레포는 공개다. Live의 브라우저에서 읽은 User Library 항목, 플러그인 목록, 사용자의 파일 이름을 레포의 파일(카탈로그, 문서, 테스트)과 커밋 메시지에 쓰지 않는다."
- 조작 규칙 9: `` `ableton-instruments`(악기별 파라미터 문서) ``를 `` `ableton-instruments`(장치별 파라미터 문서: 악기, 오디오 이펙트, MIDI 이펙트) ``로.
- 조작 규칙 10을 통째로 바꾼다.

> 10. 장치(악기, 오디오 이펙트, MIDI 이펙트)의 파라미터를 쓰기 전에 그 장치의 문서가 있는지 본다(`device_catalog`의 `guides`, 또는 장치 결과의 `guide`·`chain_guides`). Live의 브라우저에 있는 내장 악기와 이펙트에는 문서가 있다. 있으면 `device_catalog guide="<이름>"`으로 읽고 나서 쓴다. 같은 세션에서 이미 읽은 장치는 다시 읽지 않는다. 장치를 싣고 바로 `set_device`를 하는 `batch`도 문서를 먼저 읽고 보낸다. 문서가 없는 장치(문서가 없는 플러그인, 사용자의 M4L 장치, 옛 장치)는 `device_catalog device="<이름>"`이나 `get_device`에 나온 이름을 쓴다. 문서의 `싣기` 줄이 `load_browser_item`인 장치(Max for Live 장치 등)는 `insert_device`로 싣지 않는다. 플러그인은 문서의 Configure 목록에 있는 이름이 `get_device`에 없으면 쓰지 않고 사용자에게 Configure를 부탁한다.

- 검증 명령의 카탈로그 줄 뒤에 더한다: `장치 문서 확인(빈 세트에서): uv run --python 3.11 scripts/smoke_guides.py --yes`.

### 10.2 MCP 서버

`INSTRUCTIONS` 6번 줄을 통째로 바꾼다.

```
6. Device guides: Live's own instruments, audio effects and MIDI effects have guides (device_catalog lists them). Before setting a device's parameters (also before a batch that loads it and sets it), read its guide once per session with device_catalog guide="<name>". Device results carry "guide" or "chain_guides" as a reminder; a device without one has no guide, so use the names get_device returns. Parameter names that look alike mean different things on different devices.
```

docstring.

| 도구 | 지금 | 바꾼 것 |
|---|---|---|
| `insert_device` | `Names as in device_catalog (presets/racks/plugins: browser_search + load_browser_item).` | `Names as in device_catalog (entries marked via="load_browser_item", presets, racks and plugins: load_browser_item).` |
| `insert_device` | `"guide" names the instrument guide to read with device_catalog` | `"guide" names the device guide to read with device_catalog` |
| `get_device` | `"guide" names the instrument guide to read with device_catalog ("chain_guides" for an Instrument Rack)` | `"guide" names the device guide to read with device_catalog ("chain_guides" for the devices in a rack's chains)` |
| `load_browser_item` | `"guide" or "chain_guides" names the instrument guide to read with device_catalog` | `"guide" or "chain_guides" names the device guide to read with device_catalog` |
| `get_track` | `devices (with "guide" when the instrument has a guide)` | `devices (with "guide" when the device has a guide)` |
| `device_catalog` 둘째, 셋째 줄 | `No args: all devices and the names of the instrument guides; ...` / `guide="<name>" returns the instrument guide (which parameter does what, look-alike names, recipes); read it before changing that instrument's parameters. Read-only. Use these names with insert_device and set_device.` | `No args: all devices and the names of the device guides; query filters by name/class/type; device="auto filter" gives that device's parameters (and, for via="load_browser_item", the browser uri/root/name_path to load it with).` / `guide="<name>" returns the device guide (which parameter does what, look-alike names, recipes, limits); read it before changing that device's parameters. Read-only. Use these names with insert_device and set_device.` |
| `browser_search` 첫 줄 | `...; uses catalog/browser_index.json, falls back to a live search.` | `...; uses the browser index (your local one built by scripts/build_browser_index.py when it exists, else the bundled public one, which leaves out your User Library and plug-ins) and falls back to a live search.` |

`guides.py`의 모듈 docstring과 주석의 "instrument"도 "device"로 맞춘다. `catalog.py`의 모듈 docstring에 로컬 인덱스를 적는다. `INDEX_HINT`의 문구는 그대로다(그 명령이 로컬 인덱스를 만든다). README 세 개와 `docs/`의 설치 문서에서 `build_browser_index.py`를 적은 곳은 X5에서 찾아 같은 뜻으로 맞춘다(그 문장들은 이 설계를 쓸 때 읽지 않았다).

### 10.3 README(세 파일을 같이 고친다)

| 자리 | 지금 | 바꾼 것 |
|---|---|---|
| `README.md` 33행 | `instrument guides` | `device guides` |
| `README.md` 147행 | `Per-instrument guides: which parameter does what` | `Guides for Live's built-in instruments, audio effects and MIDI effects: which parameter does what` |
| `README.ko.md` 33행 | `악기 문서` | `장치 문서` |
| `README.ko.md` 147행 | `악기마다 어느 파라미터가 무엇을 하는지 정리한 악기 문서` | `내장 악기·오디오 이펙트·MIDI 이펙트마다 어느 파라미터가 무엇을 하는지 정리한 장치 문서` |
| `README.ja.md` 33행 | `音源ガイド` | `デバイスガイド` |
| `README.ja.md` 147행 | `音源ごとに、どのパラメーターが何をするかをまとめたガイド` | `内蔵の音源・オーディオエフェクト・MIDI エフェクトごとに、どのパラメーターが何をするかをまとめたガイド` |

개수(스킬 8개, 도구 56개)는 그대로다.

### 10.4 스킬

고칠 자리는 지금 문장으로 찾는다. 행 번호는 2027-01-01의 것이고, 같은 파일을 다른 설계도 고친다.

`ableton-sound-design/SKILL.md`.

- 1절의 "**내장 장치:** `device_catalog`(이름·파라미터·범위·항목)로 보고 `insert_device name="Operator"`로 싣는다."(12행) 끝에 더한다: "`device_catalog`에 `via: "load_browser_item"`이 붙은 장치(Max for Live 장치 등)는 그 항목의 `browser` 값으로 `load_browser_item`을 쓴다."
- 3절 첫 문단 "**악기 파라미터를 바꾸기 전에 그 악기의 문서를 읽는다.** …"(45행)를 통째로 바꾼다: "**장치 파라미터를 바꾸기 전에 그 장치의 문서를 읽는다.** Live의 내장 악기, 오디오 이펙트, MIDI 이펙트에는 문서가 있다. `device_catalog guide="<이름>"`으로 읽는다(세션에서 장치마다 한 번). 싣고 바로 설정하는 batch도 문서를 먼저 읽고 보낸다. 장치 결과의 `guide`가 문서 이름이다. 문서가 없는 장치(플러그인, 사용자의 M4L 장치)는 `device_catalog device="..."`나 `get_device`로 이름을 확인한다. 아래 레시피의 이름이 문서와 다르면 문서의 이름을 쓴다."
- 플러그인 줄(24행)과 드럼킷 줄(54행)은 그대로다.

`ableton-mix/SKILL.md`.

- 4절의 "장치·파라미터 이름은 `device_catalog`로 확인한다."(33행)를 바꾼다: "파라미터 이름과 범위는 장치 문서에 있다. 값을 쓰기 전에 `device_catalog guide="<이름>"`으로 읽는다(`eq-eight`, `channel-eq`, `compressor`, `glue-compressor`, `limiter`, `utility`). 아래는 믹스에서 겨냥할 값이다."

X5에서 두 스킬의 레시피에 적힌 파라미터 이름(`Decay Time`, `Dry/Wet`, `Dry Wet`, `Output`, `Bass Mono`, `Bass Freq`, `Stereo Width`, `Frequency`)을 새 카탈로그와 대조하고, 다르면 카탈로그의 이름으로 고친다.

### 10.5 패널

- `skills.ts` 1~2행의 주석: `Of ableton-instruments only SKILL.md is bundled: the device guides themselves are read with the device_catalog tool (docs/design/phase-7-device-guides.md 4).`
- `prompt.ts` 46행: `the index of instrument guides and how to read one`을 `the list of device guides (instruments, audio effects, MIDI effects) and how to read one`으로.
- `KNOWLEDGE_SKILLS`, `SKILL_NAMES`, `tools.test.ts`의 개수는 그대로다. 번들을 다시 만든다(`npm --prefix m4l/ClaudePanel/agent run build`).

### 10.6 `docs/design/plugin.md`

12절 447행 아래에 한 줄을 더한다: "Phase 7a 확장(`docs/design/phase-7-device-guides.md`)은 장치 문서 75개를 더하고 `catalog/devices.json`을 다시 만든다. 실리는 것이 바뀌므로 `main`에 들어갈 때 patch를 하나 올린다." 244행의 스킬 표와 개수는 그대로다.

## 11. 구현 순서

각 단계 뒤에 적힌 것이 통과해야 다음으로 간다. X0, X1, X4, X5는 한 작업자(기반 담당)가 한다. X2와 X3는 묶음 작업자들이 함께 한다.

1. **X0 카탈로그.** 두 부분이다.
   - **X0a 공개 인덱스(Live 없이 된다. 맨 먼저 한다).** `build_browser_index.py`와 `catalog.py`를 5.1절대로 고치고, 6.3절의 공개 검사와 `test_catalog.py`의 로컬 우선 검사를 쓴다. 거르기 전에, 로컬 인덱스가 아직 없으면 지금 레포 파일을 로컬 경로에 그대로 복사해 둔다(사용자의 User Library 검색이 다음 Live 실행 때까지 끊기지 않는다. 복사본은 레포 밖이다). 그다음 `uv run --python 3.11 scripts/build_browser_index.py --public --from-file catalog/browser_index.json`으로 지금 파일을 거른다. 스크립트, 테스트, 거른 파일을 한 커밋에 넣는다. → 공개 검사가 통과한다. `git diff --stat`에서 `catalog/browser_index.json`이 줄어든 것만 보고, 뺀 항목의 이름을 커밋 메시지나 문서에 옮기지 않는다.
   - **X0b 다시 만들기(Live).** `dump_device_catalog.py`를 5절대로 고친다. 사용자가 Live 12.4.17에서 빈 세트를 연 뒤 `uv run --python 3.11 scripts/dump_device_catalog.py --yes`와 `scripts/build_browser_index.py --public`을 돌린다. `--public` 없이 돌린 것은 로컬 파일에만 쓰인다. 커밋하기 전에 `git status`로 `catalog/` 아래에 이 두 파일 말고 바뀐 것이 없는지 본다. → `failed`가 비었거나 planner가 제외를 정했다. 두 파일의 `live_version`이 같다. 공개 검사가 통과한다. 8절의 `X0` 칸을 채워 `docs/api-findings.md`에 적는다(장치 수, `via`가 `load_browser_item`인 것, M4L의 세 이름 값, 12.4.6과 달라진 파라미터 이름, `--public` 요약의 루트별 개수). 8절의 표에 없는 이름이 덤프됐으면 커밋하지 않고 5절의 [미검증] 첫 줄대로 한다.
   - Live를 쓸 수 없으면 X0a만 하고, X1과 묶음 A, B, C를 12.4.6 카탈로그로 먼저 시작한다. 이때 `test_catalog_sources.py`는 `xfail`이고(6.3절) 색인의 `X0` 행은 키를 비워 둘 수 없으므로 X0 뒤에 넣는다. X0가 끝나면 그 문서들의 테스트를 다시 돌린다. D, E, S의 나머지 문서와 M은 X0 뒤에 한다.
2. **X1 기반.** `guides.py`(4절), `device_catalog`(4.4절), `INDEX.md`(85행과 제외 표), `SKILL.md`(2.1절), 테스트 셋(6절), `compressor.md`, `audio-effect-rack.md`. 기존 악기 문서 10개의 이름을 새 카탈로그에 맞추고 `LEGACY_COVERAGE`를 재서 적는다. → `cd mcp_server && uv run pytest`가 통과한다(없는 문서는 `xfail`). coordinator가 두 예시 문서를 검토한다.
3. **X2 묶음 A, B, C, D, E, S.** 9절의 지시문으로 함께 돌린다. → 묶음마다 `test_guide[<slug>]`가 전부 통과한다.
4. **X3 묶음 M.** X0에서 M4L 장치가 덤프됐고 사용자가 빼라고 하지 않았을 때. → 같은 기준. 덤프가 안 된 장치는 제외 표로 옮기고 색인에서 뺀다.
5. **X4 합치기와 Live 확인.** `COMPLETE = True`. `SKILL.md` 2절의 목록과 3절의 예를 맞춘다. → 전체 `uv run pytest`. 사용자가 빈 세트를 연 뒤 `uv run --python 3.11 scripts/smoke_guides.py --yes`. `[fail]`이 난 레시피와 R4~R8의 결과로 문서를 고치고 다시 돌린다. 결과를 `api-findings.md`에 적는다.
6. **X5 문구와 버전.** 10절 전부, 패널 번들, 버전(사용자가 정할 것 3), `docs/progress.md`. → 6절의 명령 전부, `claude plugin validate .`. 7절의 사용자 확인을 넘긴다.

## 12. 완료 기준

- `cd mcp_server && uv run pytest`가 통과하고 `COMPLETE`가 참이다. `xfail`이 없다.
- `catalog/devices.json`과 `catalog/browser_index.json`이 12.4.17에서 만든 것이고, 브라우저 세 분류의 모든 장치가 색인이나 제외 표에 있다.
- `catalog/browser_index.json`은 `--public`으로 만든 것이다(`public`이 참). 6.3절의 공개 검사가 통과한다: `user_library`에는 `scripts/install.sh`가 설치하는 장치만 있고 `plugins`, `samples`, `packs`, `user_folders` 루트가 없다. `catalog/devices.json`의 `browser`는 내장 장치 모양의 `uri`뿐이다. 이 작업의 커밋, 문서, 보고에 브라우저에서 읽은 개인 항목의 이름이 없다.
- 로컬 인덱스가 있으면 `browser_search` 결과의 `index.file`이 `local`이고 User Library 항목이 찾아진다(사용자 확인. 없으면 `public`).
- 색인의 모든 행에 문서가 있다(제외가 없으면 85개). 제외 표의 항목마다 이유가 있고 끝 보고에 목록으로 적혀 있다.
- `smoke_guides.py`의 D1, D2, D3에 `[fail]`이 없다. R1~R3가 통과했다. R4~R8의 결과가 문서와 `api-findings.md`에 있다.
- 10절의 문구가 들어갔고 `npm --prefix m4l/ClaudePanel/agent test`와 `claude plugin validate .`가 통과한다.
- 사용자가 하는 확인(7절)이 끝났거나, 끝나지 않은 것이 `docs/progress.md`에 이름으로 적혀 있다. 소리는 스크립트가 보지 않는다.

## 13. 미검증 항목

| 항목 | 검증 | 실패하면 |
|---|---|---|
| `Drum Sampler`가 `devices.insert`나 `browser.load`로 실리고 덤프되는지 | X0 | planner에게. 제외 표로 옮길지 정한다 |
| M4L 장치 18개가 `browser.load`로 실리고 파라미터가 다 보이는지 | X0 | 안 되는 장치만 제외 표로 옮긴다 |
| M4L 악기의 `class_name`, 내장 M4L 장치의 `name`·`class_display_name` | X0, R8 | `M4L_CLASSES`와 `guide_for`의 비교 대상을 고친다 |
| 브라우저 세 루트에 팩이나 사용자의 장치가 끼는지 | X0b | 커밋 전에 planner에게 개수와 출처만 알린다. 사용자가 만든 것은 `--skip`으로 빼고 이름을 어디에도 적지 않는다. Ableton의 팩 장치만 제외 표에 적는다 |
| 사용자가 저장한 프리셋이 장치 분류 루트나 `max_for_live` 루트에 보이는지, 그 `uri`의 모양 | X0b의 `--public` 요약(규칙 3, 4, 5로 뺀 개수) | `max_for_live`는 허용 목록이 막고 나머지는 규칙 5가 이름으로 받는다. 그래도 남는 것이 보이면 커밋하지 않고 planner에게 |
| `user_library`에 설치된 이 프로젝트 장치의 `path` 모양(`Claude MIDI`만 확인했다) | X0b의 `[info]` | 허용 경로를 만드는 규칙을 고친다 |
| `--from-file`로 거른 뒤 `browser_search`와 `smoke_ext.py --midi`가 그대로 되는지 | X0a 뒤 `cd mcp_server && uv run pytest`, X0b 뒤 `smoke_ext.py --midi` | 허용 목록을 본다 |
| 12.4.17에서 달라진 파라미터 이름 | X0 뒤의 기존 테스트 | X1에서 기존 문서를 고친다 |
| `Auto Pan-Tremolo`의 `class_name`과 파라미터 | X0 | - |
| 랙 체인의 장치 `name`이 장치 이름 그대로인지 | R1 | 이름 찾기가 놓친다. 악기는 읽기로 찾는다. 이펙트도 읽을지 planner에게 |
| Drum Rack에 체인을 더하고 장치를 넣을 수 있는지, 패드의 노트 | R4 | `drum-rack` 문서에 "사용자가 한다"고 적는다(지금 규칙과 같다) |
| 랙 매크로의 매핑이 LOM에 없는지 | R5 | 있으면 planner에게 알린다 |
| 사이드체인 입력을 LOM으로 고를 수 있는지 | R7 | 문서의 `없음` 행을 결과대로 고친다. 있으면 `lom_set`(허락을 묻는다)으로 하는 법을 한계에 적는다 |
| M4L 모듈레이터의 Map 대상을 LOM으로 정할 수 없는지 | 묶음 M이 카탈로그의 파라미터로 본다 | 파라미터가 있으면 문서에 적는다 |
| `{"text": ...}`로 쓴 값이 그대로 읽히는지 | D4의 `[warn]` | 레시피의 값을 고친다 |
| 기존 악기 문서 10개가 파라미터를 얼마나 다루는지 | X1에서 잰다 | 하한으로만 쓴다 |
| 매뉴얼 26장, 30~32장, 34장의 절 번호(2027-01-01에 웹에서 읽은 것) | 작업자가 문서마다 다시 본다 | 출처 줄을 고친다 |

## 14. 범위 밖과 제외

제외 표에 넣는 것(문서를 쓰지 않는다. 카탈로그에는 있다).

| 장치 | 이유 |
|---|---|
| Frequency Shifter | Live 12 매뉴얼과 브라우저에 없는 옛 장치다. `shifter` 문서의 한계에 한 줄 적는다 |
| (X0에서 덤프하지 못한 장치) | X0의 결과대로 이름과 이유를 적는다 |

범위 밖(카탈로그에도 넣지 않는다). 끝 보고에 이 목록을 그대로 적는다.

- 팩으로 받는 장치(Convolution Reverb 등). 이 컴퓨터의 브라우저 세 분류에 없다.
- 브라우저 `max_for_live` 루트의 빈 틀(Max Audio Effect, Max Instrument, Max MIDI Effect)과 사용자가 만든 M4L 장치. `Claude MIDI`는 `ableton-external` 스킬이 다룬다.
- 서드파티 플러그인. `phase-7.md` 2.5절의 길(Configure, `dump_plugin_catalog.py`)로 하나씩 더한다.
- 옛 이름으로만 실리는 다른 장치가 있는지 찾는 일.
- MIDI Tools(Generators, Transformations). 장치가 아니다.
- 프리셋과 랙 프리셋마다의 문서. 프리셋 안의 장치는 `chain_guides`로 찾는다.
- 이미 있는 악기 문서 10개의 내용 보강(사용자가 정할 것 4).
- `get_session_overview`에 `guide`를 붙이는 일, `_compact_chain`에 `class_name`을 더하는 일. Remote Script를 바꿔야 한다.
- 스킬 이름 바꾸기(사용자가 정할 것 2).
- git 기록에 남은 옛 인덱스의 개인 항목을 지우는 일(사용자가 정할 것 6). 기록을 다시 쓰지 않는다.
- 공개 인덱스에서 팩의 내용을 가려내는 일(사용자가 정할 것 7). `browser.list`가 `BrowserItem.source`를 돌려줘야 해서 Remote Script를 바꿔야 한다.
- 소리 확인. 사용자가 한다.
