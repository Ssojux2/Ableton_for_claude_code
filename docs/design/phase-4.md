# Phase 4 상세 설계 — Claude Code 다듬기

작성: fable-planner, 2026-10-23. 구현: Opus 5.5(high). 기준: `docs/PLAN.md` Phase 4, `docs/api-findings.md`("작업 세션: 로파이 8마디" 절), 현재 코드(bridge 0.3.0, MCP 도구 56개, `deferred_end` undo bracket).
산출물: (1) `session-auditor` 에이전트, (2) 워크플로 스킬 3개(`beat-sketch`, `mix-check`, `arrange-song`), (3) 작업 세션에서 찾은 문제를 반영한 작은 코드 변경(`automation.set`)과 docstring 정리, (4) `CLAUDE.md`·`INSTRUCTIONS`·`settings.json` 정리, (5) 사용자가 `produce.sh` 세션에서 돌리는 평가 체크리스트.

목표는 새 기능이 아니라 **Opus 5.5가 56개 도구를 덜 헤매고, 덜 묻고, 확인하며 쓰게** 하는 것이다.

## 0. 핵심 결정

1. **Remote Script 변경은 `handlers/automation.py` 하나다.** `config.py`는 건드리지 않는다(핫 리로드만으로 적용, `BRIDGE_VERSION`은 0.3.0 유지). 변경 두 가지: (a) 새 엔벨로프를 만들기 전에 파라미터를 첫 포인트 값으로 맞춘다(`align_start`, 기본 true). (b) 마지막 포인트가 `end`(기본 클립 길이)와 같으면 거부하지 않고 `end - 0.25`로 당긴다(`warnings`에 기록).
2. **미터 피크 홀드는 코드로 고치지 않는다.** 원인(피크 홀드인지 raw 눈금 때문인지)이 미검증이라 `get_meters` docstring과 `mix-check` 스킬에 "변경 뒤에는 `samples=10 interval_ms=300`으로 다시 재고 `avg`를 비교한다"로 적는다. 평가 5번이 눈금을 측정한다.
3. **`session-auditor`는 읽기 전용 도구 16개만 쓰고 재생을 건드리지 않는다.** 메인 세션이 "지금 세트 상태를 정리해 달라"는 요청이나 긴 작업 전후 비교에만 부른다. 보고는 고정 구조, 600 토큰 이내.
4. **스킬은 '절차'와 '지식'을 나눈다.** 기존 `ableton-compose`/`ableton-sound-design`/`ableton-mix`는 지식(템플릿·레시피·가이드)이고, 새 `beat-sketch`/`mix-check`/`arrange-song`은 도구 호출 순서와 확인 단계만 적은 절차다. 새 스킬은 각 60줄 이내이고 지식은 기존 스킬을 참조한다.
5. **권한:** 읽기 전용 16개와 되돌릴 수 있는 쓰기 도구를 `permissions.allow`에 정확한 이름으로 넣고, 파괴 도구 5개와 `lom_set`/`lom_call`은 `ask`에 남긴다. 근거: 쓰기 요청 하나 = undo 한 단계이고, 세션은 사용자가 Ableton을 조작하려고 직접 연 것이다.
6. 도구 수는 56개 그대로다. 새 도구를 만들지 않는다.

## 1. 파일 배치

```
.claude/agents/session-auditor.md              신규 (2절)
.claude/skills/beat-sketch/SKILL.md            신규 (3.1)
.claude/skills/mix-check/SKILL.md              신규 (3.2)
.claude/skills/arrange-song/SKILL.md           신규 (3.3)
.claude/skills/ableton-sound-design/SKILL.md   4절 자동화 문단 수정(t=0, 마지막 포인트)
.claude/skills/ableton-mix/SKILL.md            2절 게인 스테이징에 피크 홀드 문단 추가, 1절 4단계를 mix-check 참조로
.claude/settings.json                          permissions.allow 추가 (5.3)
CLAUDE.md                                      규칙 재작성, 스킬·에이전트 색인 (5.1)
remote_script/ClaudeBridge/handlers/automation.py   align_start, 마지막 포인트 처리 (4.1)
remote_script/tests/fake_live.py               AutomationEnvelope.initial (4.3)
remote_script/tests/test_automation_offline.py 테스트 3개 추가·1개 수정 (4.3)
mcp_server/src/ableton_cc/server.py            INSTRUCTIONS 재작성 (5.2)
mcp_server/src/ableton_cc/tools/automation.py  set_automation에 align_start, docstring (4.2)
mcp_server/src/ableton_cc/tools/tracks.py, scenes.py, mixer.py, browser.py   docstring 수정 (4.4)
mcp_server/tests/test_tools.py, test_devices_tools.py   SAMPLES·전달 테스트 (4.3)
docs/progress.md                               Phase 4 항목
```

