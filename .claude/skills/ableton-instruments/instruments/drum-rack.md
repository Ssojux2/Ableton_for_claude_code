# Drum Rack

## 식별
- 키: `DrumGroupDevice`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 17개)
- 출처: Ableton Live 12 Reference Manual, "Instrument, Drum and Effect Racks" 26.1, 26.3, 26.5, 26.7, 26.8, 26.9, https://www.ableton.com/en/live-manual/12/instrument-drum-and-effect-racks/
- 확인한 날: 2027-01-01. `## 절차`의 `batch`가 받아들여지고 값과 체인이 맞게 읽히는 것은 Live 12.4.17에서 확인했다. 빈 랙의 체인에 Simpler와 샘플을 넣는 것도 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 드럼 킷이다. 노트마다 다른 소리를 내고, 소리마다 음량과 이펙트를 따로 준다.
- 놓는 자리: MIDI 트랙의 악기 자리에 넣는다. 오디오 트랙에는 넣을 수 없다.
- 레벨: 패드의 체인 음량(`set_chain`의 `volume_db`)으로 킥, 스네어, 햇의 비율을 맞춘다. 킷 전체는 트랙 음량으로 맞춘다.
- Dry/Wet: 없음

## 구조
랙에는 체인이 있다. 패드 하나가 체인 하나고, 여러 체인이 한 패드에 놓일 수도 있다. 체인 안의 순서는 MIDI 이펙트, 악기, 오디오 이펙트다. 다른 랙과 달리 체인은 정해진 노트만 받는다. 장치 화면의 이름은 Receive다. 패드는 MIDI 노트 128개에 하나씩 있다. 체인마다 악기에 보낼 노트와 초크 그룹도 정한다. 장치 화면의 이름은 Play와 Choke다. 초크 그룹은 16개다. 같은 그룹의 체인은 하나가 울리면 나머지가 멈춘다. 닫힌 햇이 열린 햇을 끊을 때 쓴다. 키 존, 벨로시티 존, 체인 선택 존은 없다. 랙 안에 리턴 체인을 여섯 개까지 둘 수 있고, 그때 체인마다 센드가 생긴다.

`get_device`에 `pads`를 true로 주면 `pads`에 채워진 패드만 나온다. 패드마다 `note`, `name`, `path`, 체인 수, `mute`, `solo`가 있다. 노트 36이 C1이다. `chains`에는 체인마다 `path`, `name`, `vol`, `mute`와 장치 이름 목록이 나온다. 보통 패드의 이름이 체인의 이름과 같으므로 이름으로 둘을 잇는다 [미검증]. 체인 둘이 한 노트에 놓이면 패드의 이름이 `Multi`로 나온다. 이름으로 이을 수 없으면 `lom_children`에 패드의 `path`와 `prop="chains"`를 주어 그 패드의 체인을 본다 [미검증]. 이 랙에는 `chain_guides`가 나오지 않는다. 프리셋 킷에서는 체인 안의 장치 이름이 패드의 이름과 같아서, `chains`의 목록만 보고는 어느 악기인지 알 수 없다. 패드의 악기는 `<랙 경로> chains 0 devices 0` 꼴의 경로로 `get_device`를 불러 `guide`를 본다. Simpler, `Drum Sampler`, `Instrument Rack`이 흔하다.

