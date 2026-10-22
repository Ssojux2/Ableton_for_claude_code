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

