# Saturator

## 식별
- 키: `Saturator`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 19개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.34 Saturator, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 소리를 살짝 눌러 배음을 더한다. 따뜻하게, 두껍게, 거칠게 만든다. 피크를 잘라 음량을 확보할 때도 쓴다.
- 놓는 자리: 트랙이나 그룹에 직접 넣는다. 리턴에 두고 센드로 섞어도 된다.
- 레벨: `Drive`를 올리면 커진다. `Output`을 내려 맞춘다. `Output`은 0 dB 위로 못 올린다.
- Dry/Wet: `Dry/Wet`. 리턴 트랙에서는 100 %로 둔다.

## 신호 흐름
들어온 소리를 `Drive`만큼 키운다. `Color On`이 켜져 있으면 색 필터가 저역과 고른 대역을 올리거나 내린다. 그다음 `Type`에서 고른 곡선이 큰 부분을 눌러 찌그러뜨린다. 찌그러뜨린 뒤에는 같은 필터를 거꾸로 걸어 음색의 균형을 되돌린다. 그래서 색 필터는 밝기가 아니라 대역마다 찌그러지는 양을 바꾼다. `Post Clip Mode`를 쓰면 한 번 더 자른다. 끝으로 `Output`이 크기를 줄이고 `Dry/Wet`이 원음과 섞는다. 처음 실으면 `Drive`가 0 dB이고 Analog Clip이라 작은 소리는 거의 그대로 지난다. `Color On`은 처음부터 켜져 있지만 두 양이 0 %다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 찌그러뜨리는 양 | `Drive` | 0~1 (-36~36 dB, 처음 0 dB, raw 0.5가 0 dB) | 곡선에 들어가는 크기. 올릴수록 곡선의 휜 부분에 닿아 더 찌그러진다 |
| 곡선 종류 | `Type` | Analog Clip, Soft Sine, Bass Shaper, Medium Curve, Hard Curve, Sinoid Fold, Digital Clip, Waveshaper (처음 Analog Clip) | Analog Clip은 부드럽게 자른다. Soft Sine, Medium Curve, Hard Curve는 성격이 다른 포화 곡선이다. Bass Shaper는 세게 밀어도 저역의 배음이 매끈해서 808 킥과 베이스에 맞는다. Sinoid Fold는 커진 부분을 접어서 큰 소리일수록 음색이 크게 바뀐다. Digital Clip은 넘는 순간 바로 자른다. Waveshaper는 아래 `WS` 파라미터로 곡선을 직접 만든다. 장치 화면의 이름은 Curve Type이다 |
| Bass Shaper의 문턱 | `Threshold` | 0~1 (-50~0 dB, 처음 -50 dB) | 이보다 작은 소리는 그대로 두고 큰 소리부터 자른다. 낮으면 부드럽게, 높으면 딱딱하게 잘린다. `Type`이 Bass Shaper일 때만 듣는다 |
| 색 필터 켜기 | `Color On` | Off/On (처음 On) | 켜면 아래 네 파라미터가 듣는다. 곡선 앞에 EQ를 걸고 뒤에서 거꾸로 되돌린다. 장치 화면의 이름은 Color다 |
| 저역이 찌그러지는 양 | `Color Amt Low` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | 음수면 저역이 덜, 양수면 더 찌그러진다. 장치 화면의 이름은 Amt Lo다 |
| 고른 대역이 찌그러지는 양 | `Color Amt Hi` | 0~1 (-100~100 %, 처음 0 %, raw 0.5가 0 %) | `Color Freq`와 `Color Width`로 고른 대역이 덜 또는 더 찌그러진다 |
| 그 대역의 자리와 폭 | `Color Freq`, `Color Width` | 0~1 (30 Hz~18.5 kHz, 처음 1 kHz, raw 0.25가 149 Hz, 0.5가 745 Hz, 0.75가 3.71 kHz), 0~1 (0~100 %, 처음 30 %) | `Color Freq`는 중심 주파수, `Color Width`는 폭이다. `Color Amt Hi`에만 걸린다. 장치 화면의 이름은 Frequency와 Width다 |
| 뒤에서 한 번 더 자르기 | `Post Clip Mode` | No Clip, Soft Clip, Hard Clip (처음 No Clip) | Soft Clip은 Analog Clip 곡선으로 부드럽게, Hard Clip은 딱딱하게 자른다. 둘을 쓰면 나가는 소리가 `Output`에서 정한 크기를 넘지 않는다. 색 필터의 음수 값이 피크를 키울 때 쓴다 |
| 출력 음량 | `Output` | 0~1 (-36~0 dB, 처음 0 dB, raw 0.5가 -18 dB) | 나가는 크기를 줄인다. 키우지는 못한다 |
| 원음과 섞는 양 | `Dry/Wet` | 0~1 (0~100 %, 처음 100 %) | 100 %는 처리한 소리만, 0 %는 원음만 나간다 |
| 입력의 DC 빼기 | `Pre Dc Filter` | Off/On (처음 Off) | 켜면 한쪽으로 치우친 신호를 곡선 앞에서 바로잡는다. 장치 화면에서는 제목 줄 메뉴의 Pre-DC Filter다 |
| Waveshaper 전체의 양 | `WS Drive` | 0~1 (0~100 %, 처음 100 %) | 아래 `WS` 값들이 곡선을 얼마나 바꿀지. 0 %면 아무 영향이 없다. 장치 화면에서는 Waveshaper 영역의 Drive다 |
| Waveshaper의 휨 | `WS Curve` | 0~1 (0~100 %, 처음 5 %) | 주로 3차 배음을 더한다 |
| Waveshaper의 물결 깊이와 촘촘함 | `WS Depth`, `WS Period` | 0~1 (0~100 %, 처음 0 %) | `WS Depth`는 곡선에 겹친 사인파의 크기다. `WS Period`는 그 물결의 촘촘함이다. `WS Depth`가 0 %면 물결이 없어서 `WS Period`도 듣지 않는다 |
| Waveshaper의 직선 부분 | `WS Linearity` | 0~1 (0~100 %, 처음 50 %) | `WS Curve`, `WS Depth`와 함께 곡선의 곧은 부분을 바꾼다. 장치 화면의 이름은 Linear다. 어느 쪽으로 가야 곧아지는지는 확인하지 않았다 [미검증] |
| Waveshaper의 작은 소리 누르기 | `WS Damp` | 0~1 (0~100 %, 처음 0 %) | 아주 작은 신호를 0에 가깝게 눌러 매우 빠른 게이트처럼 듣는다 |
| Hi-Quality 모드 | 없음 | - | 높은 소리에서 생기는 디지털 잡음을 줄이고 CPU를 조금 더 쓴다. 사용자가 장치 제목 줄의 메뉴에서 켠다 |

