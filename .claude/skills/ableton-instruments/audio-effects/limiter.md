# Limiter

## 식별
- 키: `Limiter`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 13개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.24 Limiter, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 소리가 정한 크기를 넘지 못하게 막는다. 비율이 끝없이 큰 컴프레서와 같다. 전체 음량을 올리는 데도 쓴다.
- 놓는 자리: Main의 맨 끝에 둔다. 뒤에 다른 장치를 두지 않고, Main 볼륨은 0 dB보다 높이지 않는다.
- 레벨: `Input Gain`으로 밀어 넣은 만큼 커진다. 나가는 최대 크기는 `Ceiling`이 정한다. `Maximize On`을 켜면 `Threshold`와 `Output`이 정한다.
- Dry/Wet: 없음

## 신호 흐름
들어온 소리를 `Input Gain`으로 키우거나 줄이고, `Ceiling`을 넘는 피크를 눌러 내보낸다. `Lookahead`만큼 미리 보고, `Release`의 빠르기로 되돌아온다. `Routing`이 M/S면 미드와 사이드로 나누어 누른 뒤 다시 좌우로 합친다. `Maximize On`을 켜면 `Ceiling` 대신 `Threshold`를 쓴다. `Threshold`를 내린 만큼 소리가 커지고, 나가는 크기는 `Output`이 정한다. 처음 실으면 `Ceiling`이 -0.3 dB라서 피크가 그보다 작으면 아무 일도 없다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 들어가는 크기 | `Input Gain` | 0~1 (-24~24 dB, 처음 0 dB, raw 0.25가 -12 dB, 0.75가 12 dB) | 누르기 전에 키우거나 줄인다. 올릴수록 크고 많이 눌린다. `Maximize On`을 켜면 화면의 이 자리가 Output으로 바뀐다 |
| 최대 크기 | `Ceiling` | 0~1 (-24~0 dB, 처음 -0.3 dB, raw 0.25가 -10 dB, 0.5가 -6 dB, 0.75가 -2.7 dB) | 나가는 소리가 넘지 못하는 크기. 이보다 큰 피크가 없으면 누르지 않는다 |
| 음량 키우기 방식 | `Maximize On` | Off/On (처음 Off) | 켜면 `Ceiling`이 `Threshold`로, `Input Gain`이 `Output`으로 바뀐다. `Threshold`를 내리면 그만큼 커진다. 장치 화면의 이름은 Maximize다 |
| 누르기 시작하는 크기 | `Threshold` | 0~1 (-24~0 dB, 처음 -0.3 dB, raw 0.25가 -10 dB, 0.5가 -6 dB, 0.75가 -2.7 dB) | `Maximize On`이 켜졌을 때 쓴다. 꺼져 있으면 듣지 않는 것으로 본다 [미검증] |
| 내보낼 크기 | `Output` | 0~1 (-24~0 dB, 처음 0 dB, raw 0.25가 -18 dB, 0.5가 -12 dB) | `Maximize On`이 켜졌을 때 나가는 크기의 목표. 꺼져 있으면 듣지 않는 것으로 본다 [미검증] |
| 되돌아오는 빠르기 | `Release` | 0~1 (0.01 ms~3 s, 처음 100 ms, raw 0.5가 5.48 ms, 0.75가 128 ms) | 피크가 지나간 뒤 되돌아오는 시간. 짧으면 크고 힘 있게 들린다. 길면 매끄럽지만 음량의 오르내림이 줄어든다 |
| 릴리스 자동 | `Auto` | Off/On (처음 Off) | 켜면 소리에 맞춰 릴리스가 저절로 정해진다. 그동안 `Release`는 듣지 않는다 |
| 미리 보기 | `Lookahead` | 1.5 ms, 3 ms, 6 ms (처음 1.5 ms) | 짧으면 더 크게 만들 수 있지만 저역이 찌그러지기 쉽다. 길면 빠른 피크를 잘 잡는다. 길수록 지연이 늘어난다 |
| 천장에서의 방식 | `Mode` | Standard, Soft Clip, True Peak (처음 Standard) | Soft Clip은 천장 근처를 부드럽게 찌그러뜨린다. True Peak는 샘플 사이에서 생기는 피크까지 막는다 |
| 나누어 누르는 기준 | `Routing` | L/R, M/S (처음 L/R) | L/R은 왼쪽과 오른쪽, M/S는 미드와 사이드로 누른다. M/S는 좌우 이미지를 덜 흐트러뜨리지만 지연이 더 길다 |
| 두 채널을 묶는 정도 | `Link`, `M/S Link` | 0~1 (0~100 %, 처음 `Link` 100 %, `M/S Link` 0 %) | 100 %면 한쪽이 눌릴 때 다른 쪽도 똑같이 눌린다. 0 %면 따로 눌려서 이미지가 흔들릴 수 있다. 화면에는 Link 하나다. `Routing`이 L/R이면 `Link`, M/S면 `M/S Link`가 듣는 것으로 본다 [미검증] |
| 게인 리덕션 보기 | 없음 | - | 얼마나 눌리는지는 장치 화면의 미터로 본다 |

## 헷갈리는 이름
- `Maximize On`에 따라 쓰는 이름이 다르다. 꺼져 있으면 `Input Gain`과 `Ceiling`, 켜져 있으면 `Threshold`와 `Output`이다. 쓰기 전에 `get_device`로 `Maximize On`을 읽는다.
- "더 크게"는 `Maximize On`이 꺼져 있으면 `Input Gain`을 올린다. `Ceiling`을 올리는 것이 아니다.
- `Threshold`는 Compressor와 다르다. 내리면 소리가 작아지지 않고 커진다.
- `Output`의 처음 값은 0 dB다. `Maximize On`을 켤 때는 `Output`도 -0.3 dB나 -1 dB로 함께 쓴다.
- `Ceiling`, `Threshold`, `Output`의 raw 값은 dB가 아니다. `{"db": -1}`로 쓴다.
- `Lookahead`는 가운데 a가 소문자다. Compressor와 Gate에서는 `LookAhead`이고 고를 수 있는 값도 다르다.

## 레시피
Main 안전장치
믹스하는 동안 넘치는 피크만 막는다.

```json
{"Maximize On": {"item": "Off"}, "Input Gain": {"db": 0}, "Ceiling": {"db": -1}, "Auto": {"item": "On"}, "Lookahead": {"item": "3 ms"}}
```

음량 올리기
4 dB를 밀어 넣고 샘플 사이의 피크까지 막는다. 게인 리덕션이 너무 크면 `Input Gain`을 내린다.

```json
{"Maximize On": {"item": "Off"}, "Input Gain": {"db": 4}, "Ceiling": {"db": -1}, "Mode": {"item": "True Peak"}, "Auto": {"item": "On"}, "Lookahead": {"item": "3 ms"}}
```

Maximize로 올리기
`Threshold`를 내린 만큼 커지고 `Output`에서 멈춘다.

```json
{"Maximize On": {"item": "On"}, "Threshold": {"db": -5}, "Output": {"db": -1}, "Release": {"text": "100 ms"}}
```

## 한계
- 게인 리덕션을 읽을 수 없다. 사용자에게 미터를 물어본다. `get_meters`는 트랙 음량만 알려 준다.
- 라우드니스를 재는 기능이 없다. 목표 LUFS가 있으면 사용자가 다른 미터로 확인한다.
- `Lookahead`와 `Routing`은 지연을 늘린다. 연주를 녹음하는 동안은 짧은 `Lookahead`와 L/R을 쓴다.