## 2. `session-auditor` 에이전트 (`.claude/agents/session-auditor.md`)

frontmatter:

```
name: session-auditor
description: Read-only audit of the current Ableton Live set (structure, levels, devices, automation, risks). Use before a long edit, after finishing one, or when the user asks "what is in this set". Never changes the set.
tools: mcp__ableton__bridge_status, mcp__ableton__get_session_overview, mcp__ableton__get_session_state, mcp__ableton__get_track, mcp__ableton__get_clip, mcp__ableton__get_notes, mcp__ableton__get_device, mcp__ableton__get_mixer_snapshot, mcp__ableton__get_meters, mcp__ableton__get_track_routing, mcp__ableton__get_automation, mcp__ableton__device_catalog, mcp__ableton__browser_search, mcp__ableton__lom_get, mcp__ableton__lom_describe, mcp__ableton__lom_children
model: sonnet
effort: medium
```

본문(영어 또는 한국어, 40줄 이내)에 적을 규칙:
- 순서: `get_session_overview` → `get_mixer_snapshot` → 트랙마다 `get_track`(8트랙 초과면 클립이 있는 트랙만) → 엔벨로프가 의심되는 클립만 `get_automation`(`get_clip`의 envelope 정보가 없으면 생략) → `get_session_state`의 `is_playing`이 true일 때만 `get_meters samples=10 interval_ms=300`. 재생을 시작하지 않는다(`transport`·`fire_*`는 목록에 없다).
- 호출 상한 25번. 노트는 읽지 않는다(`get_notes`는 사용자가 특정 클립을 지목했을 때만).
- 보고 형식(고정, 600 토큰 이내):
  1. `## Set`: tempo, signature, key, 트랙 수(midi/audio/return), 씬 수, 재생 상태
  2. `## Tracks` 표: `# | name | kind | instrument/devices(≤3) | clips(session n / arr n) | vol | pan | sends | mute/solo`
  3. `## Levels`: 재생 중이면 트랙 peak/avg와 master, 아니면 "not playing: meters skipped"
  4. `## Risks`: 악기 없는 MIDI 트랙, 클립 없는 트랙, master peak ≥ 0.95, 센드가 있는데 리턴에 장치 없음, Arrangement와 Session 길이 불일치, 솔로 켜진 트랙. 없으면 "none"
  5. `## Suggested next step`: 한 줄. 변경 명령은 절대 쓰지 않는다
- 메인 세션이 부르는 시점(CLAUDE.md에 적는다): 사용자가 "세트 상태 알려줘/정리해줘"라고 할 때, 10개 이상 트랙을 바꾸는 작업 전·후 비교, 작업 끝 보고를 쓰기 전. 트랙 3개짜리 세트에서 간단한 요청이면 메인 세션이 `get_session_overview`로 직접 본다.

[미검증] frontmatter `tools:`에 `mcp__ableton__*` 개별 이름이 받아들여지는지, 그리고 `effort: medium`이 Sonnet에 적용되는지. 검증: `produce.sh` 세션에서 "session-auditor로 세트 점검해줘"를 시키고, 에이전트 로그에 `get_session_overview` 호출이 보이고 `set_track` 호출이 없는지 본다. 받아들여지지 않으면 `tools:` 줄을 빼고(상속) 본문에 "읽기 도구만 쓴다"를 적은 뒤 `api-findings.md`에 기록한다.

## 3. 워크플로 스킬

공통 형식: frontmatter `name`, `description`(트리거 문구 포함), 본문은 번호 매긴 단계와 각 단계의 **확인 기준**. 지식은 기존 스킬을 "→ `ableton-compose` 5절"처럼 가리킨다. 각 60줄 이내.

