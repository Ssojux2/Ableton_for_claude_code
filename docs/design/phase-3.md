# Phase 3 상세 설계 — 사운드 디자인·믹싱

작성: fable-planner, 2026-10-22. 구현: Opus 5.5(high). 기준: `docs/PLAN.md` Phase 3, `docs/design/phase-1.md`(용어·ref·배치 규칙), `docs/design/phase-1-undo.md`(bracket), `docs/design/phase-2.md`(composite 도구·batch 확장), `docs/api-findings.md`, `docs/probe-results.json`의 `members`, 현재 코드(bridge 0.2.1, MCP 도구 38개).
산출물: (1) Remote Script 핸들러 `handlers/devices.py`, `handlers/browser.py`, `handlers/automation.py`, `handlers/mixer.py`와 `common.py` 확장, (2) MCP 도구 18개(합계 56개)와 `catalog.py`, (3) `catalog/devices.json`·`catalog/browser_index.json`을 만드는 스크립트 2개, (4) 스킬 2개, (5) 오프라인·MCP 테스트와 `scripts/smoke_sound.py`.

목표는 Phase 2가 만든 MIDI 클립에서 **소리가 나게** 하는 것이다. 악기를 싣고, 파라미터를 바꾸고, 리턴·센드·라우팅을 잡고, 미터로 확인하고, 클립 엔벨로프를 쓴다.

## 0. 핵심 결정

1. **Remote Script를 바꾼다.** `BRIDGE_VERSION = "0.3.0"`(`config.py`는 핫 리로드되지 않으므로 Live 재시작 뒤 `ping`으로 확인). 모든 Live 의존 동작은 `scripts/smoke_sound.py`의 단계 하나와 짝을 이룬다(9절).
2. **브라우저 인덱스는 파일(`catalog/browser_index.json`)이고, 스크립트가 만든다.** Remote Script는 상태 없는 두 메서드만 둔다. `browser.list`(한 노드 아래를 시간 예산 안에서 BFS하고, 못 펼친 노드를 `pending`으로 돌려준다)와 `browser.find`(이름으로 제한 BFS). 인덱스 빌드는 `scripts/build_browser_index.py`가 `browser.list`를 반복 호출해 만든다. MCP `browser_search`는 인덱스를 쓰고, 인덱스가 없거나 결과가 없으면 `browser.find`로 Live에서 바로 찾는다. 이유: 전체 트리는 수만 항목이라 tick 안에서 끝낼 수 없고, 인덱스를 Remote Script 메모리에 두면 핫 리로드 때 사라진다. 로드에는 URI만으로 항목을 얻는 API가 없으므로 인덱스에 **이름 경로(`path`)**를 함께 저장하고, 로드 때 그 경로를 따라 내려가 `uri`를 확인한다.
3. **파라미터는 장치 쪽 핸들러가 이름으로 푼다**(`devices.*`). 퍼지 매칭·값 변환(`text`·`db`·`norm`·`item`)은 Remote Script에서 하고, MCP는 그대로 전달한다. `catalog/devices.json`은 모델과 스킬이 **미리** 이름·범위·항목을 알기 위한 것이며 요청 경로에는 끼지 않는다.
4. **전용 핸들러로 만드는 것:** 장치 조회·설정·삽입·삭제·이동, rack chain 삽입·설정, drum pad 조회, Simpler 샘플 교체, 브라우저 list/find/load, 라우팅 조회·설정, 미터, 믹서 스냅샷, 클립 엔벨로프 get/set/clear. **`lom_*`에 맡기는 것:** `duplicate_device`, 매크로 `add_macro/remove_macro`, variation, Simpler `crop/reverse`, `chain_selector`, 크로스페이더(`live_set master_track mixer_device crossfader`), cue volume.
5. **Arrangement 자동화는 비목표.** 자동화 녹음은 `record_mode`/재생을 여러 tick에 걸쳐 돌려야 해서 undo 한 단계가 될 수 없고 녹음을 켜는 위험이 있다. Phase 3은 clip envelope만 한다. 세션 클립을 Arrangement로 복제하면 엔벨로프가 따라간다(스킬에 적는다).
6. **드럼 패드에 샘플 넣기는 하지 않는다**(hotswap 필요). 드럼은 브라우저의 `drums` 루트에서 Drum Rack 프리셋(`.adg`)을 로드하거나, 트랙마다 Simpler + `replace_sample`로 만든다.
7. 서드파티 플러그인(`class_name`이 `PluginDevice`/`AuPluginDevice`)은 `parameters`에 Configure 목록만 보이며, 도구 결과에 `"note"`로 그 사실을 적는다.
8. 새 파괴 도구는 `delete_device` 하나이고 `permissions.ask`에 넣는다. `clear_automation`은 undo 한 번으로 돌아가고 `all=true`를 명시해야 전체 삭제가 되므로 ask에 넣지 않는다.

## 1. 파일 배치

```
remote_script/ClaudeBridge/
  config.py              BRIDGE_VERSION = "0.3.0"
  loader.py              _MODULES에 handlers.devices, handlers.browser, handlers.automation, handlers.mixer 추가(handlers.batch 앞)
  handlers/__init__.py   register 순서에 devices, browser, automation, mixer 추가
  handlers/common.py     resolve_device, resolve_chain, resolve_param, device_container, param_full, display_to_raw,
                         value_from_spec, device_summary, chain_summary(2절)
  handlers/devices.py    devices.get / set / insert / delete / move / insert_chain / set_chain / simpler_sample / dump
  handlers/browser.py    browser.list / find / load
  handlers/automation.py automation.get / set / clear
  handlers/mixer.py      tracks.routing / set_routing / meters, session.mixer
  handlers/tracks.py     tracks.set에 sends, sends_db, crossfade_assign 추가; tracks.get에 routing 요약 추가
  handlers/lom.py        SUMMARY_PROPS·CALL_ALLOWLIST 추가(2.4절)
  lom_path.py            CONTAINERS["Track"] 변경 없음; container_kind에 "DrumChain"→"Chain" 이미 있음
remote_script/tests/     fake_live.py 확장(8.1절), test_devices_offline.py, test_browser_offline.py, test_automation_offline.py
mcp_server/src/ableton_cc/
  catalog.py             load_devices(), load_browser_index(), search_index(), CATALOG_DIR
  tools/devices.py       insert_device, get_device, set_device, delete_device, move_device, insert_chain, set_chain, simpler_set_sample, device_catalog
  tools/browser.py       browser_search, load_browser_item
  tools/mixer.py         get_track_routing, set_track_routing, get_meters, get_mixer_snapshot
  tools/automation.py    get_automation, set_automation, clear_automation
  tools/__init__.py      TOOLS 18개 추가, register_all에 devices, browser, mixer, automation
mcp_server/tests/        test_devices_tools.py, test_browser_tools.py, test_catalog.py, test_mixer_tools.py (+ test_tools.py 갱신)
catalog/                 devices.json, browser_index.json (생성물. .gitignore 하지 않는다. 사용자 환경 전용이라 크기만 확인)
scripts/                 dump_device_catalog.py, build_browser_index.py, smoke_sound.py
.claude/skills/ableton-sound-design/SKILL.md, .claude/skills/ableton-mix/SKILL.md
.claude/settings.json    permissions.ask에 mcp__ableton__delete_device
CLAUDE.md                규칙 8·9 추가(7절), 도구 수 56
```