## 도구로 하는 일
| 하려는 일 | 도구 | 비고 |
|---|---|---|
| 킷 싣기 | `browser_search`, `load_browser_item` | `roots`에 `drums`를 준다. 있던 악기는 교체된다. 싣는 것이 undo 한 단계를 따로 만든다 |
| 빈 랙 넣기 | `insert_device` | `name`은 `Drum Rack`이다. 패드가 비어 있어서 소리가 나지 않는다 |
| 채워진 패드 보기 | `get_device` | `pads`를 true로 준다 |
| 패드의 음량, 팬, 뮤트, 솔로, 이름 | `set_chain` | 그 패드의 체인 경로에 쓴다 |
| 패드의 센드 | `set_chain` | `send_index`와 `send_value`(raw 0~1)를 함께 준다. 랙 안에 리턴 체인이 있어야 한다 |
| 리턴 체인 보기 | `lom_children` | 랙 경로에 `prop`으로 `return_chains`를 준다 |
| 패드의 소리 바꾸기 | `get_device`, `set_device` | 체인 안의 악기 경로에 쓴다. 그 악기의 문서를 먼저 읽는다 |
| 패드에 이펙트 넣기 | `insert_device` | `chain`에 체인의 경로를 준다. 그 패드에만 걸린다 |
| 패드의 Simpler에 든 샘플 바꾸기 | `simpler_set_sample` | 체인 안의 장치가 Simpler일 때만 된다. `Drum Sampler`는 도구가 거부한다 |
| 매크로 돌리기 | `set_device` | 이름은 `get_device`에 나온 것을 쓴다 |
| 드럼 노트 쓰기 | `compose_drums`, `add_notes` | `pads`에 나온 `note`에 맞춘다 |
| Receive, Play, Choke 읽기 | `lom_get` | 체인 경로에서 `in_note`, `out_note`, `choke_group`을 읽는다. 차례로 Receive, Play, Choke다. 새 체인은 36, 60, 0이다. `in_note`가 -1이면 모든 노트를 받는다는 것은 확인하지 못했다 [미검증] |
| 빈 패드에 샘플 넣기 | 없음 | 사용자가 브라우저에서 샘플을 패드로 끌어다 놓는다. 그러면 Simpler가 든 체인이 생긴다 |
| 빈 랙에 샘플 하나 넣기 | `insert_chain`, `insert_device`, `simpler_set_sample` | 랙에 체인을 만들고, 그 체인에 `Simpler`를 넣고, 그 Simpler에 샘플을 넣는다. 새 체인은 노트 36에 놓인다. 체인을 더 만들어도 모두 36이라서 함께 울린다 |
| Receive, Play, Choke 바꾸기 | 없음 | 사용자가 체인 목록의 입출력 영역에서 고친다. `lom_describe`에는 `in_note`, `out_note`, `choke_group`이 쓸 수 있는 속성으로 나온다. `lom_set`으로 해 보지는 않았다 [미검증] |
| 리턴 체인 만들기 | 없음 | 사용자가 체인 목록 아래의 리턴 자리에 오디오 이펙트를 놓는다 |
| 매크로에 파라미터 잇기 | 없음 | 사용자가 랙의 Map 버튼을 켜고 파라미터와 매크로를 차례로 고른다 |
| 패드를 다른 트랙으로 꺼내기 | 없음 | 사용자가 체인을 다른 트랙으로 끌어다 놓는다. 믹서에서 끌면 노트도 함께 옮겨진다 |

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 매크로 | `Macro 1`, `Macro 2`, `Macro 3`, `Macro 4`, `Macro 5`, `Macro 6`, `Macro 7`, `Macro 8`, `Macro 9`, `Macro 10`, `Macro 11`, `Macro 12`, `Macro 13`, `Macro 14`, `Macro 15`, `Macro 16` | 0~127 (처음 0) | 체인 안의 파라미터에 이어서 한꺼번에 움직이는 노브다. 빈 랙에서는 아무것도 이어져 있지 않아서 돌려도 소리가 그대로다. 처음에는 여덟 개가 보인다 |
| 패드마다의 음량, 팬, 센드 | 없음 | - | 파라미터 목록에 없다. `set_chain`으로 쓴다 |
| 패드마다의 음정, 길이, 필터 | 없음 | - | 패드 안의 악기에 있다. 그 악기에 `set_device`를 쓴다 |
| 체인 고르기 | 없음 | - | 이 랙에는 체인 선택이 없다. 노트가 체인을 고른다 |

