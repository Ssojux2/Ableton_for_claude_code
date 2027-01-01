# External Audio Effect

## 식별
- 키: `ProxyAudioEffectDevice`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 4개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.18 External Audio Effect, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. `insert_device`로 실리는 것과 파라미터 목록만 Live 12.4.17에서 확인했다. 하드웨어를 이어서 확인한 줄은 없다.

## 쓰임새
- 쓰는 곳: 컴프레서나 리버브 같은 외장 하드웨어를 Live의 이펙트처럼 쓴다. 트랙의 소리를 오디오 인터페이스로 내보내고, 처리된 소리를 다시 받는다.
- 놓는 자리: 외장 장비를 걸 자리에 넣는다. 오디오 트랙, 리턴, 마스터에 넣는다. MIDI 트랙에서는 악기 뒤에 넣는다.
- 레벨: 나가는 양과 들어오는 양을 `Output Gain`과 `Input Gain`으로 따로 맞춘다. 둘 다 크면 찌그러질 수 있다.
- Dry/Wet: `Dry/Wet`. 리턴 트랙에서는 100 %로 둔다.

## 구조
이 장치는 소리를 만들거나 바꾸지 않는다. 들어온 소리를 Audio To에서 고른 출력으로 내보내고, Audio From에서 고른 입력으로 돌아온 소리를 받는다. 돌아온 소리는 `Dry/Wet`에서 원음과 섞인다. 외장 장비 때문에 늦어진 시간은 Live가 스스로 알지 못한다. 사용자가 Hardware Latency로 맞춘다.

실으면 장치 이름이 `Ext. Audio Effect`로 나온다. `get_device`에는 아래 표의 파라미터만 나온다. 체인은 없다. Audio To, Audio From, Invert, Hardware Latency는 파라미터 목록에 없다. 다른 속성으로 보이는지는 확인하지 못했다 [미검증].

## 도구로 하는 일
| 하려는 일 | 도구 | 비고 |
|---|---|---|
| 장치 넣기 | `insert_device` | `name`은 `External Audio Effect`다. `Ext. Audio Effect`가 아니다 |
| 나가는 양, 들어오는 양, 섞는 양 | `set_device` | `Output Gain`, `Input Gain`, `Dry/Wet` |
| 장치 이름 바꾸기 | `set_device` | `name`에 장비 이름을 준다 |
| 돌아온 소리의 크기 보기 | `get_meters` | 재생 중에 잰다. 이 장치만이 아니라 트랙 전체의 출력이다 |
| 입출력 고르기 | 없음 | 사용자가 장치 화면의 Audio To와 Audio From에서 고른다. 목록에 없으면 Live의 Audio 설정에서 입출력 채널을 켠다 |
| 위상 뒤집기 | 없음 | 사용자가 장치 화면의 Invert 버튼을 누른다 |
| 지연 맞추기 | 없음 | 사용자가 장치 화면의 Hardware Latency를 움직인다 |

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 외장 장비에서 돌아온 소리만, 0 %는 원음만 나간다 |
| 내보내는 양 | `Output Gain` | 0~1 (-inf dB~24 dB, 처음 0 dB, raw 0.5가 4 dB) | 외장 장비로 나가는 소리의 크기. 장치 화면에서는 Audio To 옆의 Gain이다. 이름으로 이었다 [미검증] |
| 받는 양 | `Input Gain` | 0~1 (-inf dB~24 dB, 처음 0 dB, raw 0.5가 4 dB) | 외장 장비에서 돌아온 소리의 크기. 장치 화면에서는 Audio From 옆의 Gain이다. 이름으로 이었다 [미검증] |
| 내보낼 출력과 받을 입력 | 없음 | - | 장치 화면의 Audio To와 Audio From이다. 사용자가 고른다 |
| 피크 표시 | 없음 | - | 두 고르기 칸 아래에 가장 컸던 크기가 나온다. 누르면 지워진다 |
| 돌아온 소리의 위상 뒤집기 | 없음 | - | 장치 화면의 Invert 버튼이다 |
| 지연 보정 | 없음 | - | 장치 화면의 Hardware Latency다. 단위는 밀리초와 샘플 가운데 고른다. 디지털 연결은 샘플, 아날로그 연결은 밀리초가 맞다 |

## 헷갈리는 이름
- `Output Gain`은 트랙의 출력 음량이 아니다. 외장 장비로 보내는 양이다. 올리면 장비에 더 세게 들어가서 음색까지 달라질 수 있다.
- "이펙트 소리 키워줘"는 `Input Gain`이다. 트랙 음량은 `set_track`으로 바꾼다.
- "외장 컴프를 더 세게 걸어줘"는 `Output Gain`을 올리고 `Input Gain`을 내린다. 장비의 노브는 도구로 돌릴 수 없다.
- `Dry/Wet`을 중간에 두면 원음과 돌아온 소리가 겹친다. Hardware Latency가 맞지 않으면 음색이 얇아지거나 소리가 두 번 들릴 수 있다 [미검증].
- `External Instrument`는 다른 장치다. MIDI를 내보내고 오디오를 받는다.

## 절차
경로에 쓴 `"track": 0`은 예시다. `$0.path`는 같은 `batch`에서 첫 번째 항목이 돌려준 경로다. 입출력은 `batch` 뒤에 사용자가 장치 화면에서 고른다.

트랙에 인서트로 걸기
처음에는 나가는 양과 들어오는 양을 낮게 두고, 사용자가 피크 표시를 보며 올린다.

```json
[
  {"tool": "insert_device", "params": {"name": "External Audio Effect", "track": 0}},
  {"tool": "set_device", "params": {"device": "$0.path", "params": {"Output Gain": {"db": -6}, "Input Gain": {"db": -6}, "Dry/Wet": {"norm": 1.0}}}}
]
```

외장 리버브를 리턴에 두기
트랙마다 센드로 보낸다. 리턴에서는 원음이 섞이지 않게 `Dry/Wet`을 100 %로 둔다.

```json
[
  {"tool": "create_track", "params": {"kind": "return", "name": "HW Reverb"}},
  {"tool": "insert_device", "params": {"name": "External Audio Effect", "track": "$0.path"}},
  {"tool": "set_device", "params": {"device": "$1.path", "params": {"Dry/Wet": {"norm": 1.0}}}}
]
```

## 한계
- 입출력을 고르지 않으면 외장 장비로 소리가 가지 않는다. 장치를 실은 뒤에 어느 출력과 입력을 고를지 사용자에게 묻고 부탁한다.
- `set_track_routing`은 트랙의 라우팅이다. 이 장치의 Audio To와 Audio From을 바꾸지 않는다.
- Live의 Options 메뉴에서 Delay Compensation이 꺼져 있으면 Hardware Latency를 쓸 수 없다.
- 외장 장비의 값을 읽거나 바꿀 수 없다.