## 2. 공통 헬퍼 (`handlers/common.py`)

- `resolve_device(song, ref)`: `ref`는 LOM path 문자열. `resolve_path` 뒤 `lom_path.is_device(obj)`가 아니면 `INVALID_PARAMS "expected a Device at '<path>', got <Type>"`. `resolve_chain(song, ref)`: `type_name in ("Chain", "DrumChain")`.
- `device_container(song, device) -> (parent, kind, index)`: `device.canonical_parent`가 Track이면 `("track")`, Chain/DrumChain이면 `("chain")`; `index = index_in(parent.devices, device)`. 못 찾으면 `INVALID_PARAMS`.
- `resolve_param(device, key)`: `key`가 int면 `parameters[key]`(범위 검사). str이면 순서대로 (1) `name` 대소문자 무시 일치, (2) `original_name` 일치, (3) 정규화(소문자, 영숫자 외 제거) 일치, (4) 정규화 접두 일치가 **하나**, (5) 정규화 부분 문자열 일치가 하나, (6) `difflib.get_close_matches(norm_key, norm_names, n=3, cutoff=0.75)`가 하나. 후보가 둘 이상이면 `INVALID_PARAMS "ambiguous parameter 'freq': Frequency, LFO Frequency"`(최대 8개), 없으면 `"no parameter 'x' on Auto Filter; names: ..."`(앞 12개). `difflib`는 `try/except ImportError`로 감싸고 없으면 (6)을 건너뛴다([미검증] Live 내장 Python에 difflib 포함. smoke 3단계).
- `param_full(p)` = `{"i","name","original_name","value","text","min","max","default","quantized","enabled","state","automation_state"}` + quantized면 `"items": list(p.value_items)`. `state`·`automation_state`는 enum→`to_json`.
- `display_to_raw(param, number)`: `db_to_raw`를 일반화한다. 양 끝 표시값을 읽어 증가·감소 방향을 정하고 24회 이분 탐색. 표시값에 숫자가 없으면 `INVALID_PARAMS "parameter 'X' has no numeric display"`. `db_to_raw`는 이 함수를 부르도록 바꾼다(기존 테스트 유지).
- `value_from_spec(param, spec, label)` → raw float. `spec` 형태와 규칙:

| spec | 규칙 |
|---|---|
| number | raw. `[min, max]` 밖이면 `INVALID_PARAMS "'Cutoff' = 5.0 out of range [0.0, 1.0] (use {\"text\": \"...\"} for display units)"` |
| bool | `max`/`min` (Device On 등 토글) |
| `{"text": "-6 dB"}` / `{"text": "Highpass"}` | quantized면 `value_items`에서 정규화 일치 → `min + index`. 아니면 숫자를 뽑아 `display_to_raw` |
| `{"db": -6.0}` | `display_to_raw(param, -6.0)`(표시 단위가 dB가 아니면 그대로 숫자 매칭. 설명에 적는다) |
| `{"norm": 0.0~1.0}` | `min + norm * (max - min)` |
| `{"item": "Saw"}` / `{"item": 2}` | quantized 전용. 이름 또는 인덱스 → `min + index`. 아니면 `INVALID_PARAMS` |
| `{"default": true}` | `default_value` |

- `device_summary(device, song, names=None, pads=False)` → 3.1절 `devices.get` 모양. `chain_summary(chain, song)` = `{"path","i","name","devices":[{"path","name","class_name","on"}],"vol": payload,"pan": payload,"mute","solo","sends":[payload...]}`(`mixer_device`는 `ChainMixerDevice`: `volume`, `panning`, `sends`, `chain_activator`. [미검증] 멤버 이름. 전부 `safe()`로 읽고 없는 키는 생략).

### 2.4 `lom.py` 추가

- `SUMMARY_PROPS`: `Chain`: `name mute solo color_index is_auto_colored`; `DrumPad`: `note name mute solo`; `DrumChain`: `name mute solo in_note out_note choke_group`.
- `CALL_ALLOWLIST`: `Chain`: `delete_device(int)`, `insert_device(str,int)`; `RackDevice`: `add_macro()`, `remove_macro()`, `copy_pad(int,int)`; `DrumPad`: `delete_all_chains()`; `Song`: `find_device_position(obj,obj,int)`. `Browser`는 경로로 닿지 않으므로 넣지 않는다.

## 3. 장치 핸들러 (`handlers/devices.py`)

`device`·`chain` 파라미터는 LOM path(`tracks.get.devices[].path`, `devices.get.chains[].path`에서 얻는다). `track`은 int 또는 path(return·master 포함).

### 3.1 `devices.get {device, names?: [str|int], pads?: false}` (읽기)

```json
{"path":"live_set tracks 0 devices 1","name":"Auto Filter","class_name":"AutoFilter","class_display_name":"Auto Filter",
 "type":"audio_effect","on":true,"parent":{"kind":"track","path":"live_set tracks 0"},"index":1,
 "params":[[0,"Device On",1.0,"On"],[1,"Filter Type",0.0,"Lowpass"],[2,"Frequency",0.62,"1.02 kHz"]],
 "detail":[{"i":2,"name":"Frequency","min":0.0,"max":1.0,"default":0.5,"quantized":false,"items":null,...}],
 "chains":[{"i":0,"path":"... chains 0","name":"Chain","devices":["Reverb"],"vol":"0.0 dB","mute":false}],
 "pads":[{"note":36,"name":"Kick 808","path":"... drum_pads 36","chains":1,"mute":false,"solo":false}],
 "sample":{"file_path":"/.../kick.wav"},
 "note":"third-party plugin: only parameters listed in Configure are exposed"}
```
- `type`은 `Device.type` enum의 `.name`([미검증] 이름이 `instrument|audio_effect|midi_effect`인지. smoke 2단계가 기록하고, 다르면 그대로 쓴다). `on = parameters[0].value > 0`(parameters[0]은 항상 "Device On").
- `params`는 `[i, name, value, text]` 4항 배열로 압축한다(파라미터 200개여도 10KB 이내). `detail`은 `names`로 지목한 것만 `param_full`로 준다(`names`는 `resolve_param` 규칙으로 푼다). `chains`는 `can_have_chains`일 때, `pads`는 `can_have_drum_pads`이고 `pads=true`일 때 **chains가 있는 패드만**. `sample`은 `SimplerDevice`이고 `sample is not None`일 때 `{"file_path", "length"?}`(`safe`). `note`는 7절 플러그인 규칙.

### 3.2 쓰기 메서드

