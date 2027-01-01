# API 확인 결과 (Phase 0 probe)

- Live 12.4.6, Python 3.11.6, bridge 0.1.0
- 생성: 2026-10-22T13:27:24 (`scripts/probe_live.py`)
- 자동 생성 파일이다. 표는 손으로 고치지 않는다. 메모는 맨 아래 manual notes 구역에 쓴다.

| API | exists | works | notes |
|---|---|---|---|
| Song.begin_undo_step / end_undo_step (undo 묶음) | yes | no | {"n0": 4, "n_now": 5, "state": {"track": true, "has_clip": true, "volume": 0.85}, "can_undo": true, "can_redo": true, "undo_track_left": true} |
| Song.undo (한 tick의 변경 → undo 1회) | yes | yes | {"n0": 4, "n_now": 4, "state": {"track": false}, "can_undo": true, "can_redo": true, "undo_track_left": false} |
| Song.create_midi_track | yes | yes | {"return_type": "Track", "has_midi_input": true} |
| Song.create_audio_track | yes | - | 기능 확인 안 함 (존재만 확인) |
| Song.move_device | yes | yes | {"before": ["OriginalSimpler", "StereoGain", "Eq8"], "return_type": "int", "after": ["OriginalSimpler", "Eq8", "StereoGain"]} |
| Song.scale_name / root_note / scale_mode | yes | yes | {"scale_name": "Major", "root_note": 0, "scale_mode": true, "scale_intervals": [0, 2, 4, 5, 7, 9, 11], "tuning_system": "None", "written": 1, "restored": 0} |
| Song.scale_intervals | yes | - | 기능 확인 안 함 (존재만 확인) |
| Song.tuning_system | yes | - | 기능 확인 안 함 (존재만 확인) |
| Track.insert_device (Simpler) | yes | yes | {"return_type": "SimplerDevice", "devices": ["OriginalSimpler"]} |
| Track.insert_device (Utility) | yes | yes | {"return_type": "Device", "devices": ["OriginalSimpler", "StereoGain"], "class_name": "StereoGain"} |
| Track.create_midi_clip (Arrangement) | yes | yes | {"return_type": "Clip", "arrangement_clips": 1, "is_arrangement_clip": true} |
| Track.create_audio_clip (Arrangement) | yes | yes | {"return_type": "Clip", "arrangement_clips": 1} |
| Track.take_lanes / create_take_lane | yes | yes | {"return_type": "TakeLane", "before": 0, "after": 1} |
| Track.duplicate_clip_to_arrangement | yes | - | 기능 확인 안 함 (존재만 확인) |
| Clip notes API (add_new_notes / get_notes_extended / apply_note_modifications) | yes | yes | {"add_return": "<Base.IntU64Vector object at 0x1377fca40>", "first_read": [60], "second_read": [62]} |
| Clip.create_automation_envelope / AutomationEnvelope.insert_step | yes | yes | {"before": "None", "create_return": "Envelope", "value_at_0.5": 0.5, "envelope_exists_after": true} |
| DeviceParameter.display_value | yes | yes | {"display_value": 0.0, "display_value_type": "float", "str_for_value": "0.0 dB"} |
| SimplerDevice.replace_sample | yes | yes | {"return_type": "NoneType", "sample_file": "/Users/ssojux2/.config/ableton-cc/probe/probe_tone.wav"} |
| RackDevice.insert_chain | yes | yes | {"class_name": "AudioEffectGroupDevice", "can_have_chains": true, "return_type": "Chain", "chains_before": 0, "chains_after": 1} |
| Browser.load_item | yes | yes | {"visits": 45, "item_name": "Utility", "item_uri": "query:AudioFx#Utility", "prev_selected": "CC_PROBE_MIDI", "devices_before": 4, "devices_after": 5} |
| Application.browser | yes | - | 기능 확인 안 함 (존재만 확인) |

## Raw errors

- **undo_verify** (fail): `None: None`
  - detail: `{"n0": 4, "n_now": 5, "state": {"track": true, "has_clip": true, "volume": 0.85}, "can_undo": true, "can_redo": true, "undo_track_left": true}`

## Undo 실험

새 트랙 + 클립 + 볼륨 0.5를 한 tick에 만든 뒤, undo를 한 번씩(각각 다른 tick) 부르며 상태를 본다.

| 실험 | 단계 | 트랙 수 | 상태 | can_undo / can_redo |
|---|---|---|---|---|
| grouped | 준비 (group=True) | 5 | {"track": true, "has_clip": true, "volume": 0.5} | - / - |
| grouped | undo 1회 후 (fail) | 5 | {"track": true, "has_clip": true, "volume": 0.85} | True / True |
| grouped | undo 2회 후 (pass) | 4 | {"track": false} | True / True |
| ungrouped | 준비 (group=False) | 5 | {"track": true, "has_clip": true, "volume": 0.5} | - / - |
| ungrouped | undo 1회 후 (pass) | 4 | {"track": false} | True / True |

<!-- manual notes -->

## 구현 메모 (Phase 0, Opus)

- 설계와 다르게 구현한 부분 2가지 (`docs/design/phase-0.md` 5.2절 기준):
  - `move_device`: 설계대로 Utility를 index 0(Simpler 앞)으로 옮기면 MIDI 트랙에서 오디오 이펙트가 악기 앞에 오게 되어 Live가 거부할 수 있다. 그래서 EQ Eight를 하나 더 넣고 `[Simpler, Utility, EQ8] → [Simpler, EQ8, Utility]`로 옮겨서 확인한다.
  - check 순서: `rack_insert_chain`을 `browser_load_item`보다 먼저 실행한다. 그래야 recheck에서 장치 수 기대값이 고정된다.
- `insert_device_utility`의 통과 기준에 `class_name == "StereoGain"`을 넣었다. Utility의 내부 클래스 이름이 StereoGain이기 때문이다.

## Probe 결과 해석 (2026-10-22, Live 12.4.6)

### Undo: 한 tick 안의 변경은 Live가 알아서 undo 한 단계로 묶는다

- **실험:** 트랙 생성, 클립 생성, 볼륨 0.5 변경을 한 tick에 실행한 뒤, undo를 tick마다 한 번씩 불렀다(위 "Undo 실험" 표).
  - **묶음 없이(ungrouped):** undo 1회로 세 변경이 모두 되돌아갔다.
  - **`begin_undo_step`/`end_undo_step`로 감쌌을 때(grouped):** undo가 2회 필요했다. 1회째는 볼륨만 되돌렸다(0.5 → 0.85). 2회째에 트랙과 클립이 사라졌다.
- **결론:**
  - Live는 Remote Script가 한 tick 안에 만든 변경을 자동으로 undo 한 단계로 묶는다.
  - 같은 tick 안에서 `begin_undo_step`/`end_undo_step`를 부르면 오히려 단계가 둘로 쪼개진다.
- **Phase 1 설계에 반영할 것:**
  - PLAN의 "batch를 `begin_undo_step`/`end_undo_step`로 감싼다"는 계획을 바꾼다. batch는 **한 job, 한 tick 안에서 끝까지 실행**하고, undo 호출은 넣지 않는다. 그러면 Cmd+Z 한 번으로 batch 전체가 되돌아간다.
  - 여러 tick에 걸친 작업(재생하면서 하는 자동화 녹음 등)은 undo 한 단계로 묶을 수 없다. 이런 작업은 도구 설명에 그 사실을 적는다.
  - 여러 tick에 걸친 변경을 `begin`/`end`로 묶을 수 있는지는 확인하지 않았다. 필요해지면 따로 실험한다.
- probe 표에서 이 행이 "no"인 것은 실패가 아니다. 위 동작을 기록한 것이다.

### DeviceParameter.display_value

- 글자가 아니라 숫자(float)다. 볼륨 0 dB면 `0.0`이다.
- 화면에 보이는 글자("0.0 dB")는 `str_for_value(value)`로 얻는다.
- MCP 도구는 두 값을 모두 돌려준다.

### Phase 1에서 쓸 수 있다고 확인된 API

- `Track.insert_device`: Simpler와 Utility로 확인했다. Utility의 `class_name`은 `StereoGain`, Simpler는 `OriginalSimpler`다.
- `Song.move_device(device, track, index)`: 반환값은 int다.
- `Track.create_midi_clip(start, length)`, `Track.create_audio_clip(path, position)`: Arrangement에 클립을 만든다.
- `Track.create_take_lane()`
- 노트 API: `add_new_notes`는 note id 벡터를 돌려준다. `get_notes_extended`, `apply_note_modifications`
- clip envelope: `create_automation_envelope(param)`, `insert_step(time, duration, value)`, `value_at_time`
- `SimplerDevice.replace_sample(path)`: 즉시 반영된다.
- `RackDevice.insert_chain(index)`: Chain을 돌려준다.
- `Browser.load_item(item)`: `song.view.selected_track`에 즉시 로드된다. Utility의 URI는 `query:AudioFx#Utility`이고, `audio_effects`에서 45번 방문 만에 찾았다.
- `Song.root_note` 쓰기. `scale_mode`는 bool이다. `tuning_system`은 기본 세트에서 None이다.

## Undo 해석 정정 (2026-10-22, Fable, escalation 001)

- 위 "Undo: 한 tick 안의 변경은 Live가 알아서 undo 한 단계로 묶는다" 절의 결론은 틀렸다. Live는 스크립트 변경으로 연 undo 단계를 tick 경계에서 닫지 않는다. 닫는 동작이 올 때까지 여러 요청·tick·연결의 변경이 한 단계에 쌓인다.
- 확인된 닫는 동작: `Song.undo`/`redo`(실제 되돌리기), `start_playing`(stop과 묶어 확인), `duplicate_track`(자기 단계를 따로 만든다), `end_undo_step`(Phase 0 grouped 데이터). 닫지 않는 것: 트랙 생성·설정·삭제, 파라미터·tempo·위치·선택 변경, 정지 상태의 `stop_playing`, 되돌릴 것이 없는 `redo`, 시간 경과, 재접속.
- Phase 0 ungrouped 실험이 통과한 이유는 prepare 앞에 열린 단계가 없었기 때문이다. 근거와 실험 표: `docs/escalations/001-batch-undo-duplicate-track.md`의 해결 절.
- 그래서 bridge 0.2.0에서는 "요청 하나 = undo 한 단계"와 "batch 하나 = Cmd+Z 한 번"이 모두 성립하지 않는다. 고치려면 begin/end_undo_step 사용 여부를 설계에서 다시 정해야 한다.

결정과 측정: docs/design/phase-1-undo.md, docs/undo-experiments.json.
- `Song.duplicate_track`(그리고 `duplicate_scene`으로 추정)은 bridge의 undo 묶음 안에서도 자기 undo 단계를 따로 만든다. batch 안에 복제가 있으면 Cmd+Z가 두 번 필요하다(undo-experiments s7).
- `config.py`는 핫 리로드되지 않는다. 그래서 새 세트만 열면 `BRIDGE_VERSION`이 이전 값으로 보인다. 0.2.1은 Live를 재시작해야 보인다.

## Phase 2 smoke (2026-10-22, `scripts/smoke_compose.py`)

- `scale_intervals`는 int 목록으로 직렬화된다.
- `theory.SCALES`의 26개 이름과 간격은 Live 12.4.6과 모두 일치한다.
- batch 하나(클립 3개와 노트)는 `transport undo` 한 번에 사라지고, `redo` 한 번에 되살아난다.
- `duplicate_clip_to_arrangement` 복제본의 길이는 세션 클립의 `length`(루프 길이)와 같다.
  - 예: `loop_end=4`로 줄인 8박 클립의 복제본은 4박이다. `markers`는 `[0, 8]` 그대로다.
  - 그래서 `arrange_sections`는 `clips.get`의 `length`로 다음 위치를 계산하면 된다.
- 복제 40개짜리 batch는 1.1초 걸렸다. batch 시간 제한(30초)과 64개 단위 분할은 그대로 둔다.

## Phase 3 smoke (2026-10-23, `scripts/smoke_sound.py` 32 pass / 0 fail / 11 info)

- `Device.type`의 `to_json` 값은 `'instrument'`(enum `.name`)다.
- Live 내장 Python에는 `difflib`이 있다(`'volme'`가 Volume으로 풀렸다).
- 파라미터 쓰기:
  - Operator 파라미터는 195개다.
  - `{"db": -12}` → "-12 dB", `{"item": "High-pass"}`, `{"norm": 0.5}` 모두 정확하다.
  - text 왕복 오차는 0.01 % 이내다.
- Rack:
  - `Chain.insert_device`, `Chain.delete_device`가 된다. `move_device`로 체인 안에 넣을 수도 있다.
  - `ChainMixerDevice`의 volume/mute 쓰기가 된다.
  - **장치를 옮기면 뒤 장치들의 인덱스(경로)가 바뀐다.** 옮긴 뒤에는 결과의 `target`과 `devices` 경로를 쓴다.
- 브라우저:
  - `audio_effects` 1단계 목록은 47개이고 2 ms 걸렸다.
  - `find Utility`는 1059번 방문해서 찾았다.
  - `drums` 2단계 목록은 146개(pending 17)이고 5 ms 걸렸다.
