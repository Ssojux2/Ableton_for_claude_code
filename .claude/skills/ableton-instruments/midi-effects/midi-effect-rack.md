# MIDI Effect Rack

## 식별
- 키: `MidiEffectGroupDevice`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 18개)
- 출처: Ableton Live 12 Reference Manual, "Instrument, Drum and Effect Racks" 26.1, 26.3, 26.5, 26.6, 26.8, https://www.ableton.com/en/live-manual/12/instrument-drum-and-effect-racks/
- 확인한 날: 2027-01-01. `## 절차`의 `batch`가 받아들여지고 값과 체인이 맞게 읽히는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: MIDI 이펙트 여러 개를 하나로 묶는다. 같은 노트를 여러 갈래로 나눠 따로 바꾸고 다시 합치는 데도 쓴다.
- 놓는 자리: MIDI 트랙의 악기 앞에 넣는다. `Instrument Rack`이나 `Drum Rack`의 체인 안에서도 악기 앞이다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 구조
랙에는 체인이 있고 체인마다 MIDI 이펙트가 차례로 놓인다. 들어온 MIDI는 모든 체인에 똑같이 들어간다. 체인은 저마다 노트를 바꾸고, 그 결과가 합쳐져 랙 밖으로 나간다. 체인 입구에는 존이 셋 있다. 노트는 키 존, 벨로시티 존, 체인 선택 존을 차례로 지난다. 새 체인의 키 존과 벨로시티 존은 모든 노트를 지나가게 하는 것으로 본다 [미검증]. 이 랙에는 악기와 오디오 이펙트를 넣을 수 없다. 체인에는 음량과 팬이 없다.

`insert_device`로 실은 랙에는 체인이 없다. 먼저 `insert_chain`으로 체인을 만든다. `get_device`에 랙의 경로를 주면 `chains`에 체인마다 `path`, `name`, `mute`와 장치 이름 목록이 나온다. 체인의 첫 장치는 `<랙 경로> chains 0 devices 0`이다. 문서가 있는 장치는 `chain_guides`에 경로와 문서 이름이 함께 나온다.

## 도구로 하는 일
| 하려는 일 | 도구 | 비고 |
|---|---|---|
| 빈 랙 넣기 | `insert_device` | `name`은 `MIDI Effect Rack`이다. 악기 앞에 놓이도록 `index`에 0을 준다 |
| 프리셋 랙 싣기 | `browser_search`, `load_browser_item` | 싣는 것이 undo 한 단계를 따로 만든다 |
| 체인 만들기 | `insert_chain` | `device`에 랙의 경로를 준다. `name`을 함께 주면 이름이 붙는다 |
| 체인에 MIDI 이펙트 넣기 | `insert_device` | `track` 대신 `chain`에 체인의 경로를 준다 |
| 있던 MIDI 이펙트를 체인으로 옮기기 | `move_device` | `chain`과 `index`를 준다. 옮기면 뒤에 있던 장치들의 경로가 바뀐다. 결과의 경로를 쓴다 |
| 체인의 뮤트, 솔로, 이름 | `set_chain` | `mute`, `solo`, `name`만 쓴다. `volume_db`는 거부된다. 체인에 음량이 없기 때문이다. `pan`도 없다 |
| 체인 안의 장치 만지기 | `get_device`, `set_device` | 경로는 `<랙 경로> chains 0 devices 0` 꼴이다 |
| 매크로 돌리기 | `set_device` | 이름은 `get_device`에 나온 것을 쓴다 |
| 보이는 매크로 늘리고 줄이기 | `lom_call` | 랙 경로에 `add_macro`, `remove_macro`를 부른다 [미검증]. 지금 보이는 수는 속성 `visible_macro_count`다. `batch`에 넣을 수 없다 |
| 매크로에 파라미터 잇기 | 없음 | 사용자가 랙의 Map 버튼을 켜고 파라미터와 매크로를 차례로 고른다 |
| 키 존, 벨로시티 존, 체인 선택 존 | 없음 | 사용자가 체인 목록의 Key, Vel, Chain 버튼을 눌러 고친다 |
| 매크로 배리에이션, 무작위 | 없음 | 사용자가 랙의 배리에이션 목록과 Rand 버튼을 쓴다. 배리에이션의 수와 고른 번호는 속성 `variation_count`와 `selected_variation_index`에 있다 |

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 매크로 | `Macro 1`, `Macro 2`, `Macro 3`, `Macro 4`, `Macro 5`, `Macro 6`, `Macro 7`, `Macro 8`, `Macro 9`, `Macro 10`, `Macro 11`, `Macro 12`, `Macro 13`, `Macro 14`, `Macro 15`, `Macro 16` | 0~127 (처음 0) | 체인 안의 파라미터에 이어서 한꺼번에 움직이는 노브다. 아무것도 잇지 않으면 돌려도 달라지지 않는다. 처음에는 여덟 개가 보인다 |
| 체인 고르기 | `Chain Selector` | 0~127 (처음 0) | 체인 선택 존에 이 값이 들어 있는 체인만 노트를 받는다. 새 체인의 존은 0 하나뿐이다. 그래서 0이면 모든 체인이 노트를 받는다 |
| 음역이나 벨로시티로 체인 나누기 | 없음 | - | 키 존과 벨로시티 존이다. 사용자가 장치 화면에서 정한다 |