| 메서드 | params | 동작 / result |
|---|---|---|
| `devices.set` | `device`, `params?: {key: spec}`(1~64), `on?: bool`, `name?: str` | key는 이름 또는 인덱스 문자열. 모든 key·spec을 **먼저 전부 변환**(`resolve_param`+`value_from_spec`)한 뒤 대입한다(하나라도 틀리면 아무것도 안 쓴다). `on`은 `parameters[0].value = max/min`. `name`은 `device.name = ...`([미검증] 쓰기 가능 여부. 실패하면 `warnings`에 적고 계속). result `{"path","on","set":[{"i","name","value","text"}],"warnings":[]}`. |
| `devices.insert` | `track?`, `chain?`(둘 중 하나), `name: str`, `index?=-1` | `container.insert_device(name, index)`(index −1 → `len(devices)`). Track은 확인됨; Chain은 `hasattr(chain, "insert_device")`일 때만, 아니면 `INVALID_PARAMS "Chain.insert_device is not available; load into the chain with load_browser_item or move_device"`([미검증] Chain.insert_device. smoke 6). Live가 이름을 모르면 -32003 그대로 전달하되 message 끝에 `(device names: see catalog/devices.json)`을 붙인다. result = 새 장치의 `devices.get`. |
| `devices.delete` | `device` | `parent.delete_device(index)`(Track 확인됨, Chain [미검증] smoke 7). result `{"deleted": name, "devices": n}`. `batchable=False`. |
| `devices.move` | `device`, `index`, `track?`, `chain?` | 대상이 없으면 같은 컨테이너 안에서 이동. `song.move_device(device, target, index)`(Track 대상 확인됨, Chain 대상 [미검증] smoke 6). result `{"target": path, "devices":[{"path","name","class_name"}]}`. |
| `devices.insert_chain` | `device`, `index?=-1`, `name?` | `can_have_chains`가 아니면 거부. `rack.insert_chain(index)`(확인됨, Chain 반환) → `name` 대입([미검증] Chain.name 쓰기). result `chain_summary`. |
| `devices.set_chain` | `chain`, `name?`, `mute?`, `solo?`, `volume?`, `volume_db?`, `pan?`, `send_index?`+`send_value?` | `tracks.set`과 같은 규칙을 `chain.mixer_device`에 적용. result `chain_summary`. [미검증] 전부. smoke 6. |
| `devices.simpler_sample` | `device`, `path`, `playback_mode?: 0\|1\|2` | `SimplerDevice`가 아니면 거부. `os.path.isfile(path)`가 아니면 `INVALID_PARAMS`. `replace_sample(path)`(확인됨, 즉시 반영). `playback_mode`는 `safe` 대입([미검증]). result `{"path","sample":{"file_path"},"playback_mode"}`. |
| `devices.dump` | `device`, `samples?=5` | 카탈로그 전용(읽기). `{"name","class_name","class_display_name","type","parameters":[param_full + "samples":[[raw, text]...]]}`; raw는 `min`부터 `max`까지 `samples`개 등간격, quantized면 전 항목. `timeout=20`, `batchable=False`. |

등록: `devices.get`·`devices.dump`는 `undo_step=False`; 나머지는 기본(쓰기, batchable). `devices.delete`만 `batchable=False`.

## 4. 브라우저 핸들러 (`handlers/browser.py`)

`browser = Live.Application.get_application().browser`. 루트 이름 → 속성: `instruments drums audio_effects midi_effects max_for_live plugins sounds samples packs user_library user_folders`. 항목 직렬화 `item_json(item, root, path)` = `{"name","uri","root","path":[...이름 경로(자기 포함)],"kind","loadable","folder","device"}`. `kind`: `is_device`→`device`; uri 끝이 `.adg`→`rack`, `.adv`→`preset`, `.amxd`→`m4l`, `.als`→`set`, `.alc`→`clip`, 오디오 확장자(`.wav .aif .aiff .mp3 .flac .ogg .m4a`)→`sample`; root가 `plugins`→`plugin`; `is_folder`→`folder`; 그 밖에 `item`.

| 메서드 | params | 동작 / result |
|---|---|---|
| `browser.list` | `root`, `name_path?: []`, `depth?=1`(1~6), `max_items?=500`(≤5000), `time_budget?=1.0`(초, ≤5.0), `loadable_only?=true` | `root`에서 `name_path`를 이름 일치(정확→대소문자 무시)로 내려간 노드의 자식을 BFS. 노드를 펼치는 조건은 `is_folder or is_device or not is_loadable`. `max_items`·`time_budget`·`depth`에 걸려 **펼치지 못한 노드**는 `pending`에 이름 경로로 넣는다. result `{"root","name_path","items":[item_json...],"pending":[[...path]...],"visited":n,"ms":n,"truncated":bool}`. `timeout=20`, `batchable=False`, `undo_step=False`. |
| `browser.find` | `name`, `roots?`(기본 `instruments drums audio_effects midi_effects max_for_live plugins`), `max_visits?=1500`, `time_budget?=0.5`, `limit?=20` | 루트 순서대로 BFS(깊이 ≤ 6)하며 `is_loadable`이고 정규화한 이름에 질의 토큰이 모두 들어 있는 항목을 모은다. result `{"items":[item_json...],"visited","exhausted":bool,"ms"}`. 같은 플래그. |
| `browser.load` | `uri`, `root`, `name_path: [str]`, `track`, `device_index?` | (1) 항목 찾기: `name_path`를 따라 내려가 마지막 항목의 `uri`가 같으면 채택. 어긋나면 `root` 아래 BFS(`max_visits` 3000, 2초)로 `uri`를 찾는다. 못 찾으면 `INVALID_PARAMS "browser item not found: <uri>; rebuild the index (scripts/build_browser_index.py)"`. (2) `prev = song.view.selected_track`; `song.view.selected_track = track`; `before = [장치 목록]`; `browser.load_item(item)`; `finally: selected_track = prev`. (3) 새 장치 판정: `after`에서 `same()`으로 `before`에 없는 장치 → `loaded`; 수가 같고 같은 인덱스의 `class_name`이 바뀌었으면 그 장치(`replaced: true`); 둘 다 아니면 `loaded: null, pending: true`. (4) `device_index`가 있고 `loaded`가 그 자리에 없으면 `song.move_device(loaded, track, device_index)`. result `{"loaded": device_summary(names 없음)\|null,"replaced":bool,"pending":bool,"devices_before":n,"devices_after":n,"selected_restored":bool}`. `timeout=20`, batchable(기본), undo bracket(기본). |

[미검증] (a) 악기가 있는 MIDI 트랙에 악기를 로드하면 교체되는지 추가되는지(smoke 8이 기록), (b) `load_item`이 bracket 안에서 undo 한 단계에 합쳐지는지(smoke 9. 나뉘면 `duplicate_track`처럼 도구 설명에 적는다), (c) 팩이 많은 루트(`sounds`, `drums`)에서 `children` 접근 비용(smoke 8과 build 스크립트가 ms를 찍는다), (d) 샘플(`.wav`)을 MIDI 트랙에 로드하면 Simpler가 만들어지는지(스킬에는 "확인 전"으로 적고 smoke에서 `[info]`).

## 5. 믹서·라우팅·미터 (`handlers/mixer.py`, `tracks.py` 확장)