- `browser.load`:
  - 악기가 있는 트랙에 악기를 로드하면 **교체된다**(`replaced=true`, 300~770 ms).
  - batch 안에서도 **undo 단계를 따로 만든다**. batch를 undo 한 번 하면 로드만 되돌아가고, 같은 batch에서 만든 트랙은 남는다. `load_browser_item`·`batch` 도구 설명과 sound-design 스킬에 적었다.
- `insert_device`로 악기가 있는 트랙에 두 번째 악기를 넣으면 Live가 거부한다("Device chains cannot have more than one instrument each").
- Drum Rack 킷(`505 Core Kit.adg`) 로드 뒤 채워진 패드는 16개다. DrumPad 멤버는 `chains, mute, name, note, solo`다.
- Simpler `replace_sample`이 된다. `playback_mode` 쓰기도 된다.
- 리턴 트랙:
  - 이름을 주면 Live가 글자를 붙인다(`CC_SOUND_RET` → `C-CC_SOUND_RET`). 이름으로 정리할 때는 부분 일치로 찾는다.
  - 리턴 트랙에 `insert_device`가 된다. `crossfade_assign` 쓰기도 된다.
- 라우팅:
  - Live 12의 마스터 출력 이름은 **"Main"**이다(출력 목록: Ext. Out, Main, 다른 트랙들, Sends Only).
  - routing 객체의 `identifier`는 None으로 나온다. `display_name`은 정상이다.
  - 모니터 in/auto/off 쓰기가 된다.
- 미터:
  - Operator로 C3를 재생하는 중 트랙 `output_meter_level` 피크는 0.87이었다(raw).
  - `tracks.create`는 새 트랙을 선택 트랙으로 만든다.
- 자동화:
  - Session 클립 엔벨로프의 steps·linear·clear, 믹서 볼륨 엔벨로프가 된다.
  - **Arrangement 클립 엔벨로프는 Live가 거부한다**("Not a session clip"). 도구 설명과 스킬에 적었다.

## Phase 3 카탈로그 (2026-10-23)

- `catalog/devices.json`: 장치 65개를 덤프했다. 실패는 2개다.
  - `Drum Sampler`, `Auto Pan`이 "Device ... not found"로 실패했다. Live 12.4.6에서 이름이 다르거나 없다. 확인되면 `scripts/dump_device_catalog.py`의 목록을 고친다.
- 레시피 이름 확인:
  - Utility의 게인 파라미터는 `Output`이다(`Gain` 없음).
  - Echo의 믹스 파라미터는 `Dry Wet`이고, Reverb·Redux는 `Dry/Wet`이다.
- `catalog/browser_index.json`: 항목 8611개, 52.5초, 1.9 MB.
  - 루트별: instruments 2500, drums 2998, audio_effects 1032, midi_effects 150, sounds 1856, plugins 42, max_for_live 3, user_library 30.
  - user_library는 30개인데 41초 걸렸다. 폴더를 펼치는 비용이 크다.
- `browser_search`가 인덱스만으로 `Utility`, `Electric`, `505 Core Kit.adg`를 찾는다(Live 요청 없음).


## 작업 세션: 로파이 8마디 (2026-10-23)

- 클립 엔벨로프의 시작값:
  - `create_automation_envelope(param)` 뒤 `insert_step(0, 0.25, v)`를 넣어도 `value_at_time(0)`은 **엔벨로프를 만들 때의 파라미터 값**을 돌려준다. 0.01부터는 `v`가 나온다. Auto Filter `Frequency`가 4 kHz인 상태에서 0.45(448 Hz)로 시작하는 스윕을 쓰자 t=0만 4.00 kHz로 읽혔다.
  - 루프 시작에서 잠깐 튈 수 있다. 우회: 엔벨로프를 쓰기 전에 `set_device`로 파라미터를 첫 포인트 값에 맞춘다(같은 batch에서 `clear_automation` → `set_device` → `set_automation`). 이렇게 하면 t=0도 448 Hz로 읽힌다.
  - 들리는 차이가 있는지는 확인하지 않았다(사용자 확인 필요).
- `set_automation` 마지막 포인트를 클립 길이(32.0)와 같게 주면 `end must be after the last point time`으로 거부된다. 마지막 포인트는 길이보다 앞(예: 31.75)에 둔다.
- 미터: 트랙 볼륨을 −3 dB 내린 직후 20회(300 ms 간격) 샘플의 peak는 거의 그대로였고 avg만 내려갔다. 미터가 이전 피크를 잠깐 들고 있는 것으로 보인다. 변경 뒤에는 한 번 더 재서 비교한다.


## 작업 세션: 테크 하우스 드랍 16마디 (2026-10-23)

- Auto Filter(`AutoFilter2`)의 `LFO Rate`는 quantized(0~21)인데 **`value_items`가 비어 있다**. 표시 문자열은 `str_for_value`로만 나온다(8=`1/2`, 10=`1/3`, 12=`1/4`, 14=`1/6`, 21=`1/64`).
  - 그래서 `set_device {"LFO Rate": {"text": "1/4"}}`가 항목 매칭을 건너뛰고 숫자로 읽혔다. `display_number`가 `1/4`와 `1/64`를 모두 1로 읽어 범위 끝인 21(`1/64`)로 갔다.
  - 고침(`handlers/common.py`):
    - quantized 파라미터는 각 단계의 `str_for_value`와 text를 먼저 그대로 비교한다(대소문자·공백 무시).
    - `display_number`는 `a/b`를 분수로 읽는다(`1/4` → 0.25).
  - Live 안에서는 다시 확인하지 않았다(새 세트를 열어 Remote Script를 다시 읽어야 한다).
- House Stab(.adg) 랙 안에는 `Chord` 장치(−2, +2, +3, +7 st)가 있다. 노트 하나를 치면 m9 화음이 난다(F → Fm9, Bb → Bbm9).

## Phase 4 확인 (2026-10-23, bridge 0.3.0 + `handlers/automation.py` 핫 리로드)

- smoke: `smoke_sound` 32/0(info 11), `smoke_live` 31/31, `smoke_compose` 10/10
- `set_automation align_start`:
  - Auto Filter `Frequency`를 4 kHz로 둔 상태에서 `[{0, "400 Hz"}, {32, "4 kHz"}]` linear를 썼다.
  - 결과는 `aligned_start=true`, `warnings=["last point moved from 32.0 to 31.75 (end is exclusive)"]`.
  - 읽은 값: t=0 **400 Hz**, t=0.01 400 Hz, t=16 1.25 kHz, t=31.75 3.93 kHz. 작업 세션에서 찾은 t=0 문제는 **해결됐다**(bridge 핸들러의 `align_start`).
- Auto Filter `LFO Rate` text: `{"text": "1/4"}` → "1/4", `"1/16"` → "1/16". 작업 세션이 고친 `common.py`가 Live에서 맞게 동작한다.
- 미터(Operator C2 지속음, 재생 중 볼륨을 바꾸고 300 ms 간격으로 10번 샘플):

| 볼륨 | 측정 시점 | peak | avg | 첫 샘플 |
|---|---|---|---|---|
| 0 dB | 바로 | 0.755 | 0.755 | 0.755 |
| 0 dB | 2초 뒤 | 0.832 | 0.771 | 0.755 |
| −6 dB | 바로 | 0.802 | 0.689 | 0.802 |
| −6 dB | 2초 뒤 | 0.753 | 0.684 | 0.677 |
| −12 dB | 바로 | 0.753 | 0.613 | 0.753 |
| −12 dB | 2초 뒤 | 0.674 | 0.611 | 0.598 |

  - **피크 홀드가 있다.** 볼륨을 바꾼 바로 다음 첫 샘플은 이전 단계의 값이다. 바로 잰 3초 창의 peak에는 이전 피크가 남는다. 2초 기다리면 내려간다. `avg`는 바로 따라온다. → `mix-check`의 "2초 뒤 재측정, `avg`로 판정"이 맞다.
  - **눈금은 진폭에 비례하지 않는다.** −6 dB 단계마다 `avg`가 0.07~0.09씩 내려갔다(진폭이라면 절반이어야 한다). 약 0.013/dB인 표시 눈금이다. 트랙끼리 상대 비교에만 쓴다.


## AV 트랙 (2026-10-23, AV-1 진행 중)

설계: `docs/design/av-1.md`. Live에서 아직 확인하지 않은 항목에는 [미검증]을 붙인다.

- **번들 Max는 9.1.5다.** `Ableton Live 12 Suite.app/Contents/App-Resources/Max/Max.app/Contents/Info.plist`에서 읽었다. 설계 1.3절의 "9.1 이상" 조건을 만족한다. `v8.codebox`도 있다.
- **`.amxd`는 생성기가 직접 만든다(설계 0절 4번과 다름).** Live 템플릿 장치(`App-Resources/Misc/Max Devices/Max Audio Effect.amxd`)를 열어 형식을 확인했다.
  - 형식: `ampf` + u32(4) + 타입(`aaaa` 오디오 이펙트, `mmmm` MIDI 이펙트, `iiii` 악기) + `meta` + u32(4) + u32(0) + `ptch` + u32(길이) + 패처 JSON + `"\n\0"`. 길이에는 끝의 `\n\0`가 들어간다.
  - 그래서 사용자가 Max 에디터에서 껍데기를 저장하는 단계가 필요 없다. bpatcher도 쓰지 않으므로 "bpatcher 안의 `live.*`가 LOM에 보이는가" 문제도 없다.
  - JS는 `v8.codebox`에 넣는다. 그래서 "`.amxd` 폴더가 검색 경로에 들어가는가" 문제도 없다.
  - [미검증] Live가 생성된 `.amxd`를 열고 `live.*` 파라미터를 LOM에 보이는지. 실패하면 설계대로 사용자가 Max에서 저장한 껍데기로 돌아간다.
- **`jit.world`의 `displaylink`(Mac 전용)는 기본값이 1이다.** 이 값이 1이면 렌더가 디스플레이 스왑에 맞춰 돌고 `fps`·`interval`은 무시된다(refpage). 설계 2절은 `@fps 60 @sync 0`을 가정했다. 그래서 AV-1 fps 게이트에서는 `Display Link`·`Sync`·`Target FPS`를 측정용 파라미터로 두고 조합별로 잰다. [미검증] displaylink 렌더가 Live UI 스레드 밖에서 도는지.
- **`jit.world` `esc_fullscreen`은 기본값이 1이다.** ESC를 누르면 창이 전체화면으로 간다(refpage는 "sends the window to fullscreen"이라고만 쓴다). 설계 3.3절의 `key 27` 처리는 필요 없다. [미검증] 전체화면에서 ESC를 누르면 해제되는지, 이때 장치의 `Fullscreen` 값이 따라 바뀌지 않는 문제.
- `jit.world`에는 실제 fps를 돌려주는 `getrunning_fps`가 있다. AV-1에서는 draw bang(가운데 아웃렛) 시각으로 `fps.js`가 fps와 최악 프레임 간격을 직접 계산한다.
- `jit.displays`: `count` → `count N`, `coords i` → `coords i …`. refpage는 순서를 "left top bottom right"라고 쓰는데, 다른 도형 순서와 다르다. `window.js`는 두 해석 중 가로형인 쪽을 고른다. [미검증] 실제 순서.
- **Live 확인 (2026-10-23, 생성된 `AV Render.amxd` 첫 로드):**
  - **생성된 `.amxd`가 그대로 열린다.** `browser.load`로 마스터에 올렸다(`MxDeviceAudioEffect`, `live_set master_track devices 0`). `live.*` 파라미터 5개가 LOM에 보이고, `live.menu`의 `items`(`Main, 2, 3, 4`)와 `live.toggle`의 `items`(`off, on`)도 채워진다.
  - **LOM `DeviceParameter.name`은 `parameter_shortname`이다.** longname "Display Link"가 아니라 short "DispLink"가 보였다. 그래서 `resolve_param("Display Link")`가 "ambiguous: Display, DispLink"로 실패했다. → 생성기는 shortname을 longname과 같게 쓴다. LOM 순서는 longname 알파벳순이었다(`Display, Display Link, Fullscreen, …`).
  - **`live.toggle`은 bang을 받으면 값이 뒤집힌다.** init에서 모든 파라미터에 bang을 보냈더니 `Display Link`·`Sync`가 off, `Fullscreen`이 on으로 바뀌었다. → 생성기는 파라미터 값을 `[i]`/`[f]`에 담아 두고 init에서 그것을 다시 보낸다. 패치 안에서 파라미터 박스로 가는 선을 금지하는 테스트를 추가했다(`test_parameters_are_not_driven_from_the_patch`). 바뀐 세 값은 `devices.set`으로 되돌렸다(undo 1단계).
  - **Live 브라우저는 파일 symlink를 목록에 넣지 않는다.** `Max Audio Effect` 폴더가 비어 보였고, 복사본은 바로 보였다(폴더 symlink인 Remote Script는 된다). → `install.sh`는 `.amxd`를 복사한다. 빌드한 뒤에는 `install.sh`를 다시 실행한다.

## Phase 5 Live 확인 (2026-10-26, `panel.log` 기준)