## 헷갈리는 이름
- `Chain Selector`는 체인 번호가 아니라 존의 값이다. 존을 나누지 않은 랙에서 1로 바꾸면 노트가 나가지 않는다.
- `Chain Selector`는 처음에는 노트만 거른다. CC 같은 다른 MIDI는 모든 체인을 지나간다. 랙의 메뉴에서 Chain Selector Filters MIDI Ctrl을 켜면 모든 MIDI를 거른다.
- 체인의 "음량"이 없다. 한 체인의 소리를 줄이려면 그 체인에 `Velocity`를 넣어 벨로시티를 낮춘다. 악기가 벨로시티에 반응해야 들린다.
- 페이드 범위는 음량이 아니라 벨로시티를 줄인다.
- 매크로의 이름은 `Macro 1`이 아닐 수 있다. 사용자가 이름을 바꾸었거나 프리셋 랙이면 `get_device`로 이름을 먼저 본다 [미검증].
- 매크로에 이어진 파라미터는 손으로 바꿀 수 없다. 매크로를 쓴다.

## 절차
경로에 쓴 `"track": 0`은 예시다. `$0.path`는 같은 `batch`에서 첫 번째 항목이 돌려준 경로다.

한 옥타브 위를 겹치기
원래 노트와 12반음 위의 노트를 함께 낸다. 원래 노트의 체인에는 아무것도 바꾸지 않는 `Pitch`를 넣는다. 빈 체인이 노트를 그대로 내보내는지 확인하지 못했기 때문이다 [미검증].

```json
[
  {"tool": "insert_device", "params": {"name": "MIDI Effect Rack", "track": 0, "index": 0}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "Original"}},
  {"tool": "insert_device", "params": {"name": "Pitch", "chain": "$1.path"}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "Octave"}},
  {"tool": "insert_device", "params": {"name": "Pitch", "chain": "$3.path"}},
  {"tool": "set_device", "params": {"device": "$4.path", "params": {"Pitch": 12}}}
]
```

누른 코드와 아르페지오를 함께 내기
한 체인은 누른 노트를 그대로 내고, 다른 체인은 `Arpeggiator`로 펼친다.

```json
[
  {"tool": "insert_device", "params": {"name": "MIDI Effect Rack", "track": 0, "index": 0}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "Chord"}},
  {"tool": "insert_device", "params": {"name": "Pitch", "chain": "$1.path"}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "Arp"}},
  {"tool": "insert_device", "params": {"name": "Arpeggiator", "chain": "$3.path"}}
]
```

## 한계
- 매크로 매핑, 존, 배리에이션은 도구로 다룰 수 없다. 음역이나 벨로시티로 나눈 랙이 필요하면 사용자가 존을 정하거나, `browser_search`로 그런 프리셋을 찾아 싣는다.
- 두 체인이 같은 높이의 노트를 동시에 내면 악기에는 겹친 노트로 들어간다. 그때 소리가 어떻게 되는지는 확인하지 못했다 [미검증].
- 체인을 지우는 도구가 없다. 필요 없는 체인은 `set_chain`의 `mute`로 끄고, 지우는 것은 사용자에게 부탁한다.
- Max for Live의 MIDI 이펙트는 `insert_device`로 체인에 넣을 수 없다. 트랙에 `load_browser_item`으로 실은 뒤 `move_device`로 옮긴다 [미검증].
