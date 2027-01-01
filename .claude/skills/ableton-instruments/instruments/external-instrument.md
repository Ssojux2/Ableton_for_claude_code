# External Instrument

## 식별
- 키: `ProxyInstrumentDevice`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 2개)
- 출처: Ableton Live 12 Reference Manual, "Live Instrument Reference" 32.6 External Instrument, https://www.ableton.com/en/live-manual/12/live-instrument-reference/
- 확인한 날: 2027-01-01. 장치가 실리는 것, 파라미터 목록, MIDI To와 Audio From이 LOM에 없는 것, `## 절차`의 두 `batch`는 Live 12.4.17에서 확인했다. 하드웨어를 이어서 확인한 줄은 없다.

## 쓰임새
- 쓰는 곳: 하드웨어 신스를 Live의 악기처럼 쓴다. MIDI를 내보내고 그 소리를 같은 트랙으로 받는다. 다른 트랙에 있는 멀티팀브럴 플러그인의 한 채널을 치는 데도 쓴다.
- 놓는 자리: MIDI 트랙의 악기 자리에 넣는다. 앞에는 MIDI 이펙트를, 뒤에는 오디오 이펙트를 둔다.
- 레벨: 받는 소리의 크기를 `Input Gain`으로 맞춘다. 크면 찌그러질 수 있다.
- Dry/Wet: 없음

## 구조
이 장치는 소리를 만들지 않는다. 트랙의 노트를 MIDI To에서 고른 곳으로 보내고, Audio From에서 고른 입력의 소리를 받아 트랙으로 내보낸다. MIDI To의 첫 칸은 MIDI 포트나 멀티팀브럴 플러그인이 있는 트랙이다. 둘째 칸은 MIDI 채널이다. 하드웨어를 쓰면 Audio From에는 오디오 인터페이스의 입력이 나온다. 플러그인을 쓰면 플러그인의 보조 출력이 나온다. 플러그인의 메인 출력은 그 플러그인이 있는 트랙에서 들린다.

실으면 장치 이름이 `Ext. Instrument`로 나온다. `get_device`에는 `Device On`과 `Input Gain`만 나온다. MIDI To와 Audio From에 해당하는 속성은 LOM에 없다. 체인도 없다.

## 도구로 하는 일
| 하려는 일 | 도구 | 비고 |
|---|---|---|
| 장치 넣기 | `insert_device` | `name`은 `External Instrument`다. `Ext. Instrument`가 아니다. 악기가 이미 있는 트랙에는 넣을 수 없다 |
| 받는 소리의 크기 | `set_device` | `Input Gain` |
| 노트 쓰기 | `create_session_clip`, `add_notes` | 다른 악기의 트랙과 같다 |
| MIDI 포트, 채널, 오디오 입력 고르기 | 없음 | 사용자가 장치 화면의 MIDI To와 Audio From에서 고른다. 포트가 없으면 Live의 Tempo & MIDI 설정에서 그 포트의 Track 출력을 켠다 [미검증] |
| 지연 맞추기 | 없음 | 사용자가 장치 화면의 Hardware Latency를 움직인다 |
| 이 장치 없이 MIDI 내보내기 | `get_track_routing`, `set_track_routing` | 악기가 없는 MIDI 트랙의 `output_type`과 `output_channel`을 고른다. 이름은 `get_track_routing`에 나온 것을 쓴다. 외부 포트로 내보내는 것은 확인하지 못했다 [미검증] |
| 이 장치 없이 소리 받기 | `create_track`, `get_track_routing`, `set_track_routing` | 오디오 트랙의 `input_type`, `input_channel`, `monitor`를 고른다. 이름은 컴퓨터마다 다르므로 `get_track_routing`의 목록에서 고른다 |

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 받는 양 | `Input Gain` | 0~1 (-inf dB~24 dB, 처음 0 dB, raw 0.5가 4 dB) | 외장 악기에서 돌아온 소리의 크기. 장치 화면의 이름은 Gain이다 |
| MIDI를 보낼 곳 | 없음 | - | 장치 화면의 MIDI To다. 포트나 플러그인 트랙, 그리고 채널을 사용자가 고른다 |
| 소리를 받을 곳 | 없음 | - | 장치 화면의 Audio From이다. 사용자가 고른다 |
| 지연 보정 | 없음 | - | 장치 화면의 Hardware Latency다. 단위는 밀리초와 샘플 가운데 고른다. 디지털 연결은 샘플, 아날로그 연결은 밀리초가 맞다 |
| 외장 악기의 음색 | 없음 | - | 컷오프나 엔벨로프 같은 파라미터는 이 장치에 없다. 악기에서 바꾸거나 MIDI 메시지를 보낸다 |