- `tracks.set` 추가 파라미터: `sends?: {key: raw}`, `sends_db?: {key: dB}`(key는 리턴 인덱스 문자열 `"0"`, 리턴 이름 `"A-Reverb"`, 또는 글자 `"A"`), `crossfade_assign?: "A"|"none"|"B"`(`mixer_device.crossfade_assign = 0|1|2` [미검증]). 기존 `send_index`/`send_value`는 유지. `tracks.get`에 `routing: {"input": name, "input_channel": name, "output": name, "output_channel": name, "monitor": "in|auto|off"|null}` 요약을 추가한다(전부 `safe`).
- `tracks.routing {track}` → `{"input":{"type":{"name","id"},"channel":{...},"types":[name...],"channels":[name...]},"output":{...},"monitor":"in|auto|off"|null,"monitors":["in","auto","off"]}`. 읽는 속성: `input_routing_type.display_name`/`.identifier`, `available_input_routing_types`, `input_routing_channel`, `available_input_routing_channels`, 출력도 같은 꼴, `current_monitoring_state`(0=in, 1=auto, 2=off). MIDI 트랙은 input이 MIDI 포트 목록이고 master는 input이 없다(`safe`로 생략). [미검증] 속성 이름(`display_name`, `identifier`. 멤버 덤프에 routing 객체가 없다). smoke 13.
- `tracks.set_routing {track, input_type?, input_channel?, output_type?, output_channel?, monitor?}` → 이름 매칭(대소문자 무시 정확 → 유일한 부분 문자열, 실패 시 `INVALID_PARAMS`에 가능한 이름 목록) 후 객체 대입: `track.input_routing_type = obj`. 순서: type → (available channels 다시 읽기) → channel. `monitor`는 `current_monitoring_state = {"in":0,"auto":1,"off":2}`. result `tracks.routing`.
- `tracks.meters {tracks?: [ref], returns?=true, master?=true}` → `{"tracks":[{"i","name","l","r","level"}],"returns":[...],"master":{"l","r","level"}}`; 값은 `output_meter_left/right/level`을 소수 4자리로. `has_audio_output`이 false면 0. `undo_step=False`. 미터 단위 [미검증]: 0~1 raw만 돌려주고 dB 환산은 하지 않는다(사용자가 Live 화면과 비교해 `api-findings`에 적는다. 환산식이 확인되면 Phase 4에서 `db` 필드 추가).
- `session.mixer {}` → `{"return_names":["A-Reverb"],"tracks":[{"i","name","kind","vol":"-6.0 dB","vol_raw":0.72,"pan":"C","sends":["-inf dB","-12.0 dB"],"mute":true?,"solo":true?,"out":"Master","devices":[["Reverb",true]]}],"returns":[...같은 키, out 포함...],"master":{"vol","vol_raw","pan","devices"}}`. `mute/solo`는 true일 때만. 8트랙 기준 3KB 이내.

## 6. 자동화 (`handlers/automation.py`)

파라미터 지정: `param`이 DeviceParameter path(`live_set tracks 0 devices 1 parameters 2`, `live_set tracks 0 mixer_device volume`, `... mixer_device sends 0`)이거나, `device`를 함께 주면 `param`은 이름(`resolve_param`). 파라미터가 클립 트랙의 것이 아니면 Live 예외(-32003)를 그대로 전달하고 message에 `(the parameter must belong to the clip's track)`을 붙인다. 시간은 클립 기준 beats(0 = 클립 시작. Phase 0에서 `insert_step(0,1,0.5)` 뒤 `value_at_time(0.5) == 0.5` 확인).

| 메서드 | params | 동작 / result |
|---|---|---|
| `automation.get` | `clip`, `param`, `device?`, `times?: [float]`, `step?` | `env = clip.automation_envelope(p)`; None → `{"param": ref,"exists": false}`. 아니면 `times`(≤256) 또는 `0, step, 2·step, ..., clip.length`(기본 `step = length/32`, 최대 256점)에서 `value_at_time(t)` → `{"param": ref,"exists": true,"range":[min,max],"points":[[t, value, text]...]}`. `undo_step=False`. |
| `automation.set` | `clip`, `param`, `device?`, `points: [{"time", "value"\|"text"\|"db"\|"norm"\|"item"}]`(1~512), `mode?: "steps"\|"linear"`(기본 steps), `replace?=true`, `end?` | 값은 `value_from_spec`으로 먼저 전부 변환(틀리면 아무것도 안 씀). time 오름차순 정렬, 중복 time 거부, `end`(기본 `clip.length`)는 마지막 time보다 커야 한다. `replace`이고 엔벨로프가 있으면 `clip.clear_envelope(p)`; `env = clip.automation_envelope(p) or clip.create_automation_envelope(p)`. `steps`: 점마다 `env.insert_step(t_i, t_{i+1}-t_i, v_i)`(마지막은 `end - t_i`). `linear`: 구간마다 `n = max(1, ceil((t_{i+1}-t_i)/0.25))`개로 나눠 선형 보간한 값을 step으로 넣는다(총 step ≤ 2048, 넘으면 `INVALID_PARAMS`). result `{"param": ref,"mode","steps_written":n,"points": 입력 time들에서 다시 읽은 [[t, value, text]...]}`. |
| `automation.clear` | `clip`, `param?`, `device?`, `all?=false` | `param`이 있으면 `clear_envelope(p)`, 없으면 `all=true`여야 `clear_all_envelopes()`. result `{"cleared": "param"\|"all","exists_after": bool}`. |

[미검증] `clear_envelope` 뒤 `automation_envelope`가 None이 되는지(아니면 기존 env에 덮어쓴다 — 코드가 `or`로 둘 다 처리), 양자화 파라미터 엔벨로프, Arrangement 클립 엔벨로프(smoke 15에서 `[info]`).

## 7. MCP 서버

규칙은 Phase 1·2와 같다(도구 파라미터 이름 = bridge 파라미터 이름, docstring 3줄, 쓰기 도구는 재읽기 결과 반환). `TOOLS` 추가(18개, 합계 56):

| 도구 | bridge | ToolSpec | 비고 |
|---|---|---|---|
| `browser_search(query, roots?, kinds?, limit=20, live=False)` | `browser.find` | composite, read_only, batchable=False | 7.1 |
| `load_browser_item(uri, root, name_path, track, device_index?)` | `browser.load` | 기본 | 결과에 `loaded.path` → batch에서 `"$N.loaded.path"` |
| `device_catalog(query?, device?)` | — | `ToolSpec("catalog", composite=True, read_only=True, batchable=False)` | 7.2. bridge 호출 없음 |
| `insert_device(name, track?, chain?, index=-1)` | `devices.insert` | 기본 | |
| `get_device(device, names?, pads=False)` | `devices.get` | read_only | |
| `set_device(device, params?, on?, name?)` | `devices.set` | 기본 | `params: dict[str, float\|bool\|dict]` |
| `delete_device(device)` | `devices.delete` | destructive, batchable=False | ask |
| `move_device(device, index, track?, chain?)` | `devices.move` | 기본 | |
| `insert_chain(device, index=-1, name?)` | `devices.insert_chain` | 기본 | |
| `set_chain(chain, name?, mute?, solo?, volume?, volume_db?, pan?, send_index?, send_value?)` | `devices.set_chain` | 기본 | |
| `simpler_set_sample(device, path, playback_mode?)` | `devices.simpler_sample` | 기본 | |
| `get_track_routing(track)` | `tracks.routing` | read_only | |
| `set_track_routing(track, input_type?, input_channel?, output_type?, output_channel?, monitor?)` | `tracks.set_routing` | 기본 | `monitor: Literal["in","auto","off"]` |
| `get_meters(tracks?, samples=5, interval_ms=100, returns=True, master=True)` | `tracks.meters` | composite, read_only, batchable=False | 7.3 |
| `get_mixer_snapshot()` | `session.mixer` | read_only | |
| `get_automation(clip, param, device?, times?, step?)` | `automation.get` | read_only | |
| `set_automation(clip, param, points, device?, mode="steps", replace=True, end?)` | `automation.set` | 기본 | `points: list[AutomationPoint]`(pydantic: `time ≥ 0`, 값 키 정확히 하나) |
| `clear_automation(clip, param?, device?, all=False)` | `automation.clear` | 기본 | |

`set_track`에 `sends: dict[str, float] | None`, `sends_db: dict[str, float] | None`, `crossfade_assign: Literal["A","none","B"] | None`을 추가한다.

