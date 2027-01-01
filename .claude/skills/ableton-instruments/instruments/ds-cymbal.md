# DS Cymbal

## 식별
- 키: `DS Cymbal`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 5개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.1.3 DS Cymbal, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. Live에서 소리로 확인한 줄은 없다.
- 싣기: load_browser_item

## 신호 흐름
심벌 소리를 내는 드럼 신스다. 사인파와 펄스파에 하이패스 필터를 거친 노이즈를 섞는다. `Tone`이 그 하이패스 필터를, `Pitch`가 높이를, `Decay`가 길이를 정하고 `Volume`으로 나간다. 얇은 라이드부터 무거운 크래시까지 이 네 값으로 만든다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 밝기 | `Tone` | 0~100 (단위 없음, 처음 30) | 하이패스 필터의 컷오프. 높일수록 저역이 빠지고 밝아진다 |
| 음정 | `Pitch` | 0~100 (0~100 %, 처음 33 %) | 심벌의 높이. 높일수록 높다 |
| 소리 길이 | `Decay` | 0~100 (0~100 %, 처음 35 %) | 높일수록 길게 울린다 |
| 장치 출력 음량 | `Volume` | -70~6 (-inf dB~6 dB, 처음 -6 dB, raw -32가 -26 dB) | 악기 전체의 출력. raw 값과 표시가 다르므로 `db`로 쓴다 |

## 헷갈리는 이름
- `Tone`은 하이패스의 컷오프다. 로우패스인 DS FM의 `Tone`과 달리, 높이면 저역이 깎인다. 둘 다 높이면 밝게 들린다.
- 라이드와 크래시를 고르는 스위치가 없다. `Decay`와 `Tone`, `Pitch`로 나눈다.
- 노이즈와 음의 비율을 따로 정하는 파라미터가 없다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

얇은 라이드
높고 밝게, 조금 짧게 둔다.

```json
{"Tone": 65, "Pitch": {"text": "55 %"}, "Decay": {"text": "35 %"}}
```

무거운 크래시
낮은 쪽을 남기고 길게 울린다.

```json
{"Tone": 20, "Pitch": {"text": "25 %"}, "Decay": {"text": "80 %"}, "Volume": {"db": -9}}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="DS Cymbal"`의 `browser` 값을 보고 `browser_search`로 `DS Cymbal`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 건반의 음높이가 소리의 음정을 바꾸는지는 매뉴얼에 없다 [미검증]. 음정은 `Pitch`로 바꾼다.
- 울리던 심벌을 손으로 잡아 끊는 기능은 매뉴얼에 없다. 짧게 끊는 소리는 `Decay`를 낮춰서 만든다.
- 장치 화면의 위쪽 절반을 누르면 소리를 미리 들을 수 있다. 사용자가 한다.