- node.script의 Node는 v22.18.0이다(설계의 18 이상 조건을 만족).
- 장치 폴더의 `agent.js`를 찾았다. 키는 Keychain에서 읽었다. MCP HTTP 서버를 자동으로 띄웠고 도구는 56개다.
- 실제 API 호출이 된다(`claude-opus-5-5`, effort high). 턴마다 캐시 읽기가 5만~7만 토큰으로, 캐시가 적중한다.
- 통과한 항목:
  - 템포 변경
  - 삭제 확인 카드: 승인만 시험했다. 거부 기록은 없다.
  - Stop
  - 붐뱁 비트 스케치(템포·키 → batch → 킷 로드 → 재생 → 미터 → 정지)
  - 로그에 키 없음
- 발견: 모델이 트랙·씬 참조를 숫자 문자열(`"4"`, `"0"`)로 넘기면 bridge가 경로로 해석해 `path must start with live_set` 오류가 난다. 모델이 경로로 다시 시도해 성공하지만 요청이 한 번 헛돈다. `handlers/common.py`의 `_resolve_typed`가 트랙·씬 참조의 숫자 문자열(앞뒤 공백, 음수 포함)을 인덱스로 받도록 고쳤다(2026-10-26, `test_numeric_string_refs_are_indexes`). 클립·슬롯·체인처럼 인덱스가 없는 참조는 그대로 경로만 받는다. Live 12.4.7에서 `tracks.get`으로 확인했다: `"0"` → tracks 0, `" -1 "` → 마지막 트랙, `"9"` → `track index 9 out of range (4)`.
- 장치를 지우면 패널이 띄운 HTTP 서버도 끝난다(`--exit-with-stdin`, `mcp-http.log`에 "Application shutdown complete"가 남는다. `pgrep` 결과는 비어 있었다).
- 미확인: 채팅 창(jweb)과 Browser 중 어느 쪽으로 열렸는지, 삭제 거부, Claude Code와 함께 쓰기.

## Live 12.4.7 업데이트 (2026-10-26)

- Live가 12.4.6에서 12.4.7로 업데이트됐다. 설정·로그 폴더가 `~/Library/Preferences/Ableton/Live 12.4.7/`로 새로 생겼다.
- 레포와 문서에 고정돼 있던 로그 경로 `Live 12.4.6/Log.txt`는 `scripts/live_log.sh`(가장 최신 Live 12 폴더의 Log.txt)로 바꿨다.
- ClaudeBridge 0.3.0은 12.4.7에서도 그대로 뜨고 응답한다(`live_version` 12.4.7, Python 3.11.6). 패널도 12.4.7에서 동작했다.
- smoke 3종을 12.4.7 빈 세트에서 다시 돌렸다(2026-10-26): `smoke_live` 31/31, `smoke_compose` 10/10, `smoke_sound` 32 pass / 0 fail / 11 info. 12.4.6과 같다.
- 아직 확인하지 않은 것: 카탈로그와 브라우저 인덱스는 12.4.6에서 만든 것이다(`live_version` 필드). 다시 만들 때 버전이 바뀐다.

- **렌더 창 표시 확인 (2026-10-26, 사용자):** 고친 빌드를 마스터에 올리면 렌더 창(토러스)이 뜬다. fps 표, 전체화면, 크래시, Max Console은 아직 확인하지 않았다.
- 패널 채팅 입력(2026-10-26, Live 12.4.7, 사용자 확인): Max 안 jweb 창에서 붙여넣기(Cmd+V·버튼), 이미지 첨부(붙여넣기·파일 선택·드래그 앤 드롭), 이미지 질문, 복사가 모두 정상 동작한다.


## 패널 health 확인 보안 수정 (2026-10-26)

- 문제: 패널이 `GET /health`에 bearer 토큰을 실어 보냈다. 다른 로컬 프로세스가 8765 포트를 먼저 잡고 있으면 토큰을 받아 갈 수 있었다.
- 수정: `GET /health?nonce=<hex 32~128자>`는 인증 없이 `proof = HMAC-SHA256(token, "ableton-cc-health:" + nonce)`를 돌려준다(loopback만). 패널은 토큰 없이 nonce를 보내고 proof를 `timingSafeEqual`로 확인한 뒤에만 MCP에 토큰을 보낸다. proof가 틀리면 토큰을 보내지 않고 "the process on the MCP port is not the ableton server" 오류를 낸다.
- 확인: `tests/test_http_mode.py`, `agent/test/health.test.ts`(가짜 서버에 Authorization 헤더가 가지 않음). Live 12.4.7에서 패널을 다시 올려 상태 줄 `ready 56 tools claude-opus-5-5 high key keychain`과 실제 서버의 proof 일치를 확인했다(2026-10-26).
- **fps 게이트 통과 (2026-10-26, 사용자 스크린샷):** 마스터의 AV Render가 `fps 120.0  worst 10 ms`(Display Link on, 기본값)를 보였다. 소리에 따라 토러스가 반응한다. 창 제목은 `002av`로, M4L이 `---av`를 장치별 접두어로 바꾼다. 설계 0절 7번 기준(버퍼 256에서 45 fps)을 넉넉히 넘어서 M4L Jitter로 계속 간다. 버퍼별 표는 아직 비어 있다.
- **AV-1 나머지 구현에서 설계와 달라진 점 (2026-10-26, 아직 Live 미검증):**
  - 스펙트럼은 `pfft~` 대신 `fft~ 1024 1024 0` → `cartopol~` → `jit.poke~ av_spec`(x = `fft~` 셋째 아웃렛의 bin 인덱스)로 만든다. `pfft~`는 별도 패처 파일이 있어야 해서 생성된 `.amxd` 하나로 끝나지 않는다. 창 함수가 없어(사각 창) 누설이 조금 있다.
  - 스펙트로그램 스크롤은 `.jxs` 셰이더 파일 대신 `jit.gl.pix` 안에 GenExpr codebox를 넣는다(`maxpat.gen_pix`). 피드백은 `jit.gl.texture`로 한다. `jit.gl.videoplane`에는 텍스처 오프셋 속성이 없어서 오프셋 방식은 쓰지 않았다.
  - 행 배치는 0~15 슬롯, 16 미배정 AV Send(아무도 안 읽음), 17 마스터다. `jit.spill @offset`은 오프셋부터 행렬 끝까지 내보내므로 마스터를 마지막 행에 둔다. 그래서 행렬이 16 x 18이 됐다.
  - 스코프는 마스터만 그린다. `Scope Source`(슬롯 선택)는 링 버퍼 회전이 필요해서 뒤 단계로 미뤘다.
  - `Main`의 `Torus`는 AV-1 시험 장면이다. `Boxes`는 Off와 Tracks뿐이고, Tracks는 AV Send heartbeat가 2초 안에 움직인 슬롯마다 rms 막대를 그린다. 막대가 보이면 장치 간 named matrix 공유가 되는 것이다.
  - AV Send의 `High Split`는 kHz가 아니라 Hz(1000~8000)다.
  - glcore에서는 굵은 선(`line_width` > 1)이 macOS에서 안 될 수 있다. 그래서 `Line Width` 파라미터는 아직 만들지 않았다.
- **비주얼 업그레이드 (2026-10-26, 사용자 요청 "너무 심플해", 아직 Live 미검증):**
  - 장면(스코프, 막대, 토러스, 스펙트로그램)은 `jit.gl.node ---av @name ---scene @capture 1`에 그린다. 후처리 `jit.gl.pix`가 그 텍스처와 자기 이전 출력을 받아 전체화면 videoplane에 낸다. 후처리 내용은 잔상(조금 확대·회전한 이전 프레임 × decay), 글로우(16탭), 잔상 색 회전, 킥에 반응하는 확대·색수차, 비네트다. fps 글자와 Test Pulse 흰 화면은 ---av 위층에 그려서 후처리를 거치지 않는다(지연 측정용 한 프레임 유지).
  - Max 기본 `jit.gl.pass` 효과는 쓰지 않았다. `bloom`은 HDR 임계값 1.5라서 일반 색으로는 거의 보이지 않을 수 있다. `smear`는 세기를 조절할 bind 파라미터가 없다(`Jitter Tools/media/jitter/passes/*.jxp` 확인).
  - 스코프 기하는 `@draw_mode lines`의 선분 쌍 4096개다. 그래서 여러 줄(미러 파형, 두 고리)을 한 mesh로 그린다. 쓰지 않는 꼭짓점은 화면 밖(9, 9)에 둔다.
  - 파라미터 추가: `Decay`, `Glow`, `Spin`(설계 6.1에 있음), `Color Drift`(새로 만듦). `Main`에 `Radial`을 넣고 기본값으로 했다. AV Render 파라미터는 18개가 됐다.
- **Max Console 오류는 Live 로그에도 남는다 (2026-10-26).** `bash scripts/live_log.sh`가 가리키는 `Log.txt`에 `error: Message from Max: ...`(장치 안에서 나면 `mfl_device ...`)로 찍힌다. 그래서 Max 에디터를 열지 않고도 장치 오류를 읽을 수 있다.
- **Max `trigger`에는 `a`(anything) 타입이 없다 (2026-10-26).** `[t a b]`는 Pd 문법이다. Max는 `a`를 글자 그대로 보낸다. 후처리 `jit.gl.pix`가 장면 텍스처 대신 "a"를 받아(`jit.gl.pix: invalid message a`가 프레임마다 찍힘) 화면이 나오지 않았다. 아무 메시지나 그대로 넘기려면 `l`을 쓴다. `maxpat._layout`이 `a`를 거부하게 했다(`test_trigger_rejects_pd_anything`). 이 로그에서 gen 컴파일 오류는 보이지 않았다.

## 플러그인 설치 확인 (2026-12-30, Claude Code 2.1.358)

`CLAUDE_CONFIG_DIR`를 임시 폴더로 두고 실행했다. 실제 `~/.claude`의 `known_marketplaces.json`과 `installed_plugins.json`은 실행 전후 체크섬이 같았다. 실제 세션은 열지 않았다.

- **GitHub 주소로 바로 설치:** `claude plugin marketplace add Ssojux2/Ableton_for_claude_code`가 레포를 받아 검사한다. `claude plugin install ableton-cc@ableton-cc` 뒤 `plugin list --json`의 `installPath`는 `<설정 폴더>/plugins/cache/ableton-cc/ableton-cc/0.1.0`이다. 캐시 사본에는 레포 전체가 들어간다(5.7 MB, `catalog/`, `m4l/`, `scripts/`, `remote_script/` 포함).
- **캐시 사본에서 서버 실행:** `uv run --directory <캐시>/mcp_server ableton-cc-mcp`가 뜬다. stdio로 `initialize`와 `tools/list`를 보내면 서버 이름 `ableton`과 도구 56개가 온다. 패키지는 `<캐시>/mcp_server/src`에서 읽히므로 `catalog.catalog_dir()`가 `<캐시>/catalog`를 가리킨다(브라우저 인덱스 8611개).
- **캐시 사본의 `install.sh --copy`:** `HOME`을 임시 폴더로 두고 실행했다. ClaudeBridge와 `.amxd` 3개를 복사하고, `m4l/ClaudePanel/dist/agent.js`는 건너뛴다(빌드 안 됨). 토큰을 만들고 `ABLETON_CC_ROOT=<캐시 경로>`와 `ABLETON_CC_UV`를 적는다. 캐시 경로는 버전마다 바뀌는데 이미 있는 줄은 다시 쓰지 않는다. 이 값은 패널만 쓴다.
- **레포를 받아 로컬 경로로 설치:** 새로 받은 사본에서 `claude plugin marketplace add ./Ableton_for_claude_code`와 `plugin install`이 된다. `plugin list --json`의 `readFromFolder`가 받은 폴더이고 `claude mcp list`의 서버 경로도 받은 폴더다. 다만 캐시에도 사본이 하나 생긴다(`installPath`는 `<설정 폴더>/plugins/cache/ableton-cc/ableton-cc/0.1.0`, 5.7 MB).
- **`claude mcp list`:** 두 방법 모두 서버가 `plugin:ableton-cc:ableton` 하나로 보인다. 경로는 각각 캐시와 받은 폴더다. 신뢰하지 않은 폴더라서 연결 검사는 되지 않았다.
- **업데이트는 버전으로 정해진다:** 버전을 0.1.0으로 둔 채 새 커밋 둘을 push한 뒤, GitHub 주소로 설치한 쪽에서 `claude plugin marketplace update ableton-cc`와 `claude plugin update ableton-cc@ableton-cc`를 실행했다. "already at the latest version (0.1.0)"이 나오고 캐시 사본은 옛 커밋 그대로였다(`README.ko.md` 없음). 마켓플레이스 사본에는 새 파일이 있었다. `plugin.json`의 버전을 올리지 않은 커밋은 이 방법의 사용자에게 가지 않는다.
- **로컬 경로 설치의 업데이트:** 받은 폴더에서 `git pull`을 하면 받은 폴더가 바뀐다. `readFromFolder`는 계속 받은 폴더다. 캐시의 사본은 옛 내용 그대로 남는다.
- **GitHub 주소 설치에서 로컬 경로 설치로 옮기기:** `plugin uninstall`, `marketplace remove`, `marketplace add ./Ableton_for_claude_code`, `plugin install` 순서로 된다. 서버 경로가 받은 폴더로 바뀐다. 복사로 설치된 `ClaudeBridge`가 있으면 `install.sh`는 "not a symlink" 오류로 끝난다. `ABLETON_CC_ROOT=` 줄과 복사된 폴더를 지운 뒤 다시 실행하면 symlink가 걸리고 `ABLETON_CC_ROOT`에 받은 폴더가 적힌다(`HOME`을 임시 폴더로 두고 확인).
- **저장소 이름 변경:** `gh repo rename` 뒤에도 옛 주소 `Ssojux2/Ableton_CC`로 `git ls-remote`가 된다. GitHub가 새 주소로 넘겨준다.

