# DS Snare

## 식별
- 키: `DS Snare`
- 종류: m4l
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 7개)
- 출처: Ableton Live 12 Reference Manual, "Max for Live Devices" 34.1.7 DS Snare, https://www.ableton.com/en/live-manual/12/max-for-live-devices/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.
- 싣기: load_browser_item

## 신호 흐름
스네어 소리를 내는 드럼 신스다. 음이 있는 오실레이터와 노이즈를 섞는다. `Color`가 음이 있는 쪽의 음색을, `Tone`이 노이즈가 드러나는 정도를 정한다. 노이즈는 `Filter`에서 고른 필터를 지난다. `Tune`과 `Decay`가 높이와 길이를 정하고 `Volume`으로 나간다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 몸통의 음색 | `Color` | 0~100 (단위 없음, 처음 81) | 음이 있는 쪽의 음색. 어느 쪽이 밝은지는 매뉴얼에 없다 [미검증] |
| 노이즈가 드러나는 정도 | `Tone` | 0~100 (단위 없음, 처음 51) | 높일수록 노이즈가 앞으로 나온다. 스네어 줄의 소리에 해당한다 |
| 노이즈 필터 종류 | `Filter` | LP, HP, BP (처음 HP) | 노이즈에 거는 필터. LP는 고역을, HP는 저역을 깎고, BP는 가운데만 남긴다 |
| 음정 | `Tune` | 0~100 (0~100 %, 처음 41 %) | 악기 전체의 높이. 높일수록 높다 |
| 소리 길이 | `Decay` | 0~100 (0~100 %, 처음 25 %) | 높일수록 길게 울린다 |
| 장치 출력 음량 | `Volume` | -70~12 (-inf dB~12 dB, 처음 -6 dB, raw -29가 -23 dB) | 악기 전체의 출력. raw 값과 표시가 다르므로 `db`로 쓴다 |

## 헷갈리는 이름
- `Tone`은 밝기가 아니라 노이즈의 정도다. 몸통의 음색은 `Color`다.
- `Filter`는 컷오프가 아니라 종류다. 이 장치에는 필터 컷오프 파라미터가 없다. DS Clang의 `Filter`는 컷오프다.
- 음정의 이름이 `Tune`이다. DS Clap도 `Tune`이고 나머지 DS 악기는 `Pitch`다.
- 어택이 없다. "더 날카롭게"는 `Filter`를 HP로 두고 `Tone`을 높이는 것부터 한다.

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 확인하지 않았다 [미검증].

어쿠스틱 쪽 스네어
몸통과 노이즈를 고르게 둔다.

```json
{"Color": 60, "Tone": 50, "Filter": {"item": "BP"}, "Tune": {"text": "40 %"}, "Decay": {"text": "30 %"}}
```

짧은 전자 스네어
노이즈를 밝게 하고 짧게 끊는다.

```json
{"Tone": 75, "Filter": {"item": "HP"}, "Tune": {"text": "50 %"}, "Decay": {"text": "15 %"}}
```

어두운 스네어
노이즈의 고역을 깎고 낮춘다.

```json
{"Tone": 40, "Filter": {"item": "LP"}, "Tune": {"text": "25 %"}, "Decay": {"text": "30 %"}}
```

## 한계
- `insert_device`로 실리지 않는다. `device_catalog device="DS Snare"`의 `browser` 값을 보고 `browser_search`로 `DS Snare`을 찾아 `load_browser_item`으로 싣는다. 싣는 것이 undo 한 단계를 따로 만든다.
- 건반의 음높이가 소리의 음정을 바꾸는지는 매뉴얼에 없다 [미검증]. 음정은 `Tune`로 바꾼다.
- 게이트 리버브 같은 울림은 장치 안에 없다. 악기 뒤에 `Reverb`와 `Gate`를 넣는다.
- 장치 화면의 위쪽 절반을 누르면 소리를 미리 들을 수 있다. 사용자가 한다.
