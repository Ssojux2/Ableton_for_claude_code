# MIDI Monitor

## 식별
- 키: `MIDI Monitor`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 1개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.3.3 MIDI Monitor, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 장치가 실리는 것과 파라미터 목록은 Live 12.4.17에서 확인했다.
- 싣기: load_browser_item

## 쓰임새
- 쓰는 곳: 건반이나 앞의 MIDI 이펙트가 무엇을 보내는지 확인한다. 소리가 안 날 때 노트가 들어오는지 볼 때도 쓴다.
- 놓는 자리: 확인하려는 자리에 넣는다. 다른 MIDI 이펙트의 뒤에 두면 그 이펙트가 바꾼 결과가 보인다.
- 레벨: 해당 없음
- Dry/Wet: 없음

## 신호 흐름
들어온 MIDI를 화면에 보여 준다. 누른 노트를 건반 그림에 표시하고 근음, 코드, 벨로시티를 함께 적는다. 흐름 화면에는 노트와 피치 벤드, 애프터터치 같은 메시지가 들어온 차례로 쌓인다. MPE 화면에는 음마다의 벨로시티, 슬라이드, 압력, 피치가 나온다. 소리나 노트를 바꾸지 않는 것으로 본다 [미검증].

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 들어온 노트와 코드 보기 | 없음 | - | 사용자가 장치 화면에서 본다. 건반 그림에 노트, 근음, 코드, 벨로시티가 나온다 |
| 들어온 메시지의 흐름 보기 | 없음 | - | 사용자가 장치 화면에서 본다. Freeze 버튼으로 멈추고 Clear 버튼으로 비운다 |
| MPE 값 보기 | 없음 | - | 사용자가 장치 화면의 MPE 화면에서 본다 |

## 헷갈리는 이름
- 파라미터가 `Device On`뿐이다. `set_device`로 바꿀 것이 없다.
- CC를 만들거나 바꾸는 장치가 아니다. CC를 내보내려면 `CC Control`을 쓴다.

## 레시피
레시피가 없다.

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="MIDI Monitor"`의 `browser` 값을 보고 `browser_search`로 `MIDI Monitor`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 화면에 나온 내용을 도구로 읽을 수 없다. 클립의 노트는 `get_notes`로 읽고, 연주로 들어오는 MIDI는 사용자에게 화면을 물어본다.