### 7.1 `browser_search`

1. `catalog.load_browser_index()`(없으면 None). 있으면 `search_index(index, query, roots, kinds, limit)`: 질의를 소문자 토큰으로 나누고 항목마다 점수 — 이름 정확 일치 100, 이름이 질의로 시작 80, 토큰이 모두 이름에 60, 토큰이 모두 `path` 문자열에 30, 아니면 제외. 동점은 경로 짧은 것, 그다음 루트 순서(`instruments drums audio_effects midi_effects sounds max_for_live plugins user_library samples`).
2. 결과가 없거나 인덱스가 없거나 `live=True`면 `browser.find {name: query, roots}`를 한 번 부른다(인덱스가 있는데 `roots`에 `sounds/samples/user_library`만 있으면 live 조회를 건너뛴다 — 느리다).
3. result `{"items":[{"name","uri","root","path","kind"}],"total","source":"index"|"live"|"index+live","index":{"generated_at","age_days","items"}|null}`. 인덱스도 없고 Live도 못 찾으면 ToolError `"no browser item matches 'x'. Build the index with: uv run --python 3.11 scripts/build_browser_index.py (Live must be open)"`.

docstring: `Find loadable browser items (devices, presets .adv, racks/drum kits .adg, samples, plugins) by name; uses catalog/browser_index.json, falls back to a live search.` / `roots: instruments drums audio_effects midi_effects sounds max_for_live plugins user_library samples; kinds: device preset rack sample plugin m4l.` / `Read-only. Pass an item's uri + root + path to load_browser_item.`

### 7.2 `catalog.py`와 `device_catalog`

- `CATALOG_DIR = Path(os.environ.get("ABLETON_CC_CATALOG_DIR") or Path(__file__).resolve().parents[3] / "catalog")`. `load_devices()`·`load_browser_index()`는 `functools.lru_cache`에 mtime을 키로 넣어 파일이 바뀌면 다시 읽는다. 없으면 None.
- `device_catalog(query=None, device=None)`: `device`가 있으면 그 장치(이름·`class_name` 대소문자 무시, 부분 일치 유일)의 `{"name","class_name","type","parameters":[{"name","min","max","default","quantized","items","samples"}]}`; 없으면 `query`로 거른 `{"devices":[{"name","class_name","type","params":n}],"generated_at","live_version"}`. 카탈로그가 없으면 ToolError에 `scripts/dump_device_catalog.py` 안내.

### 7.3 `get_meters`

`samples`(1~20)번 `tracks.meters`를 `interval_ms`(50~500) 간격으로 부르고 트랙별 `peak = max(level)`, `avg`, `l_peak`, `r_peak`를 합친다. result `{"samples","tracks":[{"i","name","peak","avg","l","r"}],"returns":[...],"master":{...},"playing": session.get.is_playing}`(마지막에 `session.get` 한 번). docstring 셋째 줄: `Raw 0-1 meter values (not dB); needs playback to be meaningful. Read-only.`

### 7.4 `set_device` docstring(확정)

```
Set device parameters by name (fuzzy) and/or toggle the device: params {"Frequency": {"text": "1 kHz"}, "Dry/Wet": {"norm": 0.3}, "Filter Type": {"item": "Highpass"}, "Threshold": {"db": -18}, "Attack": 0.2}.
Plain numbers are raw min..max values; text/db/norm/item are converted by Live's display. Nothing is written if any key or value is invalid.
Returns the written params re-read (value + text). One request = one undo step; use `batch` to group.
```

### 7.5 `CLAUDE.md`·설정

- `.claude/settings.json` `permissions.ask`에 `mcp__ableton__delete_device` 추가. 도구 수 56으로 고친다.
- 규칙 8: `악기·이펙트는 browser_search → load_browser_item(프리셋·킷) 또는 insert_device(내장 장치 이름)로 싣고, 파라미터는 set_device로 이름을 써서 바꾼다. 장치·파라미터 이름은 device_catalog에서 먼저 본다. 레시피는 .claude/skills/ableton-sound-design/SKILL.md.`
- 규칙 9: `믹스는 get_mixer_snapshot → set_track(volume_db, pan, sends_db) → 재생 중 get_meters로 확인한다. 절차는 .claude/skills/ableton-mix/SKILL.md. Arrangement 자동화 녹음은 하지 않는다(clip envelope만).`
- `ableton-compose` 스킬의 "악기 주의" 문단을 "악기는 `ableton-sound-design` 스킬로 싣는다"로 바꾼다.

## 8. 스크립트

- `scripts/dump_device_catalog.py` (PEP 723, `bridge_rpc`): 빈 세트 요구(트랙 수를 찍고 확인 프롬프트, `--yes`로 생략). `CC_CATALOG_MIDI`·`CC_CATALOG_AUDIO` 트랙을 만들고 아래 목록을 하나씩 `devices.insert` → `devices.dump` → `devices.delete`. 실패한 이름은 `failed`에 적고 계속. 끝나면 트랙 삭제. 출력 `catalog/devices.json`: `{"live_version","generated_at","devices":{"<insert 이름>":{"class_name","class_display_name","type","parameters":[...]}},"failed":[...]}`. 이름 목록(Live 12 Suite): 악기 `Analog Collision Drift Drum Rack Drum Sampler Electric External Instrument Impulse Instrument Rack Meld Operator Sampler Simpler Tension Wavetable`; MIDI 이펙트 `Arpeggiator Chord MIDI Effect Rack Note Length Pitch Random Scale Velocity`; 오디오 이펙트 `Amp Audio Effect Rack Auto Filter Auto Pan Auto Shift Beat Repeat Cabinet Channel EQ Chorus-Ensemble Compressor Corpus Delay Drum Buss Dynamic Tube Echo EQ Eight EQ Three Erosion External Audio Effect Filter Delay Frequency Shifter Gate Glue Compressor Grain Delay Hybrid Reverb Limiter Looper Multiband Dynamics Overdrive Pedal Phaser-Flanger Redux Resonators Reverb Roar Saturator Shifter Spectral Resonator Spectral Time Spectrum Tuner Utility Vinyl Distortion Vocoder`. 악기·MIDI 이펙트는 MIDI 트랙에, 오디오 이펙트는 오디오 트랙에 넣는다. 이 이름 목록 자체가 [미검증]이며 `failed`가 결과다. 실행은 undo 기록을 채우므로 끝에 "Cmd+Z로 되돌리지 말고 세트를 닫으라"고 출력한다.
- `scripts/build_browser_index.py`: 루트마다 `browser.list(root, depth=3, max_items=2000, time_budget=2.0)`를 부르고 `pending`을 큐에 넣어 반복한다. 기본 루트 `instruments drums audio_effects midi_effects max_for_live plugins sounds user_library`(`--roots`로 변경, `samples`·`packs`는 opt-in). 루트당 `--max-items 20000`. 출력 `catalog/browser_index.json`: `{"live_version","generated_at","roots":{root:{"items":n,"truncated":bool,"ms":n}},"items":[item_json...]}`(loadable만). 끝에 루트별 개수·시간을 출력한다. 전체가 5분을 넘으면 `sounds`를 depth 2로 줄이고 `api-findings`에 적는다.
- `scripts/smoke_sound.py`: 9절.

## 9. 테스트

### 9.1 오프라인(`remote_script/tests/`)