## 헷갈리는 이름
- 패드 번호와 체인 번호는 다르다. `drum_pads 36`은 노트 36의 패드이고, `chains 0`은 체인 목록의 첫 체인이다. 킥이 늘 `chains 0`인 것은 아니다.
- 킷의 배치는 저마다 다를 수 있다. `compose_drums`의 이름(kick 36, snare 38, hh 42)은 GM 번호다. 쓰기 전에 `pads`의 `note`와 `name`을 보고, 다르면 MIDI 번호로 쓴다.
- 프리셋 킷에서는 매크로의 이름이 `Macro 1`이 아닐 수 있다 [미검증]. `get_device`로 이름을 먼저 본다.
- "킥만 키워줘"는 `set_chain`이다. 트랙 음량을 바꾸면 킷 전체가 커진다.
- 센드가 둘이다. `set_chain`의 센드는 랙 안의 리턴 체인으로 간다. `set_track`의 센드는 세트의 리턴 트랙으로 가고 킷 전체에 걸린다.
- Receive는 체인이 받는 노트이고 Play는 악기에 보내는 노트다. Play를 바꾸면 악기의 음정이 달라질 수 있다.
- `Instrument Rack`, `Audio Effect Rack`에 있는 `Chain Selector`가 이 랙에는 없다.

## 절차
경로에 쓴 번호는 예시다. 킷의 `uri`, `root`, `name_path`는 `browser_search`의 결과에서 가져온다.

킷을 싣고 패드 읽기
싣고 나서 어느 노트에 어떤 소리가 있는지 바로 본다. `$0.loaded.path`는 실린 랙의 경로다.

```json
[
  {"tool": "load_browser_item", "params": {"uri": "query:Drums#FileId_5480", "root": "drums", "name_path": ["505 Core Kit.adg"], "track": 0}},
  {"tool": "get_device", "params": {"device": "$0.loaded.path", "pads": true}}
]
```

패드마다 음량 맞추기
먼저 `get_device`로 어느 체인이 어떤 소리인지 본다. 아래는 첫 체인이 킥, 셋째 체인이 햇일 때다. 위의 505 Core Kit은 첫 체인이 Rimshot, 둘째가 Snaredrum이라서 번호가 다르다.

```json
[
  {"tool": "set_chain", "params": {"chain": "live_set tracks 0 devices 0 chains 0", "volume_db": -3}},
  {"tool": "set_chain", "params": {"chain": "live_set tracks 0 devices 0 chains 2", "volume_db": -9, "pan": 0.2}}
]
```

한 패드에만 이펙트 걸기
체인 끝에 넣으면 그 패드의 소리에만 걸린다. 아래는 둘째 체인이 스네어일 때다. 505 Core Kit이 그렇다.

```json
[
  {"tool": "insert_device", "params": {"name": "Saturator", "chain": "live_set tracks 0 devices 0 chains 1"}}
]
```

## 한계
- 빈 패드에 샘플을 넣는 일은 사용자에게 넘긴다. 도구로는 빈 랙의 노트 36에 소리 하나를 넣는 데까지 확인했다. 다른 패드로 옮기려면 체인의 `in_note`를 `lom_set`으로 바꿔야 한다. 이것은 확인하지 못했다 [미검증]. 여러 소리가 필요하면 먼저 킷을 찾아 싣는다.
- `Drum Sampler`는 체인에도 `insert_device`로 넣을 수 없다. 체인에는 Simpler를 넣는다.
- `.adg` 킷이 모두 이 랙은 아니다. 결과의 `class_name`이 `DrumGroupDevice`인지 본다. Impulse나 `Instrument Rack`이면 그 문서를 읽는다.
- 랙 안의 랙에 든 Drum Rack에는 패드가 나오지 않는다. 그때는 `chains`로 본다.
- 패드를 비우거나 체인을 지우는 전용 도구가 없다. 필요 없는 패드는 `set_chain`의 `mute`로 끄고, 지우는 것은 사용자에게 부탁한다.
- 매크로 매핑과 배리에이션은 도구로 다룰 수 없다. 배리에이션의 수는 랙의 속성 `variation_count`로 읽는다.