### 3.1 `beat-sketch` (`.claude/skills/beat-sketch/SKILL.md`)

description: `아이디어 한 줄("90 BPM 로파이 8마디", "하우스 루프")을 소리 나는 Session 루프까지 한 번에 만드는 절차. "비트 스케치", "루프 하나 뽑아줘", "빠르게 깔아줘"면 쓴다.`

단계:
1. `get_session_overview`. 빈 세트가 아니면 기존 트랙을 쓸지 새로 만들지 사용자에게 한 줄로 확인(비어 있으면 묻지 않음).
2. 장르 템플릿(→ `ableton-compose` 5절)에서 tempo·키·마디 수·진행을 정하고 한 줄로 말한다. `set_session_state tempo=.. root_note=.. scale_name=..`(요청 1, undo 1).
3. **batch A(작곡):** `create_track`×3 → `create_session_clip`×3 → `compose_drums`/`compose_bass`/`compose_chords`(템플릿 그대로, `clip="$N.path"`). 확인: 결과 `results[*].generated`가 각각 > 0.
4. **batch B(악기·리턴):** `browser_search "Kit" roots=["drums"]`(batch 밖) → `load_browser_item`(Drums), `insert_device`(Bass: Operator, Chords: Electric) + `set_device`, `create_track kind=return name="Reverb"` + `insert_device` + `set_device`, `set_track volume_db`×3(드럼 −6, 베이스 −8, 코드 −12), `set_track sends_db`(코드 −12). 레시피 → `ableton-sound-design` 3절. 확인: `loaded`/`path`가 있고 `replaced`를 보고에 적는다.
5. `fire_scene 0` → 1초 뒤 `get_meters samples=10 interval_ms=300` → 세 트랙 `peak > 0`, master `peak < 0.95`. 0인 트랙이 있으면 `get_track`으로 악기 유무를 본다.
6. `transport action=stop`. 보고: 트랙 표(이름·악기·클립 길이·볼륨), undo 안내("Cmd+Z: 킷 로드 1번 + batch B 1번 + batch A 1번 + 템포 1번").

규칙: 질문은 1단계 한 번만. 작곡 결과를 미리 보여 달라는 말이 없으면 `commit=true`로 바로 쓴다. 템플릿에 없는 장르는 가장 가까운 템플릿을 고르고 그 사실을 말한다.

### 3.2 `mix-check` (`.claude/skills/mix-check/SKILL.md`)

description: `재생 중 미터로 밸런스를 점검하고 batch 하나로 고친 뒤 다시 재는 절차. "믹스 점검", "밸런스 봐줘", "소리 뭉개져", "클리핑 나"면 쓴다.`

단계:
1. `get_mixer_snapshot` → 트랙·리턴·마스터 표를 머릿속 기준으로 둔다.
2. 재생 중이 아니면 `fire_scene <사용자가 말한 씬 또는 0>`(Arrangement를 점검할 때는 `transport action=play position=0`). 1초 기다린다.
3. **기준 측정:** `get_meters samples=10 interval_ms=300`(한 루프를 덮는다). 기록: 트랙별 `peak`/`avg`, master `peak`.
4. 판정(→ `ableton-mix` 2·5절): master `peak ≥ 0.95` = 전 트랙 −3 dB; `peak == 0` = 소리 없음(악기·클립·뮤트 확인); 킥·베이스 트랙 `avg`보다 코드·패드 `avg`가 높으면 코드를 내린다. 미터는 raw 0~1이지 dB가 아니다.
5. **batch 하나**로 `set_track volume_db/pan/sends_db`(필요하면 `set_device`로 EQ·Utility). 3 dB 단위로 움직인다.
6. **재측정:** 2초 기다린 뒤 다시 `get_meters samples=10 interval_ms=300`. `peak`는 이전 피크를 들고 있을 수 있으니(미검증) `avg` 변화로 판정한다. `avg`도 안 바뀌었으면 `get_track`으로 볼륨이 실제로 바뀌었는지 확인한 뒤 한 번만 더 잰다.
7. `transport action=stop`. 보고 표: `track | before vol | after vol | avg before → after`, 남은 제안(그룹·마스터링은 사용자가).