## Keychain 명령 확인 (2026-12-31, macOS `security`, 임시 Keychain 파일)

패널의 키 저장(`docs/design/phase-5.md` 10절)을 위해 확인했다. 사용자의 `ableton-cc` 항목은 읽거나 쓰거나 지우지 않았다. Live 안에서는 아직 확인하지 않았다.

- **`security -i`의 종료 코드:** 마지막 명령의 종료 코드를 돌려준다. 같은 항목을 `-U` 없이 다시 더하면 45로 끝난다. 옛 값은 그대로다. 모르는 명령은 1이다. 실패한 명령 뒤에 성공한 명령이 있으면 0이다. 패널은 한 번에 명령 하나만 보내므로 실패를 종료 코드로 알 수 있다.
- **예외:** `add-generic-password`에 없는 Keychain 파일 경로를 주면 0으로 끝난다. 이때 항목은 로그인 Keychain에 만들어진다. `-i`를 쓰지 않아도 같다. 그래서 `SecurityKeychain.write`는 경로가 Keychain 파일인지 먼저 확인한다. 이 확인 때 시험 항목 둘(`ableton-cc-exp`, `ableton-cc-exp2`)이 로그인 Keychain에 만들어졌고 바로 지웠다. `find-generic-password`와 `delete-generic-password`는 같은 경우에 44로 끝난다.
- **서비스가 같고 계정이 다른 항목:** `add-generic-password -U`는 계정이 다르면 항목을 새로 만든다. 옛 항목은 고치지 않는다. `find-generic-password -s`는 먼저 만든 항목을 돌려주었다. 나중 항목을 고쳐도 같았다. `delete-generic-password -s`는 한 번에 하나를 지운다. 먼저 만든 항목부터 지워졌고, 다 지운 뒤에는 44다. 그래서 계정이 다른 옛 항목이 있으면 패널의 저장은 `keychain_mismatch`가 된다.

## Phase 7 확인 (2027-01-01, Live 12.4.17, bridge 0.3.0, `scripts/smoke_ext.py` 7 pass / 0 fail / 59 info)

빈 세트에서 기본 실행(A1~A8과 나중에 더한 A4b~A4f, A10)을 했다. 다섯 번 돌렸다. A4b와 A4c의 숫자는 네 번째 실행, A4d~A4f와 A10의 숫자는 다섯 번째 실행의 것이다. `--audio`(A9)와 `--midi`(B1~B5)는 돌리지 않았다. 설계는 `docs/design/phase-7.md` 3.1절이다.

### 재생 위치 (probe를 돌리다 찾은 것)

- 멈춘 상태에서 `session.set {position: 16}`을 쓰면 다음 tick에 `current_song_time`이 16.0으로 읽힌다.
- 그런데 `Song.start_playing()`은 그 값을 무시하고 0박에서 시작했다. `transport action=play position=16`도 0박에서 시작했다(0.3초 뒤 time=1.39, 템포 120).
- `Song.start_time`은 재생 시작 자리가 아니다(A10). `lom_set`으로 8.0을 쓰면 8.0으로 읽히지만 `play`는 0박에서 시작했다(0.3초 뒤 time=0.608). 재생하고 멈춘 뒤에는 `start_time`이 0.0으로 돌아가 있었다. 멈춘 상태에서 위치를 써도 `start_time`은 바뀌지 않는다. `start_time`이 8.0인 채로 `play position=20`을 줘도 0박에서 시작했다.
- `Song.continue_playing()`은 쓴 위치가 아니라 마지막으로 멈춘 자리에서 이어 간다.
- 재생 중에 `session.set {position: 16}`을 쓰면 그 자리로 뛴다(0.3초 뒤 time=16.597, 템포 60). 통한 방법은 이것 하나다.
- 그래서 `transport`의 `position`은 설명과 다르게 동작한다. `arrange-song`과 `mix-check` 스킬의 `transport action=play position=0`은 `start_time`이 0일 때만 0박에서 시작한다고 봐야 한다. 12.4.6과 12.4.7에서 0이 아닌 값으로 확인한 기록은 없다.
- 지금 도구로 되는 방법: `transport action=play` 다음에 `set_session_state position=<박>`.
- 요청 하나가 0.3~0.4초 걸렸다(쓰기와 읽기 모두). 전에 적은 약 100 ms보다 길다. 까닭은 확인하지 않았다.

### Arrangement 자동화

| 단계 | 결과 |
|---|---|
| A1 | `batch` 하나로 됐다: MIDI 트랙 → Operator → 8박 Session 클립 → `set_automation`(`Volume`, linear, norm 0 → 1) → `duplicate_clip_to_arrangement start_beats=16`. `steps_written=32`, `aligned_start=true`. |
| A2 | **통과.** Session 클립을 실행하지 않고 Arrangement만 재생했다. `Volume`이 18.78박 0.290(−25 dB), 20.79박 0.548(−12 dB), 22.59박 0.806(−1.7 dB)로 커졌다. `automation_state`는 세 번 모두 1이다. 찍힌 박은 값을 읽은 뒤의 위치라서 0.3~0.4박 늦다. |
| A3 | Session 클립은 `has_envelopes=true`, `automation_envelopes`가 1개(`Envelope`, 경로 없음)다. Arrangement 사본은 `has_envelopes=false`, `automation_envelopes`가 0개다. 사본의 자동화는 클립 엔벨로프로 읽히지 않는다. 그래서 Arrangement의 자동화는 `get_automation`으로 읽을 수 없고 재생해서 값을 봐야 한다. |
| A4 | 재생 중에 `set_device {"Volume": {"norm": 0.5}}`를 쓰면 `automation_state`가 2가 되고 값이 0.5에 멈춘다. `lom_call`로 그 파라미터의 `re_enable_automation`을 부르면 1로 돌아오고 값이 다시 움직인다(21.19박 0.613, 22.69박 0.806). `Song.re_enable_automation`도 같다. |
| A4b | Arrangement 자동화가 있는 파라미터에 `set_automation`을 다시 쓰면 자동화가 꺼진다. Session 클립의 엔벨로프를 norm 1 → 0으로 바꿔 썼더니 `align_start`의 쓰기 뒤에 `Volume`이 1.0, `automation_state`가 2가 됐다. 이 상태로 같은 자리(16박)에 다시 복제하고 재생하면 값이 1.0에 멈춰 있다. 그 파라미터의 `re_enable_automation`을 부르면 상태가 1로 돌아오고, 재생하면 값이 0.742 → 0.452 → 0.194로 **작아진다**. 다시 복제한 클립이 그 자리의 자동화를 바꿨다는 뜻이다. 복제 뒤에도 그 자리의 Arrangement 클립은 하나다. |
| A4c | 16박의 Arrangement 클립을 `delete_clip`으로 지워도 자동화는 남는다. 클립이 없는 상태로 재생했는데 `Volume`이 0.710 → 0.452 → 0.194로 움직였고 `automation_state`는 1이다. Arrangement의 자동화는 클립이 아니라 트랙에 붙어 있다. |
| A4d | 범위를 줄여 다시 복제하면 옛 자동화가 남는다. 16~24박에 내려가는 자동화가 있는 상태에서 4박짜리 올라가는 클립을 16박에 복제했다. 16~20박은 새 엔벨로프를 따랐고(0.267 → 0.667), 20~24박은 옛 자동화대로 내려갔다(0.323 → 0.161). |
| A4e | 두 포인트가 같은 값(norm 0.5)인 엔벨로프를 같은 자리에 복제하면 값이 0.5에 멈춘다. `automation_state`는 1이다. 자동화는 남아 있고 값만 묶인다. |
| A4f | **undo는 복제한 자동화까지 되돌린다.** `batch` 하나(Session 클립 → `set_automation` → 복제) 뒤에 undo를 한 번 하면 Session 클립과 Arrangement 클립이 없어지고, `Volume`의 `automation_state`가 0이 되고, 재생해도 값이 0.4에 멈춰 있다. **`re_enable_automation`은 undo 단계를 따로 만들지 않는다.** 고치기 `batch`(내려가는 엔벨로프 → 복제) 뒤에 `re_enable_automation`을 부르고 undo를 한 번 하면 Session 클립의 엔벨로프와 Arrangement 자동화가 모두 고치기 전(올라감)으로 돌아간다. |
| A5 | 노트 4개가 든 Arrangement 클립(32~40박) 위에 엔벨로프만 든 Session 클립을 복제하면 노트 클립이 없어진다. 그 범위에는 복제한 클립 하나만 남고 노트는 0개다. |

- `ableton-sound-design` 4절의 "세션 클립을 Arrangement로 복제하면 엔벨로프가 따라간다"는 맞다(A2).
- 재생하기 전에도 `Volume`의 `automation_state`는 1이었다.
- 그래서 Arrangement 자동화를 고치는 순서는 "Session 클립에 `set_automation` → 같은 자리에 다시 복제 → 그 파라미터의 `re_enable_automation`"이다. `align_start=false`로 쓰면 덮어쓰기를 피할 수 있는지는 확인하지 않았다.
- 지금 도구로는 Arrangement 자동화를 골라서 지울 수 없다. 클립을 지워도 남고, 클립 엔벨로프로 읽히지 않아서 `clear_automation`의 대상도 아니다. 놓은 직후라면 undo로 없어진다(A4f). 같은 자리에 평평한 엔벨로프를 복제하면 값이 한 값에 묶인다(A4e). 자동화 자체를 없애는 것은 사용자가 Live에서 한다.
- 범위를 옮기거나 줄여서 다시 복제하지 않는다. 옛 범위의 자동화가 남는다(A4d).

### 외장 악기 쪽

- **A6 `CC Control`:** `insert_device "CC Control"`이 된다. `class_name`은 `MidiCcControl`, `type`은 `midi_effect`다. 파라미터는 17개다: `Device On`, `Mod Wheel`(처음 표시 0), `Pitch Bend`(0.00), `Pressure`(0), `Custom A`(Off), `Custom B`~`Custom M`(0). Custom 슬롯의 CC 번호를 고르는 파라미터는 목록에 없다.
- **A7 출력 라우팅:** 악기가 없는 MIDI 트랙의 `output.types`는 다른 MIDI 트랙 이름들과 `No Output`뿐이었다. `category`는 트랙이 4, `No Output`이 6이다. 외부 포트가 없어서 쓰기는 하지 않았다. 이 컴퓨터에서 Track 출력이 켜진 MIDI 포트가 없었던 것으로 보인다. 확인하지 않았다.
- **A8 `External Instrument`:** `class_name`은 `ProxyInstrumentDevice`, 이름은 `Ext. Instrument`다. 파라미터는 `Device On`, `Input Gain`(0.00 dB)뿐이다. `lom_describe`에 MIDI To나 Audio From에 해당하는 프로퍼티가 없다. 사용자가 장치에서 고른다.

### MCP 변경 확인 (2027-01-01, 설계 6.3절의 M2, M4~M8)

새 MCP 서버 코드를 프로세스 안에서 띄워 MCP 도구로 불렀다. 9 pass / 0 fail / 19 info. 템포 60, 빈 세트, 임시 트랙의 Operator. 확인 스크립트는 레포에 없다(작업 세션의 임시 폴더에 있었다).

이 방식은 Claude Code의 허락 확인, hook, 패널 정책을 지나지 않는다. 그래서 "허락을 묻지 않는다"는 확인하지 못했다. stdio로 띄운 실제 서버, `produce.sh` 세션, 패널에서도 해 보지 않았다.