## 헷갈리는 이름
- 드라이브가 둘이다. `Drive`는 모든 곡선에 쓰는 입력 크기다. `WS Drive`는 Waveshaper에만 듣는다. "드라이브 올려줘"는 `Drive`다.
- `WS`로 시작하는 여섯은 `Type`이 Waveshaper일 때만, `Threshold`는 Bass Shaper일 때만 듣는다. 다른 곡선에서 바꾸면 값은 들어가고 소리는 그대로다.
- `Threshold`는 컴프레서의 문턱이 아니다. 다른 곡선에는 문턱 파라미터가 없다.
- 전용 Soft Clip 스위치가 없다. `Post Clip Mode`의 Soft Clip이다.
- `Color Amt Low`와 `Color Amt Hi`는 EQ처럼 보이지만 음색의 균형을 바꾸는 것이 아니다. "저역은 깨끗하게"는 `Color Amt Low`를 음수로 둔다. "전체를 밝게"는 뒤에 EQ를 넣는다.
- `Output`을 올려도 더 커지지 않으면 이미 0 dB다. 뒤에 `Utility`를 넣는다.
- raw와 표시가 다르다. `Drive`의 숫자 0은 -36 dB다. `{"db": 6}`처럼 쓴다. `Color Amt Low`의 숫자 0은 -100 %다.
- `WS Curve`는 카탈로그의 default 값이 0 %이고 처음 실은 값은 5 %다. 처음 상태로 돌릴 때 `{"default": true}`를 쓰지 않고 0.05로 쓴다.

## 레시피
따뜻하게 살짝
부드러운 곡선을 얕게 밀고 나가는 크기를 맞춘다.

```json
{"Type": {"item": "Soft Sine"}, "Drive": {"db": 5}, "Output": {"db": -3}, "Dry/Wet": {"norm": 0.7}}
```

808 킥·베이스 두껍게
저역 전용 곡선을 세게 민다.

```json
{"Type": {"item": "Bass Shaper"}, "Threshold": {"db": -30}, "Drive": {"db": 12}, "Output": {"db": -9}, "Post Clip Mode": {"item": "Soft Clip"}}
```

드럼 피크 자르기
저역은 덜 찌그러뜨리고 피크만 부드럽게 자른다.

```json
{"Type": {"item": "Analog Clip"}, "Drive": {"db": 4}, "Color On": {"item": "On"}, "Color Amt Low": {"text": "-40 %"}, "Post Clip Mode": {"item": "Soft Clip"}, "Output": {"db": -1}}
```

금속성 신스
Waveshaper로 곡선에 물결을 겹친다.

```json
{"Type": {"item": "Waveshaper"}, "Drive": {"db": 6}, "WS Drive": {"norm": 1.0}, "WS Curve": {"norm": 0.3}, "WS Depth": {"norm": 0.4}, "WS Period": {"norm": 0.35}, "Output": {"db": -8}, "Dry/Wet": {"norm": 0.5}}
```

## 한계
- 곡선 디스플레이와 입력이 닿는 자리는 읽을 수 없다. 왜곡의 양은 들어오는 크기에 따라 다르니 사용자가 듣고 맞춘다.
- Hi-Quality 모드와 펼친 보기는 사용자가 장치 화면에서 켠다. `WS` 파라미터는 펼친 보기를 열지 않아도 쓸 수 있을 것으로 본다 [미검증].
- Soft Sine, Medium Curve, Hard Curve가 서로 어떻게 다른지는 매뉴얼에 자세히 없다.