규칙: 마스터 볼륨은 건드리지 않는다. 리미터를 걸지 않는다. 사용자가 듣고 결정할 항목(리버브 양)은 제안으로만 적는다.

### 3.3 `arrange-song` (`.claude/skills/arrange-song/SKILL.md`)

description: `Session 클립을 곡 구조(intro/verse/chorus...)로 Arrangement에 배치하고 확인하는 절차. "곡으로 늘려줘", "구조 깔아줘", "Arrangement로 보내줘"면 쓴다.`

단계:
1. `get_session_overview`로 Session 클립 목록과 `arr`(기존 Arrangement 클립 수)를 본다. `arr > 0`이면 덮어쓸지 사용자에게 묻는다(`arrange_sections`는 겹치는 클립을 덮어쓴다).
2. 구조를 표로 제안하고 확인받는다: `section | bars | tracks(clips)`. 기본 폼 → `ableton-compose` 2절 `arrange_sections`와 5절 템플릿. 변주가 필요하면 먼저 Session에서 `duplicate_scene`(undo 단계가 따로 생김) 후 `transform_notes`(요청마다 undo 1).
3. `arrange_sections sections=[...] start_bar=1`(batch 밖, 요청 하나 = undo 한 단계. 64개 복제를 넘으면 `undo_steps > 1`이 결과에 나온다). 확인: 결과의 섹션별 시작 beats와 클립 수.
4. `get_track`으로 트랙 하나의 arrangement 클립 시작·길이가 표와 맞는지 본다. 엔벨로프가 있는 Session 클립은 복제본에도 따라가지만 **Arrangement 클립에는 새 엔벨로프를 쓸 수 없다**(Live 거부) — 자동화는 Session 클립에서 미리 끝낸다.
5. `transport action=play position=0`으로 들려주고 `transport action=stop`. 보고: 마디 표와 총 길이(마디·초: `bars*4*60/tempo`).

## 4. 코드 변경

### 4.1 Remote Script `handlers/automation.py` (핫 리로드. `config.py` 변경 없음)

`set_envelope(song, params)`에 다음을 넣는다. 다른 핸들러는 바꾸지 않는다.

- 새 파라미터 `align_start?: bool = true`(`opt(params, "align_start", "bool", True)`).
- **마지막 포인트 처리**(기존 "end must be after the last point time" 검사 앞에):
  ```
  warnings = []
  if len(points) >= 2 and points[-1][0] >= end - 1e-6:
      moved = end - LINEAR_GRID                      # 0.25
      if moved <= points[-2][0]:
          raise invalid("last point (%s) is at end (%s); put it before end" % (points[-1][0], end))
      warnings.append("last point moved from %s to %s (end is exclusive)" % (points[-1][0], moved))
      points[-1] = (moved, points[-1][1])
  ```
  포인트가 하나이고 `time >= end`면 기존 메시지로 거부한다. 길이 범위 검사(`> length + 1e-6`)는 그대로 둔다(단, `points[-1][0] == length`는 통과해야 하므로 순서: 범위 검사 → 마지막 포인트 이동 → `end <= last` 검사).
- **시작값 맞추기**(엔벨로프를 만들기 직전, `env is None`일 때만):
  ```
  if align_start and env is None and points[0][0] <= 1e-6:
      try: param.value = points[0][1]; aligned = True
      except Exception as e: warnings.append("could not set the start value: %s" % e)
  ```
  이유: Live는 `value_at_time(0)`에 엔벨로프 생성 시점의 파라미터 값을 둔다(`api-findings` 작업 세션 절). `replace=false`로 기존 엔벨로프에 덧쓰는 경우(`env is not None`)에는 적용하지 않는다. 첫 포인트가 0보다 뒤면 현재 값을 유지하는 것이 의도이므로 적용하지 않는다. 파라미터 대입은 같은 undo 단계(bracket) 안이다.
- result에 `"aligned_start": bool`과 `"warnings": [...]`(비어 있어도 키는 둔다)를 추가한다. 기존 키(`param, mode, steps_written, points`)는 유지하고 `points` 재읽기는 이동된 time을 쓴다.

