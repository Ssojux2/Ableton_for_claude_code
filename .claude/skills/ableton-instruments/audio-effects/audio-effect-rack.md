# Audio Effect Rack

## 식별
- 키: `AudioEffectGroupDevice`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 18개)
- 출처: Ableton Live 12 Reference Manual, "Instrument, Drum and Effect Racks" 26.1, 26.3, 26.5, 26.6, 26.8, 26.9, https://www.ableton.com/en/live-manual/12/instrument-drum-and-effect-racks/
- 확인한 날: 2027-01-01. `## 절차`의 `batch`가 받아들여지고 값과 체인이 맞게 읽히는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 오디오 이펙트 여러 개를 하나로 묶거나, 같은 소리를 여러 갈래로 나눠 따로 처리한다.
- 놓는 자리: 오디오 트랙, 리턴, 마스터에 넣는다. MIDI 트랙에서는 악기 뒤에 넣는다.
- 레벨: 체인의 출력이 더해지므로 체인이 늘면 소리가 커진다. 체인 음량(`set_chain volume_db`)으로 맞춘다.
- Dry/Wet: 없음. 원음용 체인을 하나 두고 체인 음량의 비율로 섞는다.

## 구조
랙에는 체인이 있고 체인마다 오디오 이펙트가 차례로 놓인다. 랙에 들어온 소리는 모든 체인에 똑같이 들어간다. 체인은 저마다 처리하고, 그 출력이 합쳐져 랙 밖으로 나간다. 체인마다 음량, 팬, 뮤트, 솔로가 있다. 악기와 MIDI 이펙트는 넣을 수 없다. `insert_device`로 실은 랙에는 체인이 없다. 먼저 `insert_chain`으로 체인을 만든다.

`get_device`에 랙의 경로를 주면 `chains`가 나온다. 체인마다 `path`, `name`, `vol`, `mute`와 장치 이름 목록(`devices`)이 있다. 팬과 솔로는 여기에 나오지 않는다. 체인의 경로는 `<랙 경로> chains 0`이고, 그 안의 첫 장치는 `<랙 경로> chains 0 devices 0`이다. 문서가 있는 장치는 `chain_guides`에 경로와 문서 이름이 함께 나온다. 소리를 바꿀 때는 그 장치에 `set_device`를 쓴다. 매크로는 랙의 파라미터다. 매크로가 어느 장치의 무엇에 이어져 있는지는 결과에 나오지 않는다.

## 도구로 하는 일
| 하려는 일 | 도구 | 비고 |
|---|---|---|
| 빈 랙 넣기 | `insert_device` | `name`은 `Audio Effect Rack`이다 |
| 프리셋 랙 싣기 | `browser_search`, `load_browser_item` | 싣는 것이 undo 한 단계를 따로 만든다 |
| 체인 만들기 | `insert_chain` | `device`에 랙의 경로를 준다. `name`을 함께 주면 이름이 붙는다 |
| 체인에 이펙트 넣기 | `insert_device` | `track` 대신 `chain`에 체인의 경로를 준다 |
| 트랙의 장치를 체인으로 옮기기 | `move_device` | `chain`과 `index`를 준다. 옮기면 뒤에 있던 장치들의 경로가 바뀐다. 결과의 경로를 쓴다 |
| 체인의 음량, 팬, 뮤트, 솔로, 이름 | `set_chain` | `volume_db`, `pan`, `mute`, `solo`, `name` |
| 체인 안의 장치 만지기 | `get_device`, `set_device` | 경로는 `<랙 경로> chains 0 devices 0` 꼴이다 |
| 매크로 돌리기 | `set_device` | 이름은 `get_device`에 나온 것을 쓴다 |
| 보이는 매크로 늘리고 줄이기 | `lom_call` | 랙 경로에 `add_macro`, `remove_macro`를 부른다 [미검증]. 지금 보이는 수는 속성 `visible_macro_count`다. `batch`에 넣을 수 없다 |
| 체인 안의 장치 지우기 | `delete_device` | 사용자가 허락한 것만 지운다 |
| 매크로에 파라미터 잇기 | 없음 | 사용자가 랙의 Map 버튼을 켜고 파라미터와 매크로를 차례로 고른다. 범위는 Mapping Browser의 Min과 Max로 정한다 |
| 체인 선택 존과 페이드 범위 | 없음 | 사용자가 체인 목록의 Chain 버튼을 눌러 고친다 |
| 매크로 배리에이션, 무작위 | 없음 | 사용자가 랙의 배리에이션 목록과 Rand 버튼을 쓴다. 배리에이션의 수와 고른 번호는 속성 `variation_count`와 `selected_variation_index`에 있다 |
| 체인을 트랙으로 꺼내기, 여러 장치를 랙으로 묶기 | 없음 | 사용자가 Live에서 한다. 도구로는 빈 랙을 만들고 장치를 하나씩 옮긴다 |

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 매크로 | `Macro 1`, `Macro 2`, `Macro 3`, `Macro 4`, `Macro 5`, `Macro 6`, `Macro 7`, `Macro 8`, `Macro 9`, `Macro 10`, `Macro 11`, `Macro 12`, `Macro 13`, `Macro 14`, `Macro 15`, `Macro 16` | 0~127 (처음 0) | 체인 안의 파라미터에 이어서 한꺼번에 움직이는 노브다. 아무것도 잇지 않으면 돌려도 소리가 그대로다. 처음에는 여덟 개가 보인다 |
| 체인 고르기 | `Chain Selector` | 0~127 (처음 0) | 체인 선택 존에 이 값이 들어 있는 체인만 소리를 낸다. 새 체인의 존은 0 하나뿐이다. 그래서 0이면 모든 체인이 울린다 |
| 체인마다의 음량과 팬 | 없음 | - | 파라미터 목록에 없다. `set_chain`으로 쓴다 |

