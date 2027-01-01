# DS Clang

## 식별
- 키: `DS Clang`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 10개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.1.1 DS Clang, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 신호 흐름
카우벨과 클라베 소리를 내는 드럼 신스다. 카우벨 음 두 개와 화이트 노이즈를 섞고, `Clave`를 켜면 클라베의 반복을 더한다. `Filter`가 밝기를, `Pitch`와 `Decay`가 높이와 길이를 정하고 `Volume`으로 나간다. 처음 실으면 카우벨 음 둘이 74 %이고 `Noise`는 0 %, `Clave`는 꺼져 있다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 카우벨 음의 크기 | `1st Tone`, `2nd Tone` | 0~100 (0~100 %, 처음 74 %) | 카우벨을 이루는 두 음의 음량을 따로 정한다. 장치 화면의 이름은 Tone A와 Tone B다 |
| 밝기 | `Filter` | 0~100 (0~100 %, 처음 0 %) | 하이패스와 밴드패스 필터의 컷오프. 높일수록 고역이 늘어 밝아진다 |
| 노이즈의 양 | `Noise` | 0~100 (0~100 %, 처음 0 %) | 섞이는 화이트 노이즈의 양 |
| 클라베 반복 켜기 | `Clave` | Off/On (처음 Off) | 켜면 클라베 소리의 반복이 더해진다 |
| 클라베 반복의 양 | `ClaveRepeat` | 0~100 (0~100 %, 처음 36 %) | 클라베가 되풀이되는 양. `Clave`가 켜져 있어야 듣는다. 장치 화면의 이름은 Repeat이다 |
| 음정 | `Pitch` | 0~100 (0~100 %, 처음 29 %) | 악기 전체의 음높이. 높일수록 높다. 단위가 % 라서 음이름이나 Hz로 정할 수 없다 |
| 소리 길이 | `Decay` | 0~100 (0~100 %, 처음 11.5 %, raw 50이 25 %, 75가 56.2 %) | 높일수록 길게 울린다. raw 값과 표시가 다르므로 `text`로 쓴다 |
| 장치 출력 음량 | `Volume` | -70~6 (-inf dB~6 dB, 처음 -12 dB, raw -32가 -26 dB) | 악기 전체의 출력. raw 값과 표시가 다르므로 `db`로 쓴다 |

## 헷갈리는 이름
- `1st Tone`과 `2nd Tone`은 밝기가 아니라 음량이다. "밝게"는 `Filter`를 높인다.
- `Filter`는 로우패스가 아니다. 값을 높이면 저역이 줄고 밝아진다. "어둡게"는 `Filter`를 낮춘다. 0 %보다 더 어둡게 하려면 악기 뒤에 `Auto Filter`를 넣는다.
- `Clave`는 스위치이고 `ClaveRepeat`는 양이다. `Clave`가 꺼져 있으면 `ClaveRepeat`를 바꿔도 소리가 그대로다.
- 어택이 없다. 타격을 무디게 하는 파라미터는 이 장치에 없다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

카우벨
두 음을 고르게 두고 짧게 울린다.

```json
{"1st Tone": {"text": "80 %"}, "2nd Tone": {"text": "65 %"}, "Noise": {"text": "0 %"}, "Filter": {"text": "20 %"}, "Decay": {"text": "15 %"}, "Clave": {"item": "Off"}}
```

클라베 반복
클라베를 켜고 카우벨 음을 줄인다.

```json
{"Clave": {"item": "On"}, "ClaveRepeat": {"text": "50 %"}, "1st Tone": {"text": "20 %"}, "2nd Tone": {"text": "20 %"}, "Decay": {"text": "8 %"}, "Pitch": {"text": "50 %"}}
```

노이즈 타격
노이즈를 키우고 밝게 한다.

```json
{"Noise": {"text": "70 %"}, "1st Tone": {"text": "30 %"}, "2nd Tone": {"text": "30 %"}, "Filter": {"text": "60 %"}, "Decay": {"text": "10 %"}}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="DS Clang"`의 `browser` 값을 보고 `browser_search`로 `DS Clang`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 건반의 음높이가 소리의 음정을 바꾸는지는 매뉴얼에 없다 [미검증]. 음정은 `Pitch`로 바꾼다.
- 반복의 간격을 정하는 파라미터가 없다. 박자에 맞춘 반복은 노트를 더 넣어서 만든다.
- 장치 화면의 위쪽 절반을 누르면 소리를 미리 들을 수 있다. 사용자가 한다.