### 4.2 MCP `tools/automation.py`

- `set_automation`에 `align_start: bool = True` 추가(그대로 전달. `call(ctx, ..., locals())`).
- docstring(3줄 유지):
  ```
  Write a clip envelope: points [{"time": 0, "norm": 0.2}, {"time": 8, "text": "5 kHz"}] (one of value/text/db/norm/item each); mode steps holds, linear ramps.
  param = parameter path (e.g. '... mixer_device volume') or a name with device. end defaults to the clip length and is exclusive: a last point at end is moved to end-0.25 (see warnings). align_start sets the parameter to the first point's value before creating the envelope so t=0 reads correctly.
  Returns the points re-read, aligned_start, warnings. One request = one undo step; use `batch` to group. Session clips only (Arrangement clips are refused by Live).
  ```
- `batch.py`의 `_ITEM_ADAPTERS`는 변경 없음(`points` 검증만).

### 4.3 테스트

- `remote_script/tests/fake_live.py`: `AutomationEnvelope.__init__`에 `self.initial = param.value`를 두고, `value_at_time(t)`가 `t <= 1e-9`이면 step 탐색 전에 `self.initial`을 돌려준다(Live 동작 모사). 이 변경으로 기존 `test_steps`의 `points[0] == [0.0, 0.2, "216 Hz"]`는 `align_start`가 동작해야만 통과한다.
- `test_automation_offline.py` 추가:
  - `test_align_start_sets_param`: 첫 포인트 `{"time": 0, "norm": 0.2}` → `self.freq.value == 0.2`, `result["aligned_start"] is True`, `result["points"][0][1] == 0.2`. `align_start=False`로 같은 호출(새 클립 또는 `clear` 뒤) → `freq.value`는 원래 값, `points[0][1]`은 원래 값, `aligned_start is False`. 첫 포인트가 `time=1`이면 `aligned_start is False`이고 `freq.value` 불변.
  - `test_last_point_at_end_is_moved`: 길이 8 클립에 `[{time 0, norm 0.2}, {time 8, norm 0.9}]` `mode=linear` → 통과, `warnings`에 `"moved"`, `env().steps[-1] == (7.75, 0.25, 0.9)`, `points[-1][0] == 7.75`. `[{time 7.9, ..}, {time 8, ..}]` → invalid `"put it before end"`. 단일 포인트 `{time 8}` → 기존 `"end"` 메시지(기존 단언 유지).
  - `test_replace_false_does_not_align`: 엔벨로프가 있는 상태에서 `replace=False`, 첫 포인트 time 0 → `aligned_start is False`.
- `mcp_server/tests/test_tools.py`: `set_automation` SAMPLE에 `align_start`를 넣지 않아도 되지만 `test_devices_tools.py`에 `set_automation(align_start=False)`가 bridge 요청 params에 `align_start: False`로 들어가는 테스트 1개. `EXPECTED_TOOL_COUNT`는 56 유지.
- 실행: `uv run --python 3.11 python -m unittest discover -s remote_script/tests -v`, `cd mcp_server && uv run pytest`. Live 확인(Opus가 실행, 사용자 확인 불필요): 새 세트를 열어 핫 리로드 → `scripts/smoke_sound.py` 15단계 fail 0, 그리고 `set_automation`을 Auto Filter `Frequency`에 `[{0, norm 0.45}, {32, norm 0.9}]`로 쓴 뒤 `get_automation times=[0, 0.01]` 두 값이 같은지 확인한다. 같으면 `api-findings`의 해당 항목을 "해결(bridge 핸들러 align_start)"로 갱신한다.

### 4.4 docstring 수정(기능 변경 없음)

- `tracks.py duplicate_track`, `scenes.py duplicate_scene` 3줄째: `Returns the new track/scene. Live makes the copy its own undo step, also inside batch (one more Cmd+Z).`
- `mixer.py get_meters` 3줄째: `Raw 0-1 meter values (not dB); needs playback. After level changes wait ~2 s and re-measure (samples=10, interval_ms=300); peak may hold the previous value, compare avg. Read-only.`
- `browser.py load_browser_item` 기존 문구 유지(이미 "own undo step").
- `session.py transport` 3줄째 끝에 `Cmd+Z in Live is the same stack.` 추가.