## 헷갈리는 이름
- 매크로의 이름은 `Macro 1`이 아닐 수 있다. 사용자가 이름을 바꾸었거나 프리셋 랙이면 다른 이름으로 나올 수 있다 [미검증]. 쓰기 전에 `get_device`로 이름을 본다.
- 매크로에 이어진 파라미터는 손으로 바꿀 수 없다. 그 파라미터를 움직이려면 매크로를 쓴다. `set_device`로 쓰면 어떻게 되는지는 확인하지 못했다 [미검증].
- `Chain Selector`는 체인 번호가 아니다. 존의 값이다. 존을 나누지 않은 랙에서 1로 바꾸면 소리가 나지 않는다.
- 체인의 뮤트와 `Device On`은 다르다. 체인을 뮤트하면 그 갈래만 조용하다. `Device On`을 끄면 랙 전체를 건너뛰고 원음이 지나간다.
- "원음과 섞는 양"을 바꾸는 파라미터가 없다. 원음용 체인과 이펙트 체인의 음량을 바꾼다.

## 절차
경로에 쓴 `"track": 0`은 예시다. `$0.path`는 같은 `batch`에서 첫 번째 항목이 돌려준 경로다.

병렬 압축
원음 체인과 세게 누른 체인을 만들어 섞는다. 원음 체인에는 아무것도 바꾸지 않는 `Utility`를 넣는다. 빈 체인이 원음을 그대로 내보내는지 확인하지 못했기 때문이다 [미검증].

```json
[
  {"tool": "insert_device", "params": {"name": "Audio Effect Rack", "track": 0}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "Dry"}},
  {"tool": "insert_device", "params": {"name": "Utility", "chain": "$1.path"}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "Comp"}},
  {"tool": "insert_device", "params": {"name": "Compressor", "chain": "$3.path"}},
  {"tool": "set_device", "params": {"device": "$4.path", "params": {"Threshold": {"db": -30}, "Ratio": {"text": "8.00 : 1"}}}},
  {"tool": "set_chain", "params": {"chain": "$3.path", "volume_db": -9}}
]
```

있던 이펙트를 체인으로 옮기기
트랙의 첫 장치를 새 랙의 체인에 넣는다. 랙은 트랙 끝에 생긴다. 옮기면 랙의 경로가 바뀌므로 이 항목을 마지막에 둔다.

```json
[
  {"tool": "insert_device", "params": {"name": "Audio Effect Rack", "track": 0}},
  {"tool": "insert_chain", "params": {"device": "$0.path", "name": "FX"}},
  {"tool": "move_device", "params": {"device": "live_set tracks 0 devices 0", "chain": "$1.path", "index": 0}}
]
```

## 한계
- 매크로 매핑, 체인 선택 존, 배리에이션은 도구로 다룰 수 없다. 매크로로 움직이는 랙이 필요하면 사용자가 잇거나, `browser_search`로 이어진 프리셋을 찾아 싣는다.
- 체인을 지우는 도구가 없다. 필요 없는 체인은 `set_chain mute=true`로 끄고, 지우는 것은 사용자에게 부탁한다.
- 음역이나 벨로시티로 체인을 나눌 수 없다. 이 랙에는 체인 선택 존만 있다.
- 체인에는 센드가 없다. 센드가 있는 것은 Drum Rack의 체인뿐이다.