`fake_live.py` 확장: `Device.parameters`에 연속 파라미터("Frequency" 0~1, 표시 `"%.0f Hz"`로 20~20000 로그 매핑 대신 선형 `20 + v*980`)와 양자화 파라미터("Filter Type", `value_items = ["Lowpass","Highpass","Bandpass"]`, min 0 max 2)를 둔다. `Track.insert_device(name)`이 이름에 따라 `RackDevice`(`"Rack"` 포함: `chains`, `insert_chain`, `can_have_chains`, `"Drum Rack"`이면 `drum_pads` 128개와 `can_have_drum_pads`), `SimplerDevice`(`replace_sample`, `sample`), `PluginDevice`, 그 밖에 `Device`를 만든다. `Chain(devices, mixer_device: ChainMixerDevice, mute, solo, name, insert_device, delete_device)`. `Song.move_device(device, target, index)`. `Track`에 routing(`available_output_routing_types` = `[RoutingType("Master"), RoutingType("Sends Only")]` 등, `display_name`/`identifier`), `current_monitoring_state`, `output_meter_*`(기본 0.0, 테스트가 값을 넣음). `Clip`에 `automation_envelope(p)`, `create_automation_envelope(p)`, `clear_envelope(p)`, `clear_all_envelopes()`; `Envelope.insert_step(t, d, v)`는 구간 목록에 넣고 `value_at_time(t)`는 마지막으로 덮은 구간 값(없으면 파라미터 현재값). `Browser` 트리: `audio_effects/[Utility(device), Reverb(device, children: Hall.adv)]`, `instruments/[Electric, Operator]`, `drums/[Drum Rack/[Kit-Core 808.adg]]`; `load_item(item)`은 `song.view.selected_track.devices`에 항목 이름의 장치를 append(악기면 기존 악기를 교체하도록 플래그 `REPLACE_INSTRUMENT` 두 경우 모두 테스트). `Live.Application.get_application().browser`가 이 트리를 돌려준다.

테스트(통과 기준은 각 항목의 단언):
- `test_devices_offline.py`: `devices.insert` → `devices.get` 모양(`params` 4항, `on`, `parent`); `resolve_param` 6단계(정확, 대소문자, `"filtertype"`, 유일 접두 `"Freq"`, 모호 `"F"` → 후보 목록 메시지, 없음); `value_from_spec` 7형태(범위 밖 거부, `text` quantized/연속, `db`, `norm`, `item` 이름·인덱스, `default`, bool); `devices.set`이 하나라도 틀리면 아무것도 안 바뀜; `on=false` → `parameters[0]`; `devices.move` 트랙 내·chain으로; `insert_chain`+`set_chain`; `devices.delete` chain 안 장치; `simpler_sample` 파일 없음 거부·있음 통과(tempfile); `devices.dump` samples 개수; 등록 플래그(`devices.delete` batchable False, `devices.get` undo_step False).
- `test_browser_offline.py`: `browser.list` depth·max_items·`pending`; `browser.find` 토큰 매칭·limit; `browser.load` 이름 경로 → uri 확인, 경로 어긋남 → BFS fallback, `selected_track` 복원(예외 때도), `loaded`/`replaced`/`pending` 세 경우, `device_index`로 `move_device` 호출.
- `test_automation_offline.py`: `automation.set` steps 값과 duration, linear 보간 점 수·중간값, 중복 time 거부, `replace` → clear 호출, `automation.get` 기본 샘플 수 33, `clear all=false` 거부.
- `test_handlers_offline.py` 추가: `tracks.set sends_db {"A-Reverb": -12}`·`sends {"0": 0.5}`; `tracks.routing`·`set_routing`(이름 매칭·모호 거부·monitor); `tracks.meters` 모양; `session.mixer` 모양·크기.

### 9.2 MCP(`mcp_server/tests/`)

- `test_tools.py`: `EXPECTED_TOOL_COUNT = 56`, `DESTRUCTIVE`에 `delete_device`, `UNBATCHABLE`에 `delete_device browser_search device_catalog get_meters`, SAMPLES 18개 추가(composite 3개는 None).
- `test_catalog.py`: fixture JSON으로 `search_index` 점수·정렬·roots/kinds 필터; `device_catalog(device="auto filter")` 부분 일치; 파일 없음 → ToolError 메시지에 스크립트 이름; mtime 바뀌면 다시 읽음.
- `test_browser_tools.py`: 인덱스 있음+적중 → bridge 요청 0개, `source == "index"`; 적중 없음 → `browser.find` 1회, `source == "live"`; `live=True` → 둘 다; `load_browser_item` 전달 파라미터.
- `test_mixer_tools.py`: `get_meters(samples=3)` → `tracks.meters` 3회 + `session.get` 1회, `peak == max`, `avg`; `set_track(sends_db=...)` 전달.
- `test_devices_tools.py`: `set_device(params={"Frequency": {"text": "1 kHz"}})` 전달; `points` 검증(값 키 둘 → is_error, 요청 0개); batch 안 `insert_device` → `set_device device="$0.path"` 변환.

### 9.3 Live smoke `scripts/smoke_sound.py`

PEP 723, `bridge_rpc`, 임시 이름 `CC_SOUND_*`, 단계마다 별도 요청, `finally` 정리, `[pass|fail|info]`. `info`는 미검증 동작의 관찰 기록이고 실패로 세지 않는다. 종료 코드는 fail이 있을 때 1.