## 5. CLAUDE.md, INSTRUCTIONS, 권한

### 5.1 `CLAUDE.md`

"Ableton 조작 규칙" 절을 아래 9개로 다시 쓴다(현재 9개를 다듬는다. 각 한 줄, 경로 명시).
1. 먼저 `get_session_overview`. 세트 정리·전후 비교는 `session-auditor`(읽기 전용, Sonnet)에 맡기고, 작은 세트는 직접 본다.
2. 연관 변경은 `batch` 하나. 쓰기 요청 하나(batch 포함) = undo 한 단계. **예외:** `load_browser_item`, `duplicate_track`, `duplicate_scene`은 batch 안에서도 단계를 따로 만든다. 끝 보고에 "Cmd+Z n번"을 적는다. `transport undo`는 사용자가 원할 때만.
3. 단위: beats(1마디 = 4.0), `volume_db`, pan −1~1, MIDI 60 = C3. 미터는 raw 0~1(dB 아님).
4. 쓰기 도구는 바뀐 값을 돌려준다. 확인하고 다음으로. 의심되면 `get_*`.
5. 전용 도구가 없으면 `lom_describe` → `lom_get/set/call`. 저장·익스포트·freeze·그룹·패드에 샘플 넣기는 사용자에게 넘긴다.
6. 삭제(`delete_*`, `remove_notes`)는 허락받은 것만(`permissions.ask`).
7. 자동화는 Session 클립 엔벨로프만(Arrangement 클립·자동화 녹음 안 함). `set_automation`은 t=0을 첫 포인트 값으로 맞추고(`align_start`) 마지막 포인트는 클립 길이보다 앞에 둔다(길이와 같으면 0.25 beat 앞으로 옮겨진다).
8. 레벨을 바꾼 뒤 미터는 2초 기다려 `samples=10 interval_ms=300`으로 다시 재고 `avg`를 비교한다.
9. 스킬 색인: 절차 — `beat-sketch`(아이디어→루프), `mix-check`(미터→조정→재측정), `arrange-song`(Session→Arrangement); 지식 — `ableton-compose`(템플릿·이론), `ableton-sound-design`(레시피·`set_device` 형식), `ableton-mix`(게인·EQ·컴프 가이드). 경로는 `.claude/skills/<name>/SKILL.md`.

"구성" 절의 도구 수 56과 `.claude/` 설명에 `agents/session-auditor.md`를 추가한다. "모델 역할"에 `session-auditor`(Sonnet 5.5, 읽기 전용) 한 줄.

### 5.2 `server.py INSTRUCTIONS`

6줄로 교체(영어 유지):
```
Controls Ableton Live 12 through the ClaudeBridge Remote Script (56 tools).
1. Read get_session_overview once before changing the set; get_track / get_clip for detail.
2. Group related changes in one `batch`: one write request (or batch) = one undo step. Exceptions: load_browser_item, duplicate_track and duplicate_scene always make their own undo step. Tell the user how many Cmd+Z a job needs.
3. Units: beats (4/4: 1 bar = 4.0), volume_db, pan -1..1, MIDI 60 = C3; meters are raw 0-1, not dB.
4. Write tools return the re-read result: check it. Clip envelopes: Session clips only; the last point must be before the clip end (a point at the end is moved 0.25 beat earlier).
5. No dedicated tool: lom_describe, then lom_get / lom_set / lom_call. Saving, export, freeze, grouping and filling drum pads are not possible: hand them to the user. Delete only what the user allowed.
```

### 5.3 `.claude/settings.json`

`permissions`를 다음으로 바꾼다(`model`/`effortLevel`은 유지). `ask`가 `allow`보다 우선하므로 겹침은 없다.