| 번호 | 결과 |
|---|---|
| M2 | 멈춘 채 `transport action=play position=16`: `position`이 `{requested: 16.0, time: 16.30, jumped: true}`이고 0.5초 뒤 17.03이다. 재생 중에 다시 불러도 같다(`time` 16.40, `jumped: true`). |
| M3 일부 | `transport action=play position=0`: `time` 0.85, `jumped: true`. 위치를 다시 쓰지 않는다. 첫 박이 한 번만 나는지는 듣지 않았다. |
| M4 | `batch [create_track, transport play]`는 MCP가 거부한다(`ops[1]: 'transport' cannot run inside batch`). 트랙이 생기지 않는다. |
| M5 | 놓기 `batch`: `re_enable`이 `{before: 1, called: false, automation_state: 1}`이고 재생 값이 커진다(0.23 → 0.48 → 0.74). 고치기 `batch`: `{before: 2, called: true, automation_state: 1}`이고 값이 작아진다(0.77 → 0.52 → 0.26). `param`은 `live_set tracks 4 devices 0 parameters 4`로 온다. |
| M6 | 믹서 볼륨(`live_set tracks 4 mixer_device volume`)도 M5와 같다. 놓기 0.34 → 0.49 → 0.65, 고치기 `{before: 2, called: true}` 뒤 0.65 → 0.49 → 0.35. `param`이 경로로 온다. |
| M7 | 멈춘 상태의 `set_device {"Volume": {"norm": 0.5}}`도 자동화를 끈다(`automation_state` 2). `set_device re_enable=["Volume"]`이 `{before: 2, called: true, automation_state: 1}`을 돌려주고 값이 다시 움직인다. `params`와 `re_enable`을 함께 주면 오류다. |
| M7 `batch` | `batch [set_device re_enable=["Volume"]]`도 된다. bridge에는 `devices.get`으로 나가고, 결과는 단독 호출과 같은 `{path, re_enable: [{before: 2, called: true, automation_state: 1}]}`이다. 트랙 만들기부터 복제까지 넣은 놓기 `batch` 하나도 된다(`re_enable`이 `{before: 1, called: false}`). |
| M8 | `batch` 없이 `set_automation re_enable=true` → `duplicate_clip_to_arrangement` 순서도 된다. 복제 뒤 `automation_state`가 1이고 재생 값이 새 엔벨로프를 따른다(0.26 → 0.52 → 0.77). |

하지 않은 것: M3의 나머지(Arrangement에서 다른 자리를 눌러 둔 뒤의 `play`, 첫 박을 귀로 듣기). 사용자가 Live에서 해야 한다. M1과 M9는 아래 2차 확인에서 `transport action=undo`로 쟀다. M5의 "허락을 묻지 않는다"도 위 까닭으로 하지 않았다.

### MCP 변경 확인 2차 (2027-01-01, `scripts/smoke_mcp.py`, 19 pass / 0 fail / 8 info)

`uv run --project mcp_server python scripts/smoke_mcp.py --yes`로 돌렸다. 위 표의 M2, M4~M8이 다시 통과했고 아래가 더해졌다.

| 번호 | 결과 |
|---|---|
| M1a | `create_track` → `transport action=play position=8` → `stop` 뒤 undo 한 번에 트랙이 없어진다. 재생과 위치 쓰기는 undo 단계를 더하지 않는다. |
| M1b | `create_track` → 루프를 켰다 끈 뒤 undo 한 번에 트랙이 없어진다. 루프 쓰기는 undo 단계를 더하지 않는다. |
| M9 | MCP 고치기 `batch`(엔벨로프 다시 쓰기 → 복제)와 그 뒤의 다시 켜기는 undo 한 번에 함께 돌아간다. undo 뒤 재생 값이 그 `batch` 전의 방향으로 움직인다(`automation_state` 1). |
| M6 추가 | 한 Session 클립에 엔벨로프 둘(Operator `Volume`, 트랙 볼륨)을 쓰고 복제해도 둘 다 따라간다. 하나를 고쳐 다시 복제해도 다른 하나는 그대로다. |
| M10 | `set_track`으로 볼륨을 쓰면 트랙 볼륨의 자동화가 꺼진다(`automation_state` 2). 고치기 `batch`의 `re_enable`이 다시 켠다. |
| M11 | `batch [set_automation re_enable=true, create_track]`는 MCP가 보내기 전에 거부한다. |
| M12 | `simpler_set_sample` 앞뒤로 Simpler의 파라미터 63개는 이름과 순서가 같다. |

### 하지 않은 것

- A7의 쓰기(`set_track_routing`으로 포트와 채널). MIDI 포트의 Track 출력을 켠 뒤 다시 돌린다.
- A9(오디오 클립의 엔벨로프). 사용자가 오디오 트랙 `CC_EXT_Audio`의 슬롯 0에 `~/.config/ableton-cc/probe/silence_8beats.wav`를 놓고 `--audio`로 돌린다.
- B1~B5. `Claude MIDI` 장치를 만든 뒤에 한다.
- 소리. probe는 파라미터 값과 `automation_state`만 본다.

### Claude MIDI 확인 (`scripts/smoke_ext.py --yes --midi`, 13 pass / 0 fail / 67 info)

2027-01-01, Live 12.4.17, 빈 세트. `bash scripts/install.sh`와 `scripts/build_browser_index.py`를 돌린 뒤 실행했다. 소리와 실제로 나간 MIDI는 확인하지 않았다(스크립트는 파라미터 값만 읽는다).

| 단계 | 결과 |
|---|---|
| B1 | 생성한 `Claude MIDI.amxd`가 MIDI 트랙에 실린다. `class_name`은 `MxDeviceMidiEffect`이고 파라미터는 41개와 `Device On`이다. 빠진 이름과 남는 이름이 없다 |
| B1 | `MIDI Monitor`는 `insert_device`로 넣을 수 없다(`Device MIDI Monitor not found`). 브라우저에서 실으면 된다 |
| B2 | `set_device`로 `CC 1 Num` 74, `CC 1` 64를 쓰면 그대로 읽힌다. 63.6을 쓰면 64로 읽힌다 |
| B3 | Session 클립의 엔벨로프가 재생 중 `CC 1`을 움직인다(37 → 70 → 102, `automation_state` 1) |
| B3 | Arrangement로 복제한 클립도 `CC 1`을 움직인다(33 → 70 → 102). Session 클립을 실행한 뒤에는 `back_to_arranger`를 꺼야 Arrangement가 재생된다 |
| B3 | Session 클립 재생 중 `set_device`로 값을 쓰면 엔벨로프가 멈춘다(`automation_state` 2) |
| B4 | 멈춘 상태에서 `set_automation`은 첫 포인트 값을 바로 쓴다(0 → 100) |
| B5 | `Resend`를 1, 0으로 쓰면 그대로 읽힌다 |

`scripts/smoke_mcp.py --yes --midi`는 20 pass / 0 fail / 8 info였다(M5: `Claude MIDI`의 `CC 1`에 `re_enable`을 부르면 상태가 1이라 `called: false`).

확인하지 못한 것: 트랙 출력으로 MIDI 메시지가 실제로 나가는지(`MIDI Monitor`나 하드웨어로 사용자가 본다), Bank와 Program의 전송 순서, 세트를 다시 열 때 저장값을 다시 보내는지.

## Arrangement 넘기기 확인 (2027-01-01, `docs/design/arrange-handover.md`)

아래 표는 고치기 전에 Live 12.4.17, bridge 0.3.0의 빈 세트에서 재현한 것이다.

| 항목 | 확인한 것 |
|---|---|
| `Song.back_to_arranger` | Live의 Back to Arrangement 버튼이 켜져 있으면 true다. false를 쓰면 버튼을 누른 것이 된다. true를 쓰면 아무 일도 없다 |
| 쓴 값이 읽히는 때 | false를 쓰고 같은 tick에 읽으면 true다. 다음 요청에서 false로 읽힌다 |
| `fire_scene` 뒤 | 실행한 트랙은 멈춘 뒤에도 Arrangement를 재생하지 않는다. `playing_slot_index`가 0이다. 그 트랙의 `Track.back_to_arranger`가 true다. 다른 트랙의 빈 슬롯도 건드린다. 곡의 값도 true가 된다 |
| `Song.back_to_arranger = false` 뒤 | `transport play position=0`에서 그 트랙의 `playing_slot_index`가 -1이다. 모든 트랙이 돌아온다 |
| `Track.back_to_arranger = false` | 그 트랙만 돌아온다 |
| `session.transport stop` | 같은 tick의 결과는 `is_playing: true`다 |
| `View` | `Song.View`와 `Application.View`의 타입 이름이 모두 `View`다. 그래서 `live_app view`의 기본 요약이 비었고 `focus_view`가 거부됐다. 트랙과 Arrangement 클립의 `view`도 기본 요약이 비었다 |

고친 MCP 서버를 bridge 0.3.0의 Live 12.4.17에 붙여 `smoke_mcp.py --yes`를 돌렸다(2027-01-01, coordinator가 실행). 26 pass / 0 fail / 19 info. H8을 더한 뒤 다시 돌렸다: 31 pass / 0 fail / 19 info. 사용자가 새 세트를 열어 Remote Script를 다시 읽힌 뒤 한 번 더 돌렸다(같은 날, Live 12.4.17): 40 pass / 0 fail / 20 info. `config.py`는 Live를 다시 시작해야 읽히므로 bridge는 버전을 아직 0.3.0으로 알린다. 새 코드가 읽혔는지는 H0이 새 필드와 `live_app view`의 메서드 목록으로 본다.

| 단계 | 옛 bridge(0.3.0) | 다시 읽힌 bridge |
|---|---|---|
| H0 | 옛 bridge로 감지했다. `methods`가 빈 목록이다 | 새 코드로 감지했다. `live_app view`의 `methods`는 `available_main_views`, `focus_view`, `hide_view`, `is_view_visible`, `show_view`다 |
| H1 | 통과. `arrange_sections`와 `transport`의 `arrangement_overridden`이 true이고 경고가 하나씩 있다. `playing_slot_index`는 0이다 | 통과. 옛 bridge와 같다. `get_session_state`, `get_session_overview`, `get_track`의 `arrangement_overridden`도 true다 |
| H2 | 통과. 두 결과가 false이고 경고가 없다. `playing_slot_index`는 -1이다 | 통과. `get_session_state`와 `get_track`은 false다. `get_session_overview`에는 키가 없다(true일 때만 넣는다) |
| H3 | a=1, b=1. `back_to_arrangement`는 undo 단계를 더하지 않는다. 부르기 전에 버튼은 켜져 있었다 | a=1, b=1, c=1. `back_to_arrangement`와 뷰 쓰기 모두 undo 단계를 더하지 않는다 |
| H4 | 재생 중에 돌려놓으면 `arrangement_overridden`이 false, `playing_slot_index`가 -1이 된다. 재생은 이어진다(`is_playing` true, 1.60 → 2.21박) | 같다. `arrangement_overridden`이 false, `playing_slot_index`가 -1이 되고 재생은 이어진다(1.59 → 2.30박) |
| H5 | 통과. `lom_set`의 `value`가 false이고 `note`가 있다. 0을 주면 `is a bool` 오류다 | 통과. `value`가 false이고 `note`가 있다. 0을 주면 받아들인다 |
| H6 | 통과. `needs a newer ClaudeBridge` 오류가 나온다 | 통과. `view`를 `arrangement`, `arrangement`(이미 그 화면), `session`, `session` 순으로 주면 결과의 `view`가 그대로 따라온다. 경고는 없다 |
| H7 | 대상이 아님 | 통과. `live_app view`는 `focused_document_view`와 `browse_mode`, 트랙의 `view`는 `device_insert_mode`와 `is_collapsed`, 클립의 `view`는 `grid_is_triplet`과 `grid_quantization`, 장치의 `view`는 `is_collapsed`를 요약으로 돌려준다. `available_main_views`는 `Browser`, `Arranger`, `Session`, `Detail`, `Detail/Clip`, `Detail/DeviceChain`이다. `scroll_view`는 거부된다(`method not allowed: View.scroll_view`) |
| H8 | 통과(둘째 실행). `get_automation`과 `clear_automation`(param, all)에 `note`가 붙는다. `set_automation`은 보내기 전에 거부되고, 앞뒤의 값(0.2)과 `automation_state`(0)가 같다 | 통과. 다섯 판정이 옛 bridge와 같다 |
| H9 | 통과. `stop`의 `is_playing`이 false다. 다시 읽은 `play`는 true다 | 통과. 옛 bridge와 같다 |

Arrangement 클립에 엔벨로프 도구를 쓸 때(2027-01-01, coordinator가 Live에서 실행. 12.4.17, bridge 0.3.0). Session 클립에 엔벨로프 둘(믹서 볼륨, Operator `Filter Freq`)을 쓰고 `arrange_sections`로 놓은 뒤 그 Arrangement 클립에 불렀다.

- `set_automation`: Live의 `RuntimeError: Not a session clip or parameter belongs to another track.`가 그대로 나온다. 사용자가 본 오류의 다른 후보다.
- `get_automation`: `exists: false`다. 자동화는 따라갔는데(A2, A3) 없다고 읽힌다.
- `clear_automation`(`param`, `all`): `exists_after: false`다. 지운 것이 없는데 지운 것처럼 읽힌다.

고친 뒤에는 `set_automation`을 쓰기 전에 거부하고, 나머지 둘의 결과에 `note`를 붙인다.

다시 읽힌 bridge에서의 회귀 확인(2027-01-01, coordinator가 실행. 빈 세트, 끝난 뒤 트랙 4개·씬 8개·템포 120 그대로):

- `smoke_live.py`: 31 pass / 0 fail.
- `smoke_sound.py`: 32 pass / 0 fail / 11 info. 15e에서 bridge가 Arrangement 클립의 엔벨로프 쓰기를 값을 바꾸기 전에 거부한다(`Nothing was changed.`).
- Remote Script를 다시 읽힌 시각 뒤로 Live의 `Log.txt`에 `Traceback`과 `RemoteScriptError`가 0건이다.