1. baseline: `ping`의 `bridge_version`이 `0.3.0`(아니면 fail: "Live를 재시작하라"), `undo_mode == deferred_end`, 트랙·리턴·씬 수, `session.get.selected` 저장.
2. `tracks.create midi CC_SOUND_SYN` → `devices.insert name="Operator"` → `devices.get`: `type`(값을 info로 기록), `params[0][1] == "Device On"`, `len(params) >= 30`, `on == true`.
3. `devices.set params={"volume": {"db": -12}}` → `set[0].text`에 `-12`; `{"VOLUME": {"default": true}}` 복원; `{"Device On": false}` → `on == false` → `on=true`로 복원; 모호한 키(`"a"`) → -32602에 `ambiguous`; 없는 키 → -32602. 여기서 difflib도 간접 확인(`"volme"` → Volume로 풀리면 pass, -32602 "no parameter"면 info "difflib 없음").
4. **소리 확인:** `clips.create_session slot 0 length 4` + `notes.add` C3 4박 → `clips.fire` → 0.6초 → `tracks.meters tracks=[n]` → `level > 0`이면 pass, 0이면 info "no signal: Live 오디오 출력 확인" (`l`·`r`·`level` 키 존재는 fail 기준) → `clips.fire stop`, `transport stop`.
5. `devices.insert name="Auto Filter"` → `devices.get names=["Filter Type","Frequency"]` → `detail[0].items` 비어 있지 않음 → `devices.set {"Filter Type": {"item": items[1]}}` → text == items[1]; `{"Filter Type": {"item": 0}}` 복원; `{"Frequency": {"norm": 0.5}}` → `abs(value - (min+max)/2) < 1e-3`; `{"Frequency": {"text": "<현재 text>"}}` 왕복 → value 오차 < 1%.
6. `devices.insert name="Audio Effect Rack"` → `devices.insert_chain name=CC_CHAIN` → `name == CC_CHAIN`(아니면 info) → `devices.set_chain volume_db=-3 mute=true` → `vol.text == "-3.0 dB"`, `mute` → `devices.move` Auto Filter를 `chain`으로 index 0 → `chain devices == ["Auto Filter"]`([미검증] → 실패 시 info로 기록하고 `move_device` Chain 대상은 설계에서 뺀다) → `devices.insert chain=... name="Utility"` → pass 또는 info("Chain.insert_device 없음").
7. `devices.delete` chain 안 Utility(있으면) → 수 −1; `devices.delete` rack → 트랙 장치 수 −1.
8. 브라우저: `browser.list root=audio_effects depth=1` → 이름에 `Utility` 포함, `ms` 기록; `browser.find name="Utility"` → `uri == "query:AudioFx#Utility"`, `visited` 기록; `browser.load {uri, root, name_path, track: n, device_index: 1}` → `loaded.class_name == "StereoGain"`, `devices[1]`이 그것, `selected_restored`, `session.get.selected.track`이 1단계와 같음; `browser.find name="Electric" roots=[instruments]` → `browser.load` onto SYN → `replaced`를 info로 기록(교체인지 추가인지), `ms` 기록; `browser.list root=drums depth=2 time_budget=2.0` → `ms`·`items`·`pending` 수 info.
9. undo 결합: `before = 트랙 이름 목록`; `batch [tracks.create midi CC_SOUND_B, browser.load Utility "$0.path"]` → `transport undo` 1회 → 이름 목록이 `before`와 같으면 pass("load가 bracket에 합쳐짐"), `CC_SOUND_B`가 남고 장치만 사라졌으면 info("load는 단계를 나눔 → 도구 설명에 적을 것") 후 트랙 삭제.
10. 드럼: `tracks.create midi CC_SOUND_DR` → `devices.insert name="Drum Rack"` → `devices.get pads=true` → `can_have_drum_pads` 참, `pads == []`; `lom.describe "... drum_pads 36"`의 props 이름을 info로 기록(DrumPad 멤버); `browser.find name="Kit" roots=[drums]` 첫 `.adg` → `browser.load` → `devices.get pads=true`의 `pads`가 비어 있지 않으면 pass, 킷을 못 찾으면 info.
11. Simpler: `devices.insert name="Simpler"` on DR 트랙 → `devices.simpler_sample path=<probe_tone.wav>`(`probe_live.ensure_wav` 재사용) → `sample.file_path`가 `probe_tone.wav`로 끝남; `playback_mode=1` → 값 info.
12. 리턴·센드: `tracks.create return CC_SOUND_RET` → `devices.insert track=<return path> name="Reverb"` → `class_name` 기록, 장치 수 1; `tracks.set track=n sends_db={"CC_SOUND_RET": -12}` → 해당 send text `"-12.0 dB"`; `sends={"<idx>": 0.0}` 복원.
13. 라우팅: `tracks.routing n` → `output.types`에 `Master`와 `Sends Only` 포함, `monitor`가 `in|auto|off`; `tracks.set_routing output_type="Sends Only"` → `output.type.name == "Sends Only"` → `"Master"` 복원; `monitor="in"` → 읽고 `"auto"` 복원; 모호한 이름 → -32602.
14. `session.mixer` → `tracks`에 `CC_SOUND_SYN`, 키 `vol vol_raw pan sends out devices`, `return_names`에 `CC_SOUND_RET`, 전체 길이 < 8KB.
15. 자동화: SYN 클립, `device=<Auto Filter path> param="Frequency"`로 `automation.set points=[{time 0, norm 0.2},{time 2, norm 0.8}] mode=steps` → `automation.get times=[1.0, 3.0]` 값이 `min+0.2·range`, `min+0.8·range`(오차 1e-3); `mode=linear` 같은 점 → `times=[1.0]` 값이 중간값 ±10%; `automation.clear param` → `exists_after == false`; `param="live_set tracks n mixer_device volume"` steps 2점 → `exists == true`; `clear all=true`. Arrangement 클립(`clips.create_arrangement`)에 같은 set → 결과를 info.
16. 정리: `CC_SOUND_` 트랙·리턴 삭제, selected 복원, 수 비교.

## 10. 스킬

`.claude/skills/ableton-sound-design/SKILL.md`(frontmatter `name: ableton-sound-design`, description: "Ableton Live에 악기·이펙트를 싣고(browser_search/load_browser_item/insert_device) 파라미터를 set_device로 만지는 절차와 장치 레시피. '소리 나게 해줘', 'Rhodes 올려줘', '로파이 체인', '드럼킷 로드'면 쓴다"), 130줄 이내:
1. 워크플로: `get_session_overview` → 어떤 트랙에 무엇을 실을지 정함 → `device_catalog`(이름 확인) 또는 `browser_search`(프리셋·킷) → **batch 하나**로 `insert_device`/`load_browser_item` + `set_device device="$N.path"` + `set_track sends_db` → `get_device`로 확인 → 들려주고(`fire_clip`) `get_meters`. 로드는 `selected_track`을 잠깐 바꿨다가 되돌린다는 점, 악기는 트랙당 하나(기존 악기 교체 여부는 `replaced`로 확인)라는 점을 적는다.
2. 도구 요약표(9개)와 `set_device` 값 형식(7.4).
3. 레시피(장치 + 핵심 파라미터. **파라미터 이름은 `device_catalog`로 확인하고 다르면 거기 나온 이름을 쓴다**고 명시): Rhodes-like = `Electric`(기본 프리셋, `Volume` −6 dB, 필요하면 `browser_search "Electric" roots=[sounds]`로 "Piano & Keys" 프리셋); 서브 베이스 = `Operator`(기본 사인, `Transpose` −12, `Volume` −8 dB) 또는 `Drift`(`Osc 1 Shape` 사인, 필터 낮게); 로파이 체인 = `Auto Filter`(Lowpass 3~5 kHz) → `Redux`(비트/다운샘플 약하게) → `Vinyl Distortion`(crackle) → `Utility`(Gain −3 dB); 드럼킷 = `browser_search "Kit" roots=[drums]` 중 장르 단어("Core", "808", "Lofi", "Boom") → `load_browser_item`, 없으면 `insert_device "Drum Rack"` 후 사용자에게 패드 채우기 요청; 리버브 리턴 = `create_track return` + `insert_device "Reverb"`(`Decay Time` 2~3 s, `Dry/Wet` 100 %) + `set_track sends_db`; 딜레이 리턴 = `Echo` 또는 `Delay`; Simpler 원샷 = `insert_device "Simpler"` + `simpler_set_sample`; 서드파티 플러그인은 Configure 목록만.
4. 자동화: `set_automation` 예시(필터 스윕 `mode="linear"`, 볼륨 페이드 `param="... mixer_device volume"`), Arrangement 녹음은 하지 않음.
5. 규칙: 파라미터는 raw보다 `text`/`db`/`norm`으로 쓰기, 틀린 이름이면 `get_device names=[...]`로 확인, 삭제는 허락 뒤.