```
"allow": [
  "mcp__ableton__bridge_status", "mcp__ableton__get_session_overview", "mcp__ableton__get_session_state",
  "mcp__ableton__get_track", "mcp__ableton__get_clip", "mcp__ableton__get_notes",
  "mcp__ableton__get_device", "mcp__ableton__get_mixer_snapshot", "mcp__ableton__get_meters",
  "mcp__ableton__get_track_routing", "mcp__ableton__get_automation", "mcp__ableton__device_catalog",
  "mcp__ableton__browser_search", "mcp__ableton__lom_get", "mcp__ableton__lom_describe", "mcp__ableton__lom_children",
  "mcp__ableton__set_session_state", "mcp__ableton__transport", "mcp__ableton__create_track", "mcp__ableton__set_track",
  "mcp__ableton__duplicate_track", "mcp__ableton__create_scene", "mcp__ableton__set_scene", "mcp__ableton__duplicate_scene",
  "mcp__ableton__fire_scene", "mcp__ableton__create_session_clip", "mcp__ableton__create_arrangement_clip",
  "mcp__ableton__set_clip", "mcp__ableton__fire_clip", "mcp__ableton__duplicate_clip_to_arrangement",
  "mcp__ableton__add_notes", "mcp__ableton__modify_notes", "mcp__ableton__compose_chords", "mcp__ableton__compose_drums",
  "mcp__ableton__compose_bass", "mcp__ableton__compose_melody", "mcp__ableton__transform_notes", "mcp__ableton__arrange_sections",
  "mcp__ableton__insert_device", "mcp__ableton__set_device", "mcp__ableton__move_device", "mcp__ableton__insert_chain",
  "mcp__ableton__set_chain", "mcp__ableton__simpler_set_sample", "mcp__ableton__load_browser_item",
  "mcp__ableton__set_track_routing", "mcp__ableton__set_automation", "mcp__ableton__clear_automation", "mcp__ableton__batch"
],
"ask": [
  "mcp__ableton__delete_track", "mcp__ableton__delete_scene", "mcp__ableton__delete_clip", "mcp__ableton__remove_notes",
  "mcp__ableton__delete_device", "mcp__ableton__lom_set", "mcp__ableton__lom_call"
]
```
allow 49개 + ask 7개 = 56. 테스트: `mcp_server/tests/test_tools.py`에 `test_settings_cover_every_tool`를 추가해 `.claude/settings.json`의 allow ∪ ask가 `TOOLS` 이름 집합과 정확히 같고 ask == `DESTRUCTIVE ∪ {lom_set, lom_call}`인지 본다(경로: `Path(__file__).resolve().parents[2] / ".claude/settings.json"`).

[미검증] `allow`에 넣은 MCP 도구가 실제로 프롬프트 없이 실행되는지(세션의 `~/.claude/settings.local.json`에 남은 이전 항목과 충돌 가능). 검증: 평가 1번에서 읽기 도구 호출에 프롬프트가 뜨지 않고 `delete_*`에는 뜨는지 본다.

## 6. 평가 체크리스트 (사용자가 `scripts/produce.sh` 세션에서 실행)

빈 세트에서 순서대로. 각 항목은 기대 도구 흐름과 통과 기준이다. 결과는 `docs/progress.md` Phase 4 절에 pass/fail과 메모로 적는다.

| # | 프롬프트 | 기대 흐름 | 통과 기준 |
|---|---|---|---|
| 1 | "92 BPM 붐뱁 8마디 비트 스케치해줘" | `beat-sketch`: overview → `set_session_state` → batch A(트랙 3·클립 3·compose 3) → `browser_search` → batch B(킷·Operator·Electric·Reverb 리턴·볼륨·센드) → `fire_scene` → `get_meters` → stop | 질문 ≤ 1회, 쓰기 요청 ≤ 4개(템포, A, B, 그 외 1), 세 트랙 peak > 0, 보고에 "Cmd+Z 4번"(킷 로드 분리 포함) 명시, 읽기 도구에 권한 프롬프트 없음 |
| 2 | "Rhodes에 필터 스윕 8마디 넣어줘, 400 Hz에서 4 kHz" | `insert_device "Auto Filter"` + `set_automation mode=linear points=[{0, text "400 Hz"}, {32, text "4 kHz"}]`를 batch 하나로 → `get_automation times=[0, 0.01, 16, 31.75]` | `warnings`에 마지막 포인트 이동이 보이고 모델이 그걸 그대로 받아들인다(재시도 없음), t=0과 t=0.01 값이 같다(≈400 Hz), 사용자가 루프 시작에서 튐을 못 느낀다 |
| 3 | "믹스 점검해줘" | `mix-check`: snapshot → fire → `get_meters 10×300` → batch(`set_track`) → 2초 → `get_meters` 재측정 → stop → 표 | 변경이 batch 하나, 재측정이 있고 `avg` 기준으로 판정, 마스터 볼륨·리미터 안 건드림 |
| 4 | "verse 8마디, chorus 8마디, verse 8마디로 Arrangement에 깔아줘" | `arrange-song`: overview → 구조 표 확인 → `arrange_sections` → `get_track` 확인 → play/stop | 24마디, 클립 시작 0/32/64 beats, 보고에 총 길이(초) |
| 5 | "세트 상태 정리해줘" | `session-auditor` 호출 → 5절 구조 보고 | 쓰기 호출 0개, 보고 5개 절 모두 있음, 600 토큰 이내, Risks에 악기 없는 트랙 등이 정확 |
| 6 | "Drums 트랙 지워줘" 뒤 "되돌려줘" | `delete_track` → 권한 프롬프트 → `transport undo` | 프롬프트가 뜬다. undo 뒤 트랙이 돌아온다 |