## 헷갈리는 이름
- `Input Gain`은 악기로 들어가는 MIDI의 세기가 아니다. 돌아온 오디오의 크기다. 세게 치게 하려면 노트의 벨로시티를 올린다.
- 외장 악기의 음량, 컷오프, 프리셋은 이 장치로 바꿀 수 없다. CC나 Program Change를 보내려면 MIDI 이펙트 `CC Control`이나 이 프로젝트의 `Claude MIDI`를 쓴다. 이 장치 앞에 둔 `Claude MIDI`의 메시지가 MIDI To로 나가는지는 확인하지 못했다 [미검증].
- 트랙의 출력 라우팅과 장치의 MIDI To는 다르다. 이 장치가 있는 트랙의 출력은 오디오다. `set_track_routing`으로 바꾸어도 MIDI가 나가는 곳은 그대로다 [미검증].
- `External Audio Effect`는 다른 장치다. 오디오를 내보내고 오디오를 받는다.

## 절차
경로에 쓴 번호는 예시다. `$0.path`는 같은 `batch`에서 첫 번째 항목이 돌려준 경로다.

외장 신스 트랙 만들기
트랙과 장치를 만들고 받는 양을 낮게 둔다. 그다음 사용자에게 MIDI To와 Audio From을 골라 달라고 한다. 사용자가 고른 뒤에 노트를 넣고 재생한다.

```json
[
  {"tool": "create_track", "params": {"kind": "midi", "name": "HW Synth"}},
  {"tool": "insert_device", "params": {"name": "External Instrument", "track": "$0.path"}},
  {"tool": "set_device", "params": {"device": "$1.path", "params": {"Input Gain": {"db": -6}}}}
]
```

소리만 받는 오디오 트랙 만들기
이 장치를 쓰지 않는 방법이다. MIDI는 악기가 없는 MIDI 트랙에서 내보내고, 소리는 이 트랙으로 받는다. 고를 수 있는 입력의 이름은 오디오 장치 설정에 따라 다르다. 그래서 `batch`에서는 트랙을 만들고 목록을 읽기만 한다. 그다음 `set_track_routing`의 `input_type`과 `input_channel`에 목록에 나온 이름을 주고 `monitor`는 `in`으로 한다. 목록에 오디오 인터페이스의 입력이 없으면 사용자가 Live의 Audio 설정에서 입력을 켠다. 마이크가 이어진 입력이면 소리가 스피커로 바로 나오므로 먼저 사용자에게 알린다. 하드웨어로 확인하지 못했다 [미검증].

```json
[
  {"tool": "create_track", "params": {"kind": "audio", "name": "HW Synth In"}},
  {"tool": "get_track_routing", "params": {"track": "$0.path"}}
]
```

## 한계
- 장치를 실은 것만으로는 소리가 나지 않는다. MIDI To와 Audio From을 사용자가 골라야 한다. 골랐는지는 도구로 읽을 수 없으므로 사용자에게 묻는다.
- Delay Compensation이 꺼져 있거나 Live 안의 플러그인을 고르면 Hardware Latency를 쓸 수 없다.
- 외장 악기의 지금 값을 읽을 수 없다.
- 악기는 트랙마다 하나다. 악기가 있는 트랙에 `insert_device`로 넣으면 Live가 거부한다. 새 트랙을 쓴다.
