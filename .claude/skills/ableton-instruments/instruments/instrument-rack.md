# Instrument Rack

## 식별
- 키: `InstrumentGroupDevice`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 18개)
- 출처: Ableton Live 12 Reference Manual, "Instrument, Drum and Effect Racks" 26.1, 26.3, 26.5, 26.6, 26.8, 26.9, https://www.ableton.com/en/live-manual/12/instrument-drum-and-effect-racks/
- 확인한 날: 2027-01-01. `## 절차`의 `batch`가 받아들여지고 값과 체인이 맞게 읽히는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 악기 여러 개를 겹쳐 하나처럼 친다. 악기와 그 앞뒤의 이펙트를 한 덩어리로 묶는 데도 쓴다. 프리셋 가운데 `.adg`로 끝나는 악기는 대개 이 랙으로 실린다.
- 놓는 자리: MIDI 트랙의 악기 자리에 넣는다. 오디오 트랙에는 넣을 수 없다.
- 레벨: 체인의 출력이 더해지므로 겹칠수록 커진다. 체인마다 `set_chain`의 `volume_db`로 맞춘다.
- Dry/Wet: 없음

## 구조
랙에는 체인이 있고 체인마다 장치가 차례로 놓인다. 체인 안의 순서는 MIDI 이펙트, 악기, 오디오 이펙트다. 그 자리에 다른 랙을 넣을 수도 있다. 들어온 노트는 모든 체인에 똑같이 들어가고, 체인의 소리가 합쳐져 랙 밖으로 나간다. 체인 입구에는 존이 셋 있다. 노트는 키 존, 벨로시티 존, 체인 선택 존을 차례로 지난다. 새 체인의 키 존과 벨로시티 존은 모든 노트를 지나가게 하는 것으로 본다 [미검증]. 체인마다 음량, 팬, 뮤트, 솔로가 있다. 센드는 없다.

`insert_device`로 실은 랙에는 체인이 없다. 그래서 소리를 낼 악기도 없다. `insert_chain`으로 체인을 만들고 그 안에 악기를 넣는다. `get_device`에 랙의 경로를 주면 `chains`에 체인마다 `path`, `name`, `vol`, `mute`와 장치 이름 목록이 나온다. 체인의 첫 장치는 `<랙 경로> chains 0 devices 0`이다. 랙 안에 랙이 있으면 그 경로로 `get_device`를 한 번 더 부른다. `chain_guides`에는 앞의 네 체인에서 문서가 있는 장치의 경로와 문서 이름이 나온다. 소리를 바꿀 때는 그 문서를 읽고 그 경로에 `set_device`를 쓴다.

## 도구로 하는 일
| 하려는 일 | 도구 | 비고 |
|---|---|---|
| 빈 랙 넣기 | `insert_device` | `name`은 `Instrument Rack`이다. 악기가 없는 MIDI 트랙에 넣는다 |
| 프리셋 랙 싣기 | `browser_search`, `load_browser_item` | 악기가 있는 트랙에 실으면 있던 악기가 교체된다. 싣는 것이 undo 한 단계를 따로 만든다 |
| 체인 만들기 | `insert_chain` | `device`에 랙의 경로를 준다. `name`을 함께 주면 이름이 붙는다 |
| 체인에 장치 넣기 | `insert_device` | `track` 대신 `chain`에 체인의 경로를 준다. MIDI 이펙트, 악기, 오디오 이펙트의 순서로 넣는다. 악기는 체인마다 하나다 |
| 다른 트랙의 악기를 체인으로 옮기기 | `move_device` | `chain`과 `index`를 준다. 클립은 옮겨지지 않는다. 결과의 경로를 쓴다 [미검증] |
| 체인의 음량, 팬, 뮤트, 솔로, 이름 | `set_chain` | `volume_db`, `pan`, `mute`, `solo`, `name` |
| 체인의 팬과 솔로 읽기 | `lom_get` | `get_device`의 `chains`에는 팬과 솔로가 없다. 솔로는 체인 경로의 `solo`, 팬은 `<체인 경로> mixer_device panning`을 읽는다 [미검증] |
| 체인 안의 장치 만지기 | `get_device`, `set_device` | 경로는 `<랙 경로> chains 0 devices 0` 꼴이다 |
| 매크로 돌리기 | `set_device` | 이름은 `get_device`에 나온 것을 쓴다 |
| 매크로 자동화 | `set_automation` | `device`에 랙의 경로, `param`에 매크로의 이름을 준다 |
| 보이는 매크로 늘리고 줄이기 | `lom_call` | 랙 경로에 `add_macro`, `remove_macro`를 부른다 [미검증]. 지금 보이는 수는 속성 `visible_macro_count`다. `batch`에 넣을 수 없다 |
| 매크로에 파라미터 잇기 | 없음 | 사용자가 랙의 Map 버튼을 켜고 파라미터와 매크로를 차례로 고른다. 범위는 Mapping Browser의 Min과 Max로 정한다 |
| 키 존, 벨로시티 존, 체인 선택 존 | 없음 | 사용자가 체인 목록의 Key, Vel, Chain 버튼을 눌러 고친다 |
| 매크로 배리에이션, 무작위 | 없음 | 사용자가 랙의 배리에이션 목록과 Rand 버튼을 쓴다. 배리에이션의 수와 고른 번호는 속성 `variation_count`와 `selected_variation_index`에 있다 |
| 있던 장치를 랙으로 묶기, 체인을 트랙으로 꺼내기 | 없음 | 사용자가 Live에서 한다. 묶기는 장치를 고르고 Cmd+G다 |

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 매크로 | `Macro 1`, `Macro 2`, `Macro 3`, `Macro 4`, `Macro 5`, `Macro 6`, `Macro 7`, `Macro 8`, `Macro 9`, `Macro 10`, `Macro 11`, `Macro 12`, `Macro 13`, `Macro 14`, `Macro 15`, `Macro 16` | 0~127 (처음 0) | 체인 안의 파라미터에 이어서 한꺼번에 움직이는 노브다. 아무것도 잇지 않으면 돌려도 소리가 그대로다. 처음에는 여덟 개가 보인다 |
| 체인 고르기 | `Chain Selector` | 0~127 (처음 0) | 체인 선택 존에 이 값이 들어 있는 체인만 노트를 받는다. 새 체인의 존은 0 하나뿐이다. 그래서 0이면 모든 체인이 울린다. 존을 0, 1, 2처럼 나누면 이 값으로 소리를 바꿔 낀다 |
| 체인마다의 음량과 팬 | 없음 | - | 파라미터 목록에 없다. `set_chain`으로 쓴다 |
| 음역이나 벨로시티로 체인 나누기 | 없음 | - | 키 존과 벨로시티 존이다. 사용자가 장치 화면에서 정한다 |