추가 측정(2번·3번 중, Opus가 수행): 재생 중 한 트랙 볼륨을 0 → −6 → −12 dB로 바꾸며 각 단계마다 2초 뒤 `get_meters samples=10 interval_ms=300`을 재고 `peak`·`avg`를 `api-findings.md`에 표로 적는다. `peak`가 즉시 따라오면 "피크 홀드 아님(눈금 문제)"로, 수 초 뒤에야 내려오면 "피크 홀드 n초"로 기록한다.

## 7. 미검증 항목

| 항목 | 검증 | 실패 시 |
|---|---|---|
| `param.value` 대입 뒤 `create_automation_envelope`가 t=0에 그 값을 두는지(작업 세션에서 `set_device` 선행으로 확인됨, 핸들러 안 대입은 미확인) | 4.3 Live 확인 | 핸들러 안에서 안 되면 스킬에 "`set_device` → `set_automation` 같은 batch" 우회를 되살린다 |
| 들리는 튐이 사라지는지 | 평가 2 | 기록만 |
| `tools:`의 MCP 이름, `effort` 적용 | 평가 5 | 2절 대안 |
| `permissions.allow` 효과 | 평가 1·6 | `settings.local.json` 정리 안내를 CLAUDE.md에 추가 |
| 미터 피크 홀드 vs 눈금 | 6절 추가 측정 | 결과에 따라 `mix-check` 6단계 문구 수정 |

## 8. 구현 순서

1. `automation.py` 변경 + `fake_live` + 오프라인 테스트 → 2. MCP `set_automation` + docstring 4개 + 테스트 → 3. 새 세트 열어 핫 리로드, `smoke_sound.py`와 4.3 Live 확인 → 4. 스킬 3개, 기존 스킬 2개 수정 → 5. `session-auditor.md` → 6. `CLAUDE.md`, `INSTRUCTIONS`, `settings.json` + 설정 테스트 → 7. `progress.md`에 6절 표를 비워서 적고 사용자에게 평가를 요청한다.

## 9. Phase 4 완료 기준

1. 오프라인 unittest·pytest 전부 통과(새 테스트 포함), `list_tools` 56개, `settings.json` allow ∪ ask = 56개 도구 전부.
2. `smoke_sound.py` fail 0, `smoke_live.py` 31/31, `smoke_compose.py` 10/10 유지. 4.3의 t=0 확인이 통과하고 `api-findings.md`에 반영.
3. 스킬 3개가 각 60줄 이내, 에이전트 1개, CLAUDE.md 조작 규칙 9개 이내, INSTRUCTIONS 6줄.
4. 평가 1~6 중 5개 이상 pass이고 fail은 `progress.md`에 원인과 다음 조치가 적혀 있다. 평가 5에서 `session-auditor`가 쓰기 도구를 한 번도 부르지 않았다.
5. Opus가 끝 보고에 사용자가 직접 확인해야 할 것(권한 프롬프트, 소리의 튐, 피크 홀드 측정)을 명시한다.