코드를 읽고 찾은 것(Live에서 재지 않았다): bridge 0.3.0의 `set_envelope`는 `align_start`의 첫 값을 파라미터에 쓴 다음에 엔벨로프를 만든다. 그래서 Arrangement 클립에서 거부돼도 첫 값은 쓰였다. 값을 쓰면 Arrangement 자동화가 꺼진다(A4b). MCP 서버와 bridge가 쓰기 전에 거부하게 고쳤다. bridge 0.3.0에 붙으면 `batch` 안의 `set_automation`은 아직 막히지 않는다. H8이 앞뒤 값이 같은지 판정한다.

설계 10절의 항목.

| 번호 | 항목 | 결과 |
|---|---|---|
| 1 | 사용자가 본 오류가 재현한 것과 같은지 | 하지 않음. 사용자가 `produce.sh`에서 본다 |
| 2 | `fire_clip`만으로 곡의 값이 true가 되는지 | 된다. H1과, coordinator가 BridgeClient로 따로 부른 확인에서 봤다 |
| 3 | 재생 중에 돌려놓을 때의 동작 | Session 클립이 멈추고 재생은 이어진다(H4). 소리는 확인하지 않았다 |
| 4 | 돌려놓기와 뷰 쓰기의 undo 단계 | 돌려놓기는 더하지 않는다(H3). 뷰 쓰기는 하지 않음 |
| 5 | `focus_view`가 메인 화면을 바꾸는지 | 하지 않음(H6, 사용자의 눈) |
| 6 | `is_view_visible`, `available_main_views`의 호출과 반환 | 하지 않음(H7) |
| 7 | `Track.View`, `Clip.View`, `Device.View`의 멤버 | 하지 않음(H7) |
| 8 | `play`, `continue`, `stop_all_clips`의 같은 tick 결과 | 하지 않음. H9는 다시 읽은 `play` 결과만 찍으므로 낡았는지는 알 수 없다 |
| 9 | 새 인자가 허락을 묻지 않는지 | 하지 않음. 사용자가 본다 |
| 10 | 그룹 트랙의 `Track.back_to_arranger` | 하지 않음 |
| 11 | 옛 bridge의 `lom.get props=["focused_document_view"]` | 쓰지 않으므로 하지 않음 |
| 12 | Claude Code가 설명을 자르는 길이 | 문서(`code.claude.com/docs/en/mcp`)에서 확인했다. v2.1.296부터 서버 `instructions`와 처음부터 실리는 도구의 설명은 4,096자, 도구 검색으로 싣는 설명은 16,384자다. 그 전에는 2,048자였다. 테스트는 설계대로 2,048자로 묶어 둔다 |

## 장치 카탈로그 다시 만들기 (2027-01-01, Live 12.4.17, `docs/design/phase-7-device-guides.md` 5절)

- `scripts/dump_device_catalog.py`: 장치 86개, 실패 0개. 그중 19개는 `browser.load`로 실었다(`via`가 `load_browser_item`). 확인 전후의 트랙 수는 4로 같다.
- `Drum Sampler`는 `insert_device`로 실리지 않고 `browser.load`로 실린다. `class_name`은 `DrumCell`이고 파라미터는 40개다. 위의 Phase 3 카탈로그에서 실패한 장치다.
- `Auto Pan`은 이름이 `Auto Pan-Tremolo`로 바뀌었다. `class_name`은 `AutoPan2`, 파라미터는 20개다.
- `CC Control`의 `class_name`은 `MidiCcControl`, 파라미터는 17개다.
- Live에 딸려 오는 Max for Live 장치 18개는 `class_name`이 셋뿐이다(`MxDeviceInstrument`, `MxDeviceMidiEffect`, `MxDeviceAudioEffect`). `class_display_name`도 `Max Instrument`처럼 모두 같다. 장치를 가르는 것은 `name`이다. 처음 실었을 때의 `name`은 브라우저의 이름과 같다.
- `name`이 삽입 이름과 다른 장치가 둘 있다. `External Instrument`는 `Ext. Instrument`, `External Audio Effect`는 `Ext. Audio Effect`로 나온다.
- 한 장치 안에 같은 이름의 파라미터가 여럿인 장치가 있다. `set_device`에 이름을 쓰면 맨 앞의 것에 들어간다. 나머지는 인덱스를 키로 쓴다.
  - Expression Control: `Curve A`, `Curve B`, `Link`, `Max`, `Min`, `Curve Type`, `Steps`, `Mid X`, `Mid Y`, `Mod Amount`, `Random Amt`, `Range Max`, `Range Min`, `Fall`, `Rise`, `Smooth Type`
  - Shaper MIDI: `Rate`
  - Corpus: `Width`
  - Envelope Follower: `Delay`
  - LFO: `Rate`
  - Shaper: `Rate`
- 공개 브라우저 인덱스(`catalog/browser_index.json`)는 8547개 항목이다. 개인 항목은 들어 있지 않다.

### 표시 글자 읽기 고침 (2027-01-01, 오프라인)

- bridge의 `display_number`가 `.1`, `.01`처럼 점으로 시작하는 표시를 1로 읽었다. 이제 0.1, 0.01로 읽는다. 카탈로그의 표시 글자를 모두 앞뒤로 견주면 달라지는 것은 Glue Compressor의 `Attack`과 `Release`뿐이다.
- 그래서 Glue Compressor의 `Attack`에 `{"text": ".3"}`을 쓸 수 있을 것이다. Live에서는 확인하지 않았다 [미검증]. Remote Script를 바꾸었으므로 Live에서 새 세트를 열어야 적용된다.
- 고치지 않은 것이 둘 있다. 음 이름(`C2`)은 옥타브 숫자만 읽힌다. `50 / 50`은 분수로 읽힌다. 문서는 이 파라미터에 raw 숫자를 쓴다. 음 이름을 `text`로 쓴 레시피는 테스트가 막는다.

### 장치 문서 확인 (`scripts/smoke_guides.py`)

Live 12.4.17, 2027-01-01. 문서 85개의 레시피 257개와 랙·외장 장치의 절차를 돌렸다. 442 pass / 5 fail / 45 info, 452초. 세트의 트랙은 앞뒤가 같다. 전체 결과는 `docs/guide-smoke-results.json`이다. 소리는 확인하지 않았다.

실패 5개와 원인.

- `meld` 레시피 2와 3, `tension` 레시피 2와 3: 값은 맞는 인덱스에 들어갔지만 결과의 이름이 카탈로그와 달랐다. 종류를 고르는 파라미터가 이 파라미터들의 이름을 바꾼다. 아래의 "다른 값에 따라 이름이 바뀌는 파라미터"를 본다. 문서의 표에 인덱스를 적고 레시피를 인덱스 키로 고쳤다.
- `external-instrument` 절차 2: `input_type`을 `Ext. In`으로 고정해 두었는데 이 컴퓨터의 목록에 그 이름이 없다. 오디오 장치 설정에 따라 다르다. 목록을 먼저 읽는 절차로 고쳤다.

고친 뒤 다시 돌렸다(같은 날, coordinator가 실행): 447 pass / 0 fail / 45 info, 435초. 세트의 트랙은 앞뒤가 같다. `docs/guide-smoke-results.json`은 이 실행의 결과다.

확인한 것.

- Roar를 처음 실으면 `routing_mode_index`가 3(`Multi Band`)이다. 목록은 0부터 Single, Serial, Parallel, Multi Band, Mid Side, Feedback, Delay다.
- Glue Compressor의 `Attack` raw 0~6은 .01, .1, .3, 1, 3, 10, 30이고 `Release` raw 0~6은 .1, .2, .4, .6, .8, 1.2, A다. 점으로 시작하는 `text` 쓰기는 확인하지 않았다. 그때 Live에는 고치기 전의 `display_number`가 읽혀 있었다.
- Hybrid Reverb의 `Ti Rate` raw 13, 16, 19는 1/8, 1/4, 1/2이다. `Vintage` raw 0~4는 Off, Subtle, Old, Older, Extreme이다. Spectral Time의 `Sync Interval` raw 9는 1/4이다.
- LFO의 `{"Rate": {"text": "1/4"}}`는 인덱스 2에 0.25 Hz로 들어간다.
- Auto Shift의 `Root`에 `{"item": "C#"}`을 쓰면 C와 C♯ 가운데 고를 수 없어 거부된다. `{"item": "C♯"}`은 된다.
- Arpeggiator의 `Synced Rate`에 `{"text": "1/16"}`을 쓰면 raw 6, 표시 1/16이 된다.
- `LFO Stereo Mode`의 항목은 Phaser-Flanger에서 Off, On(처음 Off)이고 Shifter에서 Phase, Spin(처음 Spin)이다.
- MIDI Effect Rack의 체인에 `set_chain volume_db`를 쓰면 `chain mixer has no volume`으로 거부된다.
- 빈 Drum Rack에 `insert_chain`이 된다. 새 체인은 `in_note` 36, `out_note` 60, `choke_group` 0이다. 둘째 체인도 36이라서 한 패드에 겹치고, 그 패드의 이름은 `Multi`로 나온다. 세 속성은 `lom_describe`에 쓸 수 있는 것으로 나온다. 쓰지는 않았다.
- Drum Rack의 체인에 Simpler를 `insert_device`로 넣을 수 있고 `simpler_set_sample`도 된다. `Drum Sampler`는 체인에도 `insert_device`로 넣을 수 없다.
- 프리셋 킷의 체인 안 장치는 이름이 패드의 이름이다. 그래서 `chain_guides`가 비어 나온다.

`lom_describe`에 나온 장치 속성. 이름이 있다는 것만 확인했다. 읽은 값은 Roar의 라우팅 모드뿐이고, `lom_set`으로 쓸 수 있는지는 확인하지 않았다 [미검증].

| 장치 | 속성 |
|---|---|
| Compressor | `available_input_routing_types`, `available_input_routing_channels`, `input_routing_type`, `input_routing_channel` |
| CC Control | `custom_bool_target`, `custom_float_target_0`~`custom_float_target_11`, 각각의 `_list` |
| Drum Sampler | `gain` |
| EQ Eight | `global_mode`, `oversample`, `edit_mode` |
| Hybrid Reverb | `ir_category_index`, `ir_category_list`, `ir_file_index`, `ir_file_list`, `ir_attack_time`, `ir_decay_time`, `ir_size_factor`, `ir_time_shaping_on` |
| Looper | `loop_length`, `record_length_index`, `record_length_list`, `overdub_after_record`, `tempo` |
| Roar | `routing_mode_index`, `routing_mode_list`, `env_listen` |
| Shifter | `pitch_bend_range`, `pitch_mode_index`, `pitch_mode_list` |
| Spectral Resonator | `frequency_dial_mode`, `midi_gate`, `mod_mode`, `mono_poly`, `pitch_mode`, 각각의 `_list`, `pitch_bend_range`, `polyphony` |
| 랙 넷 | `has_macro_mappings`, `macros_mapped`, `selected_variation_index`, `variation_count`, `visible_macro_count`. `chain_selector`는 Drum Rack에만 없다. `has_drum_pads`와 `visible_drum_pads`는 Drum Rack에만 있다 |

Gate, Glue Compressor, Multiband Dynamics, Auto Filter, Corpus, Vocoder, External Instrument, External Audio Effect에는 입력이나 라우팅을 고르는 속성이 없다.

### 다른 값에 따라 이름이 바뀌는 파라미터

종류를 고르는 파라미터를 바꾸면 다른 파라미터의 이름이 바뀐다. 인덱스는 그대로다. 카탈로그에는 처음 실었을 때의 이름만 있다. 이름이 다른 인덱스로 옮겨 가기도 한다. 예를 들어 Meld의 `A Osc Shape`는 처음에 인덱스 8이고 Fold Fm에서는 인덱스 9의 이름이다. 그래서 종류를 바꾼 뒤에 카탈로그의 이름으로 쓰면 거부되거나 다른 파라미터에 들어갈 수 있다. 장치 문서는 이런 파라미터의 행에 인덱스를 적고, 레시피는 인덱스를 키로 쓴다.

| 장치 | 바뀌는 것 | 인덱스 | `set_device`의 키 |
|---|---|---|---|
| Meld, Tension | 이름 | 그대로 | 인덱스 |
| Sampler | 목록이 늘어난다(다음 절) | 뒤쪽이 밀린다 | 이름 |
| 나머지 82개 | 없음 | 그대로 | 이름(같은 이름이 여러 개면 인덱스) |

확인한 범위는 이렇다. 문서가 있는 장치 85개에서 항목이 2~40개인 파라미터를 하나씩 바꾸고 이름 목록을 다시 읽었다. 항목이 없는 파라미터, Max for Live 장치의 내부 상태, 두 파라미터를 함께 바꾼 조합, 항목이 47개인 Analog의 `Press Dest`와 `Slide Dest`, Sampler의 일부 스위치는 확인하지 않았다.

Meld는 엔진 A만 적었다. 엔진 B는 이름의 A가 B이고 인덱스가 60 크다. 표에 없는 항목에서는 이름이 처음과 같다. 항목 이름 끝의 (♭♯)는 뺐다.

`mcp_server/tests/test_instrument_guides.py`가 이 표를 읽는다. 표의 형식을 바꾸지 않는다.