`.claude/skills/ableton-mix/SKILL.md`(`name: ableton-mix`, description: "믹싱·게인 스테이징·버스/리턴 구성·EQ·컴프 가이드와 미터 확인 순서. '믹스 잡아줘', '소리 작아', '밸런스', '리버브 센드'면 쓴다"), 100줄 이내:
1. 순서: `get_mixer_snapshot` → 목표 정리(장르별 대략의 밸런스: 킥·베이스 기준, 코드 −6~−10 dB 아래) → `batch`로 `set_track volume_db/pan/sends_db` → 재생(`fire_scene` 또는 `transport play`) → `get_meters samples=10` → 조정 → `transport stop`.
2. 게인 스테이징: 미터는 raw 0~1(dB 아님)이며 상대 비교용. 트랙 peak가 master peak에 가깝게 붙으면 내린다. 마스터에 리미터를 걸지 말고 헤드룸을 남긴다(사용자에게 알림).
3. 버스·리턴: 리턴 A Reverb, B Delay 기본 구성. 센드는 `sends_db`로 −18~−8 dB부터. 트랙 그룹은 API로 못 만든다(사용자 안내). 라우팅은 `set_track_routing`(예: 사이드체인용 출력 "Sends Only").
4. EQ·컴프 가이드(장치·파라미터 이름은 카탈로그로 확인): `Channel EQ`(로우컷, 하이 셸프), `EQ Eight`(밴드 On/Freq/Gain), `Compressor`(Threshold, Ratio, Attack, Release, Makeup), `Glue Compressor`(버스), `Utility`(gain, width, mono bass).
5. 체크리스트: 클리핑 없음, 베이스 모노, 리버브 과다 금지, 팬 균형, 필요하면 `get_automation`으로 페이드 확인.

## 11. 미검증 API와 검증·대안

| 항목 | 쓰는 곳 | 검증 | 실패 시 |
|---|---|---|---|
| `Device.type` enum 이름 | `devices.get` | smoke 2 | 실제 이름을 그대로 쓰고 docstring 수정 |
| `difflib` 사용 가능 | `resolve_param` | smoke 3 | (6)단계 생략 |
| `Device.name` 쓰기 | `devices.set name` | smoke 3(선택) | `warnings`로 보고, 도구에서 `name` 제거 |
| `Chain.insert_device`, `Chain.delete_device`, `Chain.name`·`mute`·`solo`·`ChainMixerDevice` 멤버 | `devices.insert chain`, `delete`, `set_chain` | smoke 6·7 | 없는 것은 `INVALID_PARAMS`/생략, 로드는 `load_browser_item` 안내 |
| `move_device` Chain 대상 | `devices.move chain` | smoke 6 | `chain` 파라미터 제거 |
| 브라우저 로드가 기존 악기를 교체하는지, bracket에 합쳐지는지, `children` 비용, 샘플 로드 결과 | `browser.load`, 인덱스 빌드 | smoke 8·9·10, build 스크립트 ms | 결과를 docstring·스킬·`api-findings`에 적음. 비용이 크면 기본 루트에서 `sounds` 제외 |
| DrumPad/DrumChain 멤버(`note`, `chains`, `in_note`…) | `devices.get pads` | smoke 10(`lom.describe`) | `safe()` 읽기라 키만 빠짐 |
| `playback_mode` 쓰기 | `simpler_sample` | smoke 11 | 파라미터 제거 |
| 리턴 트랙 `insert_device` | `devices.insert` | smoke 12 | `browser.load` 경로 안내 |
| routing 객체 속성(`display_name`, `identifier`), setter, `current_monitoring_state` | `tracks.routing/set_routing` | smoke 13 | 이름을 `str(obj)`로, setter 실패면 도구 제거 |
| `crossfade_assign` | `tracks.set` | smoke 12(선택) | 파라미터 제거 |
| 미터 값의 dB 환산 | `get_meters` | 사용자 수동 비교 | 그대로 raw |
| `clear_envelope` 뒤 상태, quantized 엔벨로프, Arrangement 클립 엔벨로프 | `automation.*` | smoke 15 | `or` 경로가 처리; Arrangement는 docstring에 "미확인" |
| 카탈로그 장치 이름 목록 | `dump_device_catalog.py` | 스크립트 `failed` | 이름 수정, `api-findings`에 기록 |

## 12. 구현 순서(권장)

1. `common.py` 헬퍼 + `fake_live` 확장 + `test_devices_offline`(resolve_param, value_from_spec 먼저) → 2. `devices.py` → 3. `browser.py`, `automation.py`, `mixer.py` + 오프라인 테스트 → 4. `lom.py`·`tracks.py` 확장, `loader`·`register`, 버전 0.3.0 → 5. Live 재시작 후 `smoke_sound.py`를 돌려 11절 처리(여기서 `api-findings` 갱신) → 6. `catalog.py`, MCP 도구 4모듈, 테스트, 도구 56개 확인 → 7. `dump_device_catalog.py`·`build_browser_index.py` 실행해 `catalog/*.json` 생성 → 8. 스킬 2개, `CLAUDE.md`, `settings.json`, `progress.md`.

## 13. Phase 3 완료 기준

1. 오프라인 unittest 전부 통과, `cd mcp_server && uv run pytest` 전부 통과, `list_tools` 56개, 새 도구 docstring 3줄 이내, `permissions.ask`에 `delete_device`.
2. `scripts/smoke_sound.py`가 빈 세트에서 fail 0(info는 허용하되 전부 `api-findings.md`에 옮겨 적음). `smoke_live.py` 31/31, `smoke_compose.py` 10/10 유지. 4단계 소리 확인이 `pass`(미터 > 0).
3. `catalog/devices.json`에 장치 50개 이상(`failed` 목록은 `api-findings`에), `catalog/browser_index.json`에 `instruments drums audio_effects midi_effects` 항목이 있고 `Utility`·`Electric`·Drum Rack 킷 하나가 `browser_search`로 찾아진다. 인덱스 빌드 시간을 `progress.md`에 적는다.
4. Claude Code 세션(`scripts/produce.sh`)에서 Phase 2 결과(Drums/Bass/Rhodes 트랙) 위에 **"Phase 2 로파이 트랙에 드럼킷·베이스·Rhodes 악기와 리버브 리턴을 걸어서 소리 나게 해줘"**가 end-to-end로 된다. 기대 흐름: `get_session_overview` → `browser_search "Kit" roots=[drums]`(필요하면 `device_catalog`) → **batch 하나**: `load_browser_item`(킷 → Drums), `insert_device "Operator"`(Bass) + `set_device "$N.path" {Transpose −12, Volume −8 dB}`, `insert_device "Electric"`(Rhodes), `create_track return "Reverb"` + `insert_device "$M.path" "Reverb"` + `set_device` + `set_track sends_db`×3 + `set_track volume_db`×3 → `fire_scene 0` → `get_meters samples=10` → 결과 보고. 사용자 확인: 세 트랙에서 소리가 나고 리버브가 들린다. **Cmd+Z 기대:** batch 하나이므로 한 번에 악기·리턴·센드가 모두 사라진다(smoke 9에서 `browser.load`가 단계를 나누는 것으로 확인되면 "킷 로드만 한 번 더"로 수정하고 도구 설명에 적는다). `fire_scene`은 Live가 스스로 단계를 닫으므로 별도.
5. 같은 세션에서 "Rhodes에 필터 스윕 자동화 8마디 넣고 전체 밸런스 잡아줘"가 `insert_device "Auto Filter"` → `set_automation mode="linear"` → `get_mixer_snapshot` → `set_track` batch → `get_meters`로 된다(undo 두세 단계).
6. 두 스킬이 각각 130·100줄 이내이고, 4번 시나리오의 대화 로그에서 모델이 sound-design 스킬의 레시피(Operator 서브 베이스, Electric, Reverb 리턴)를 실제로 썼다.