## 헷갈리는 이름
- 프리셋 랙에서는 매크로의 이름이 `Macro 1`이 아닐 수 있다 [미검증]. 쓰기 전에 `get_device`로 이름을 본다.
- 매크로의 값은 0~127이고 단위가 없다. 64가 무엇을 얼마로 만드는지는 사용자가 정한 매핑 범위에 달려 있다. 매핑은 도구 결과에 나오지 않는다. 정확한 값이 필요하면 체인 안의 장치를 직접 읽는다.
- 매크로에 이어진 파라미터는 손으로 바꿀 수 없다. 매크로를 쓴다. `set_device`로 쓰면 어떻게 되는지는 확인하지 못했다 [미검증].
- `Chain Selector`는 체인 번호가 아니라 존의 값이다. 존을 나누지 않은 랙에서 1로 바꾸면 소리가 나지 않는다.
- "컷오프 낮춰줘"는 랙의 파라미터가 아니다. 체인 안의 악기를 찾아 그 악기의 문서에 나온 이름을 쓴다. 체인이 여럿이면 어느 소리를 바꿀지 정하고 쓴다.
- "이 악기 소리 줄여줘"는 둘로 나뉜다. 겹친 소리 가운데 하나면 `set_chain`, 전체면 `set_track`이다.

## 절차
경로에 쓴 번호는 예시다. `$0.path`는 같은 `batch`에서 첫 번째 항목이 돌려준 경로다.

두 악기 겹치기
새 트랙에 랙을 만들고 체인 둘에 악기를 하나씩 넣는다. 더해진 소리가 커지지 않게 체인 음량을 내린다.

```json
[
  {"tool": "create_track", "params": {"kind": "midi", "name": "Layer"}},
  {"tool": "insert_device", "params": {"name": "Instrument Rack", "track": "$0.path"}},
  {"tool": "insert_chain", "params": {"device": "$1.path", "name": "Body"}},
  {"tool": "insert_device", "params": {"name": "Wavetable", "chain": "$2.path"}},
  {"tool": "insert_chain", "params": {"device": "$1.path", "name": "Sub"}},
  {"tool": "insert_device", "params": {"name": "Operator", "chain": "$4.path"}},
  {"tool": "set_chain", "params": {"chain": "$2.path", "volume_db": -6}},
  {"tool": "set_chain", "params": {"chain": "$4.path", "volume_db": -9}}
]
```

이펙트까지 묶은 악기 하나 만들기
체인 하나에 MIDI 이펙트, 악기, 오디오 이펙트를 차례로 넣는다. 각 장치의 값은 그 장치의 문서를 읽고 쓴다.

```json
[
  {"tool": "create_track", "params": {"kind": "midi", "name": "Arp"}},
  {"tool": "insert_device", "params": {"name": "Instrument Rack", "track": "$0.path"}},
  {"tool": "insert_chain", "params": {"device": "$1.path", "name": "Arp"}},
  {"tool": "insert_device", "params": {"name": "Arpeggiator", "chain": "$2.path"}},
  {"tool": "insert_device", "params": {"name": "Operator", "chain": "$2.path"}},
  {"tool": "insert_device", "params": {"name": "Reverb", "chain": "$2.path"}}
]
```

## 한계
- 매크로 매핑, 존, 배리에이션은 도구로 다룰 수 없다. 건반을 둘로 나눈 악기나 매크로로 움직이는 악기가 필요하면 사용자가 정하거나, `browser_search`로 그런 프리셋을 찾아 싣는다.
- 악기는 트랙마다 하나다. 악기가 이미 있는 트랙에 빈 랙을 `insert_device`로 넣으면 거부될 것이다 [미검증]. 새 트랙에 랙을 만든다.
- 체인을 지우는 도구가 없다. 필요 없는 체인은 `set_chain`의 `mute`로 끄고, 지우는 것은 사용자에게 부탁한다.
- `insert_device`로 실리지 않는 장치(Max for Live 장치, `Drum Sampler`)는 체인에도 바로 넣을 수 없다.
- `chain_guides`는 앞의 네 체인까지만 본다. 그 뒤의 체인은 `get_device`로 하나씩 본다.