| 장치 | 고르는 파라미터(인덱스) | 항목 | 바뀐 이름 |
|---|---|---|---|
| Meld | `A Osc Type` (7) | Dual Basic Shapes | 9 `A Osc Detune` |
| Meld | `A Osc Type` (7) | Noisy Shapes | 9 `A Osc Rough` |
| Meld | `A Osc Type` (7) | Square Sync | 8 `A Osc Freq 1`, 9 `A Osc Freq 2` |
| Meld | `A Osc Type` (7) | Square 5th | 8 `A Osc 5th Amt`, 9 `A Osc P Width` |
| Meld | `A Osc Type` (7) | Sub | 8 `A Osc Tone`, 9 `A Osc Aux` |
| Meld | `A Osc Type` (7) | Swarm Sine, Swarm Triangle, Swarm Saw, Swarm Square | 8 `A Osc Motion`, 9 `A Osc Spacing` |
| Meld | `A Osc Type` (7) | Harmonic Fm, Simple Fm | 8 `A Osc Amount`, 9 `A Osc Ratio` |
| Meld | `A Osc Type` (7) | Fold Fm | 8 `A Osc Amount`, 9 `A Osc Shape` |
| Meld | `A Osc Type` (7) | Squelch | 8 `A Osc Amount`, 9 `A Osc Feedback` |
| Meld | `A Osc Type` (7) | Chip, Rain | 8 `A Osc Tone`, 9 `A Osc Rate` |
| Meld | `A Osc Type` (7) | Shepard's Pi | 8 `A Osc Rate`, 9 `A Osc Width` |
| Meld | `A Osc Type` (7) | Tarp | 8 `A Osc Decay` |
| Meld | `A Osc Type` (7) | Extratone | 8 `A Osc Pitch`, 9 `A Osc Env Amt` |
| Meld | `A Osc Type` (7) | Noise Loop | 8 `A Osc Rate`, 9 `A Osc Fade` |
| Meld | `A Osc Type` (7) | Filtered Noise | 8 `A Osc Freq`, 9 `A Osc Narrow` |
| Meld | `A Osc Type` (7) | Bitgrunge | 8 `A Osc Freq`, 9 `A Osc Mult` |
| Meld | `A Osc Type` (7) | Crackle | 8 `A Osc Density`, 9 `A Osc Intensity` |
| Meld | `A Osc Type` (7) | Bubble | 8 `A Osc Density`, 9 `A Osc Spread` |
| Meld | `A Osc Type` (7) | Chord | 9 `A Osc Inversion` |
| Meld | `A Filter Type` (14) | LP 12dB MS2, HP 12dB MS2, BP 12dB OSR, LP Crunch 12dB, Filther | 17 `A Filter Drive` |
| Meld | `A Filter Type` (14) | LP Switched Res | 17 `A Filter Lofi` |
| Meld | `A Filter Type` (14) | Eq Peak | 16 `A Filter Boost`, 17 `A Filter Q` |
| Meld | `A Filter Type` (14) | Eq Notch | 16 `A Filter Cut`, 17 `A Filter Q` |
| Meld | `A Filter Type` (14) | Phaser | 16 `A Filter Feedb`, 17 `A Filter Spread` |
| Meld | `A Filter Type` (14) | Redux | 16 `A Filter Crush`, 17 `A Filter Lofi` |
| Meld | `A Filter Type` (14) | Vowel | 17 `A Filter Morph` |
| Meld | `A Filter Type` (14) | Comb +, Comb - | 16 `A Filter Feedb`, 17 `A Filter Damp` |
| Meld | `A Filter Type` (14) | Plate Resonator | 17 `A Filter Ratio` |
| Meld | `A Filter Type` (14) | Membrane Resonator | 17 `A Filter Damp` |
| Meld | `A LFO 1 Wave` (19) | Ramp | 26 `A LFO 1 Slope` |
| Meld | `A LFO 1 Wave` (19) | Wander | 25 `A LFO 1 Morph`, 26 `A LFO 1 Step` |
| Meld | `A LFO 1 Wave` (19) | Alternate | 25 `A LFO 1 L1`, 26 `A LFO 1 L2` |
| Meld | `A LFO 1 Wave` (19) | Euclid | 25 `A LFO 1 Steps`, 26 `A LFO 1 Pulses` |
| Meld | `A LFO 1 Wave` (19) | Pulsate | 25 `A LFO 1 Chance`, 26 `A LFO 1 Length` |
| Meld | `A LFO 1 FX 1 Type` (27) | None | 28 `A LFO 1 FX 1 None` |
| Meld | `A LFO 1 FX 1 Type` (27) | Offset | 28 `A LFO 1 FX 1 Offset` |
| Meld | `A LFO 1 FX 1 Type` (27) | Gate | 28 `A LFO 1 FX 1 Time` |
| Meld | `A LFO 1 FX 1 Type` (27) | Skew Unipolar, Skew Bipolar | 28 `A LFO 1 FX 1 Shape` |
| Meld | `A LFO 1 FX 1 Type` (27) | Unipolarizer | 28 `A LFO 1 FX 1 Morph` |
| Meld | `A LFO 1 FX 1 Type` (27) | Quantizer | 28 `A LFO 1 FX 1 Amount` |
| Meld | `A LFO 1 FX 1 Type` (27) | S&H, Independent S&H | 28 `A LFO 1 FX 1 Rate` |
| Meld | `A LFO 1 FX 1 Type` (27) | Clipper | 28 `A LFO 1 FX 1 Gain` |
| Meld | `A LFO 1 FX 1 Type` (27) | Fade In, Fade Out | 28 `A LFO 1 FX 1 Ramp` |
| Meld | `A LFO 1 FX 1 Type` (27) | Slew Down, Slew Up, Slew Up & Down | 28 `A LFO 1 FX 1 Slope` |
| Meld | `A LFO 1 FX 1 Type` (27) | Trig Env | 28 `A LFO 1 FX 1 Decay` |
| Meld | `A LFO 1 FX 1 Type` (27) | Comparator | 28 `A LFO 1 FX 1 Threshold` |
| Meld | `A LFO 1 FX 1 Type` (27) | Scrambler | 28 `A LFO 1 FX 1 Permute` |
| Meld | `A LFO 1 FX 2 Type` (29) | None | 30 `A LFO 1 FX 2 None` |
| Meld | `A LFO 1 FX 2 Type` (29) | Offset | 30 `A LFO 1 FX 2 Offset` |
| Meld | `A LFO 1 FX 2 Type` (29) | Attenuverter | 30 `A LFO 1 FX 2 Scale` |
| Meld | `A LFO 1 FX 2 Type` (29) | Gate | 30 `A LFO 1 FX 2 Time` |
| Meld | `A LFO 1 FX 2 Type` (29) | Skew Unipolar, Skew Bipolar | 30 `A LFO 1 FX 2 Shape` |
| Meld | `A LFO 1 FX 2 Type` (29) | Unipolarizer | 30 `A LFO 1 FX 2 Morph` |
| Meld | `A LFO 1 FX 2 Type` (29) | Quantizer | 30 `A LFO 1 FX 2 Amount` |
| Meld | `A LFO 1 FX 2 Type` (29) | S&H, Independent S&H | 30 `A LFO 1 FX 2 Rate` |
| Meld | `A LFO 1 FX 2 Type` (29) | Clipper | 30 `A LFO 1 FX 2 Gain` |
| Meld | `A LFO 1 FX 2 Type` (29) | Slew Down, Slew Up, Slew Up & Down | 30 `A LFO 1 FX 2 Slope` |
| Meld | `A LFO 1 FX 2 Type` (29) | Trig Env | 30 `A LFO 1 FX 2 Decay` |
| Meld | `A LFO 1 FX 2 Type` (29) | Comparator | 30 `A LFO 1 FX 2 Threshold` |
| Meld | `A LFO 1 FX 2 Type` (29) | Scrambler | 30 `A LFO 1 FX 2 Permute` |
| Tension | `Exciter Type` (33) | Bow | 34 `Exc Force`, 35 `Exc Force < Key`, 36 `Exc Force < Vel`, 37 `Exc Friction`, 38 `Exc Fric < Key`, 39 `Exc Fric < Vel` |
| Tension | `Exciter Type` (33) | Hammer, Hammer (bouncing) | 34 `Exc Mass`, 35 `Exc Mass < Key`, 36 `Exc Mass < Vel` |

### 스위치를 켜면 생기는 파라미터

Sampler는 처음 실으면 파라미터가 70개다. 카탈로그도 이 상태를 담고 있다.

- `Osc On`을 켜면 93개가 된다. 바로 뒤에 23개가 생긴다: `O Mode`, `O Type`, `O Volume`, `O Vol < Vel`, `O Fix On`, `O Coarse`, `O Fine`, `O Fix Freq`, `O Fix Freq Mul`, `Oe Attack`, `Oe Init`, `Oe A Slope`, `Oe Decay`, `Oe Peak`, `Oe D Slope`, `Oe Sustain`, `Oe Release`, `Oe End`, `Oe R Slope`, `Oe Mode`, `Oe Loop`, `Oe Retrig`, `Oe R < Vel`.
- 이어서 `Pe On`을 켜면 108개가 된다. 바로 뒤에 15개가 생긴다: `Pe < Env`, `Pe Attack`, `Pe Init`, `Pe A Slope`, `Pe Decay`, `Pe Peak`, `Pe D Slope`, `Pe Sustain`, `Pe Release`, `Pe End`, `Pe R Slope`, `Pe Mode`, `Pe Loop`, `Pe Retrig`, `Pe R < Vel`.
- 생긴 자리 뒤의 인덱스는 그만큼 밀린다. `Spread`는 5에서 28이 된다. 이름은 그대로다.
- 확인 스크립트의 기록(`dyn_names_rest.json`)에는 둘째 스위치가 `F On`으로 적혀 있다. 카탈로그의 인덱스 37로 썼기 때문이다. 그때 37번은 `Pe On`이었고, 생긴 15개도 모두 `Pe`로 시작한다.
- 스위치를 이름으로 하나씩 켜고 끄면서 다시 확인했다(2027-01-01, coordinator가 실행). 생긴 파라미터는 스위치를 꺼도 남는다.
  - `Shaper On`: 3개(`Shaper Type`, `Shaper Amt`, `Shaper Pre-Filter`).
  - `L 1 On`: 8개(`L 1 Wave`, `L 1 Sync`, `L 1 Rate`, `L 1 Sync Rate`, `L 1 R < Key`, `L 1 Attack`, `L 1 Retrig`, `L 1 Offset`).
  - `L 2 On`, `L 3 On`: 12개씩. LFO 1의 이름에 `St Mode`, `Phase`, `Spin`, `Width`가 더해진다.
  - `Ae On`: 14개(`Ae Attack`, `Ae Init`, `Ae A Slope`, `Ae Decay`, `Ae Peak`, `Ae D Slope`, `Ae Sustain`, `Ae Release`, `Ae End`, `Ae R Slope`, `Ae Mode`, `Ae Loop`, `Ae Retrig`, `Ae R < Vel`).
  - `F On`과 `Fe On`은 처음부터 On이고 더 생기는 것이 없다.
  - 모두 켜면 157개다(70 + 23 + 15 + 3 + 8 + 12 + 12 + 14).
- 생긴 파라미터의 범위와 쓰기는 확인하지 않았다.

### Live 12.4.17에서 바뀐 파라미터 이름

12.4.6과 12.4.17의 카탈로그를 같은 인덱스끼리 견주었다. 두 카탈로그에 모두 있는 장치에서 파라미터의 수와 순서는 같고, 장치 11개에서 이름 104개가 바뀌었다. 범위와 표시도 같다. 예외는 아래 둘이다.

- Shifter의 `Lfo Spin`은 `LFO Stereo Mode`가 되면서 항목이 Off, On에서 Phase, Spin으로 바뀌었다.
- Collision의 Dest 파라미터는 이름이 그대로이고 항목 글자가 바뀌었다. `LFO 1 Rate`는 `LFO 1 Frequency`, `LFO 1 Depth`는 `LFO 1 Amount`가 됐다. LFO 2도 같다.

옛 이름을 쓰면 거부되지 않고 비슷한 이름의 다른 파라미터에 들어갈 수 있다. bridge의 이름 찾기를 카탈로그로 흉내 냈더니 104개 중 55개는 거부됐고, 36개는 맞는 파라미터에, 13개는 다른 파라미터에 들어갔다. 예를 들어 Drift의 `LFO Rate`는 `LFO Ratio`에 들어간다. `original_name`도 새 이름 쪽으로 바뀌어서 옛 이름을 찾아 주지 않는다. 거꾸로 새 이름을 12.4.6에서 쓰면 46개가 거부되고 45개가 맞게, 13개가 다르게 들어간다. Live에서는 확인하지 않았다 [미검증]. 그래서 쓴 뒤에는 결과의 `set`에 있는 `name`을 본다.

`mcp_server/tests/test_instrument_guides.py`가 이 표를 읽는다. 표의 형식을 바꾸지 않는다.

| 장치 | 옛 이름 | 새 이름 |
|---|---|---|
| Auto Filter | `LFO T Mode` | `LFO Mode` |
| Auto Filter | `LFO Rate` | `LFO Synced` |
| Auto Filter | `LFO S Mode` | `LFO Stereo Mode` |
| Auto Filter | `LFO Smoothing` | `LFO Smooth` |
| Auto Shift | `LFO Fade-In` | `LFO Attack` |
| Auto Shift | `LFO Rate` | `LFO Freq` |
| Collision | `Retrigger` | `Retrig On` |
| Collision | `LFO 1 On/Off` | `LFO 1 On` |
| Collision | `LFO 1 Shape` | `LFO 1 Wave` |
| Collision | `LFO 1 Retrigger` | `LFO 1 Retrig On` |
| Collision | `LFO 1 Rate` | `LFO 1 Freq` |
| Collision | `LFO 1 Sync Rate` | `LFO 1 Synced` |
| Collision | `LFO 1 Depth` | `LFO 1 Amount` |
| Collision | `LFO 2 On/Off` | `LFO 2 On` |
| Collision | `LFO 2 Shape` | `LFO 2 Wave` |
| Collision | `LFO 2 Retrigger` | `LFO 2 Retrig On` |
| Collision | `LFO 2 Rate` | `LFO 2 Freq` |
| Collision | `LFO 2 Sync Rate` | `LFO 2 Synced` |
| Collision | `LFO 2 Depth` | `LFO 2 Amount` |
| Corpus | `LFO On/Off` | `LFO On` |
| Corpus | `LFO Shape` | `LFO Wave` |
| Corpus | `LFO Rate` | `LFO Freq` |
| Corpus | `LFO Sync Rate` | `LFO Synced` |
| Corpus | `Spin` | `LFO Spin` |
| Corpus | `Phase` | `LFO Phase` |
| Corpus | `Offset` | `LFO Offset` |
| Drift | `LFO Time Mode` | `LFO Mode` |
| Drift | `LFO Rate` | `LFO Freq` |
| Drift | `LFO Amt` | `LFO Amount` |
| Drift | `Cyc Env Time Mode` | `Cyc Env Mode` |
| Echo | `Mod Wave` | `LFO Wave` |
| Echo | `Mod Freq` | `LFO Freq` |
| Echo | `Mod Sync` | `LFO Sync` |
| Echo | `Mod Rate` | `LFO Synced` |
| Echo | `Mod Phase` | `LFO Phase` |
| Echo | `Mod 4x` | `LFO Mod x4` |
| Meld | `A LFO 1 Type` | `A LFO 1 Wave` |
| Meld | `A LFO 1 Retrigger` | `A LFO 1 Retrig On` |
| Meld | `A LFO 1 Rate` | `A LFO 1 Freq` |
| Meld | `A LFO 1 S. Rate` | `A LFO 1 Synced` |
| Meld | `A LFO 1 Phase` | `A LFO 1 Offset` |
| Meld | `A LFO 2 Waveform` | `A LFO 2 Wave` |
| Meld | `A LFO 2 Rate` | `A LFO 2 Freq` |
| Meld | `A LFO 2 S. Rate` | `A LFO 2 Synced` |
| Meld | `A LFO 2 Retrigger` | `A LFO 2 Retrig On` |
| Meld | `A LFO 2 Phase Offset` | `A LFO 2 Offset` |
| Meld | `B LFO 1 Type` | `B LFO 1 Wave` |
| Meld | `B LFO 1 Retrigger` | `B LFO 1 Retrig On` |
| Meld | `B LFO 1 Rate` | `B LFO 1 Freq` |
| Meld | `B LFO 1 S. Rate` | `B LFO 1 Synced` |
| Meld | `B LFO 1 Phase` | `B LFO 1 Offset` |
| Meld | `B LFO 2 Waveform` | `B LFO 2 Wave` |
| Meld | `B LFO 2 Rate` | `B LFO 2 Freq` |
| Meld | `B LFO 2 S. Rate` | `B LFO 2 Synced` |
| Meld | `B LFO 2 Retrigger` | `B LFO 2 Retrig On` |
| Meld | `B LFO 2 Phase Offset` | `B LFO 2 Offset` |
| Phaser-Flanger | `Amount` | `LFO Amount` |
| Phaser-Flanger | `Mod Wave` | `LFO Wave` |
| Phaser-Flanger | `Mod Freq` | `LFO 1 Freq` |
| Phaser-Flanger | `Mod Freq 2` | `LFO 2 Freq` |
| Phaser-Flanger | `Mod Sync` | `LFO 1 Sync` |
| Phaser-Flanger | `Mod Sync 2` | `LFO 2 Sync` |
| Phaser-Flanger | `Mod Rate` | `LFO 1 Synced` |
| Phaser-Flanger | `Mod Rate 2` | `LFO 2 Synced` |
| Phaser-Flanger | `Mod Phase` | `LFO Phase` |
| Phaser-Flanger | `Spin Enabled` | `LFO Stereo Mode` |
| Phaser-Flanger | `Spin` | `LFO Spin` |
| Phaser-Flanger | `Duty Cycle` | `LFO Morph` |
| Phaser-Flanger | `Lfo Blend` | `LFO Blend` |
| Roar | `LFO 1 Rate Mode` | `LFO 1 Mode` |
| Roar | `LFO 1 Rate` | `LFO 1 Freq` |
| Roar | `LFO 1 Synced Rate` | `LFO 1 Synced` |
| Roar | `LFO 2 Rate Mode` | `LFO 2 Mode` |
| Roar | `LFO 2 Rate` | `LFO 2 Freq` |
| Roar | `LFO 2 Synced Rate` | `LFO 2 Synced` |
| Roar | `Noise Rate Mode` | `Noise Mode` |
| Roar | `Noise Rate` | `Noise Freq` |
| Roar | `Noise Synced Rate` | `Noise Synced` |
| Shifter | `Lfo Amount Hz` | `LFO Amt Hz` |
| Shifter | `Lfo Amount St` | `LFO Amt St` |
| Shifter | `Lfo Waveform` | `LFO Wave` |
| Shifter | `Lfo Sync` | `LFO Sync` |
| Shifter | `Lfo Rate Hz` | `LFO Freq` |
| Shifter | `Lfo S. Rate` | `LFO Synced` |
| Shifter | `Lfo Spin` | `LFO Stereo Mode` |
| Shifter | `Lfo Phase` | `LFO Phase` |
| Shifter | `Lfo Spin Amount` | `LFO Spin` |
| Shifter | `Lfo Offset` | `LFO Offset` |
| Shifter | `Lfo Width` | `LFO Width` |
| Shifter | `Lfo Duty Cycle` | `LFO Morph` |
| Wavetable | `LFO 1 Retrigger` | `LFO 1 Retrig On` |
| Wavetable | `LFO 1 Shape` | `LFO 1 Wave` |
| Wavetable | `LFO 1 Shaping` | `LFO 1 Morph` |
| Wavetable | `LFO 1 Phase Offset` | `LFO 1 Offset` |
| Wavetable | `LFO 1 Rate` | `LFO 1 Freq` |
| Wavetable | `LFO 1 S. Rate` | `LFO 1 Synced` |
| Wavetable | `LFO 1 Attack Time` | `LFO 1 Attack` |
| Wavetable | `LFO 2 Retrigger` | `LFO 2 Retrig On` |
| Wavetable | `LFO 2 Shape` | `LFO 2 Wave` |
| Wavetable | `LFO 2 Shaping` | `LFO 2 Morph` |
| Wavetable | `LFO 2 Phase Offset` | `LFO 2 Offset` |
| Wavetable | `LFO 2 Rate` | `LFO 2 Freq` |
| Wavetable | `LFO 2 S. Rate` | `LFO 2 Synced` |
| Wavetable | `LFO 2 Attack Time` | `LFO 2 Attack` |

## 패널 Update 버튼 (2027-01-01, `docs/design/panel-update.md` 10절)

아래 "오프라인"은 Live와 Max 없이 터미널에서 본 결과다. "Live"는 2027-01-02에 Live 12.4.17에서 사용자가 버튼을 한 번 누른 결과다(`4cc6ddc` → `cfe106b`, 커밋 6개). `panel.log`와 장치 화면의 스크린샷으로 확인했다.

| 번호 | 항목 | 결과 |
|---|---|---|
| 1 | `@watch 0`에서 `script stop` 뒤 `script start`가 새 `agent.js`를 읽는지 | Live: 읽는다. `restarting` 3.2초 뒤에 뜬 에이전트의 빌드 시각이 방금 만든 번들의 것이었다 |
| 2 | `script stop`이 프로세스를 끝내는 방식, 패널이 띄운 MCP 서버가 함께 끝나는지 | Live: 에이전트가 `restart`를 보내기 전에 서버가 끝났다(exit 143). 다시 시작한 뒤 서버는 하나였다. `script stop`이 프로세스를 끝내는 방식은 로그로 알 수 없다 |
| 2a | 옛 프로세스가 끝나기 전에 온 `script start`가 무시되는지 | Live: 무시되지 않았다. `restarting` 줄과 다음 `start` 줄의 차이가 3.2초였다 |
| 3 | `route`가 인자 없는 `restart`에 bang을 내는지 | Live: 낸다. 인자 없는 `restart`로 재시작이 됐다 |
| 4 | 열린 jweb 창이 새 `url`을 받으면 새 페이지를 읽는지 | 하지 않았다(체크 17) |
| 5 | Max 안에서 `HOME`과 `git fetch`가 되는지 | Live: 된다. 공개 레포의 https로 `git fetch`가 0.5초에 끝났다. 인증이 필요한 origin은 보지 않았다 |
| 6 | `npm ci --ignore-scripts` 뒤에 esbuild 빌드가 되는지 | 오프라인으로 확인했다(esbuild 0.28.2, npm 11.20.0, Node 26.13.0, Apple Silicon). 레포의 추적 파일을 임시 폴더에 복사해 그 명령, 빌드, 테스트를 차례로 돌렸다. 모두 통과했다 |
| 7 | `.amxd`가 레포에 커밋돼 있는지 | 커밋돼 있다(`git ls-files m4l`) |
| 8 | `install.sh`의 `uv sync`와 `uv run`이 `mcp_server/uv.lock`을 고치지 않는지 | 구현하기 전에 실제 레포에서 `install.sh`를 돌렸고 그 뒤 `git status`가 깨끗했다. 구현하면서 다시 돌리지는 않았다. 패널이 서버를 띄운 뒤는 보지 않았다(체크 18) Live에서 업데이트한 뒤에도 `git status`가 깨끗했다 |
| 9 | Max에 든 Node(`process.execPath`)로 `build.mjs`가 도는지 | 하지 않았다 |
| 10 | 장치 화면 넷째 줄이 잘리지 않는지 | Live: 잘리지 않는다. 버튼과 업데이트 줄(`updated cfe106b see chat`)이 넷째 줄에 다 보였다 |

Live 없이 버튼을 누른 때부터 다시 시작할 때까지도 한 번 돌려 보았다. 대역 서버에는 MCP가 붙지 않았으므로 연결이 살아 있을 때의 정리는 보지 못했다. 임시 레포, 임시 홈 폴더, `max-api` 대역, `install.sh` 대역을 썼다. git, esbuild 빌드, `node --check`는 실제 것이다.

- 커밋 하나가 앞선 상태에서 `update`를 보내니 2초 안에 `restart`가 나왔다. 대역이 에이전트를 끝내고 3초 뒤 다시 띄웠다. 새 에이전트가 새 커밋으로 떴고 보고를 보여 주었다.
- 다시 `update`를 보내니 `up to date`로 끝났다.
- `restart`를 무시하게 하니 10초 뒤 `failed: restart`가 나왔다.
- 설치 중에 에이전트를 끝내니 설치 스크립트와 그 자식 프로세스가 남지 않았다.
- `git fetch`가 실패하면 stderr의 마지막 3줄에 까닭이 없을 때가 있다. git은 까닭을 첫 줄에 적고 뒤에 일반 안내 세 줄을 붙인다(origin 폴더가 없을 때).

Live에서 본 업데이트 한 번(2027-01-02, `panel.log`):

- 누른 때부터 새 에이전트에 MCP가 붙을 때까지 9초였다. 받기 0.5초, `npm ci` 2.0초, 빌드 0.5초, `install.sh` 0.4초, 재시작 3.2초다.
- `npm ci`가 돌았다. 받은 커밋이 `m4l/ClaudePanel/agent/package.json`을 바꿨기 때문이다.
- 새 에이전트가 인계 파일을 읽고 지웠다. 장치의 업데이트 줄은 `updated cfe106b see chat`이 됐다.
- 로컬 `main`은 `origin/main`과 같아졌고 추적 파일에 바뀐 것이 없었다. 설치된 `agent.js`와 `.amxd`는 레포의 것과 같았다. 남은 `npm`·`install.sh` 프로세스는 없었다.
- 로그에 키나 인증 정보로 보이는 글은 없었다.
- 보지 못한 것: 열려 있던 채팅 창이 새 주소를 읽는지(4번), 다시 눌렀을 때의 `up to date`(체크 16), 체크 19~21, 패처가 바뀐 업데이트, Max에 든 Node로 하는 빌드(9번. 이 컴퓨터에는 `node`가 따로 있다).
