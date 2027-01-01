# Corpus

## 식별
- 키: `Corpus`
- 종류: live
- 버전: Live 12.4.17(파라미터 이름과 범위는 `catalog/devices.json` 기준, 39개)
- 출처: Ableton Live 12 Reference Manual, "Live Audio Effect Reference" 30.10 Corpus, https://www.ableton.com/en/live-manual/12/live-audio-effect-reference/
- 확인한 날: 2027-01-01. 레시피의 값이 들어가는 것은 Live 12.4.17에서 확인했다. 소리는 확인하지 않았다.

## 쓰임새
- 쓰는 곳: 들어온 소리로 막대, 현, 막, 판, 관 같은 물체를 울린다. 드럼에 음정과 울림을 더하거나 잡음을 악기처럼 만든다.
- 놓는 자리: 타악기나 짧은 소리 트랙에 직접 넣는다. 음정이 있는 울림을 곡에 맞추려면 MIDI 입력을 쓴다.
- 레벨: 울림이 더해져 커질 수 있다. `Gain`으로 맞춘다. 너무 커지면 안에 있는 리미터가 걸린다.
- Dry/Wet: `Dry Wet`. 처음 값은 50 %다. 리턴에서는 100 %로 둔다.

## 신호 흐름
들어온 소리가 좌우 두 개의 공명체를 때린다. 공명체의 종류는 `Resonance Type`, 음높이는 `Tune`이나 MIDI 음이 정한다. `Decay`와 `Material`이 울림의 길이와 색을, `Hit`와 `Listening L`, `Listening R`이 때리는 자리와 듣는 자리를 정한다. LFO는 공명 주파수를 흔든다. 울린 소리는 밴드패스 필터를 지날 수 있고, `Bleed`로 원음을 조금 섞은 뒤 `Gain`으로 크기를 맞춘다. 마지막에 `Dry Wet`에서 원음과 섞인다.

## 기능 → 파라미터
| 기능 | 파라미터 | 범위·단위 | 뜻 |
|---|---|---|---|
| 공명체 종류 | `Resonance Type` | Beam, Marimba, String, Membrane, Plate, Pipe, Tube (처음 Beam) | 막대, 마림바 건반, 현, 네모난 막, 판, 한쪽이 막힌 관, 양쪽이 열린 관이다 |
| 계산 품질 | `Resonator Quality` | Eco, Low, Med, High (처음 Med) | 높을수록 배음을 많이 계산하고 CPU를 더 쓴다. Pipe와 Tube에서는 쓰지 않는다 |
| 음높이 | `Tune` | 0~1 (16.35~4186 Hz, 처음 261.63 Hz, raw 0.25가 65.41 Hz, 0.75가 1046.51 Hz) | 공명체의 기본 주파수. `MIDI Frequency`가 Off일 때 음높이를 정한다. 표시에 단위가 없다 |
| MIDI 음높이 보정 | `Transpose`, `Fine` | -48~48 st (처음 0 st), -50~50 ct (처음 0 ct) | `MIDI Frequency`가 On일 때 들어온 음에서 얼마나 옮길지 |
| 좌우 음정 차이 | `Spread` | -1~1 (-100~100 %, 처음 0 %) | 양수면 왼쪽이 높고 오른쪽이 낮아진다. 음수면 반대다 |
| 울림 길이 | `Decay` | 0~1 (50 ms~35 s, 처음 1.32 s, raw 0.25가 257 ms, 0.75가 6.80 s) | 울림이 사라지기까지의 시간 |
| 재질 | `Material` | -1~1 (-100~100 %, 처음 0 %) | 낮으면 저역이 오래 남아 나무나 고무 같다. 높으면 고역이 오래 남아 유리나 금속 같다. Pipe와 Tube에서는 `Radius`가 대신한다 |
| 관의 굵기 | `Radius` | 0~1 (0~100 %, 처음 50 %) | Pipe와 Tube에서만 쓴다. 크면 울림과 고역이 오래 남는다. 아주 크면 음높이도 움직인다 |
| 밝기 | `Brightness` | -1~1 (-100~100 %, 처음 0 %) | 높은 배음의 크기. 장치 화면의 이름은 Bright다. Pipe와 Tube에서는 쓰지 않는다 |
| 배음 간격 | `Inharmonics` | -1~1 (-100~100 %, 처음 0 %) | 음수면 배음이 좁게 모이고 양수면 벌어진다. 0에서 멀수록 음정이 흐려진다. 장치 화면의 이름은 Inharm이다. Pipe와 Tube에서는 쓰지 않는다 |
| 관의 열림 | `Opening` | 0~1 (0~100 %, 처음 100 %) | Pipe에서만 쓴다. 0 %는 한쪽이 막힌 관, 100 %는 양쪽이 열린 관이다 |
| 가로세로 비율 | `Ratio` | 0~1 (0~100 %, 처음 50 %) | Membrane과 Plate에서만 쓴다. 막과 판의 모양을 바꾼다 |
| 때리는 자리 | `Hit` | 0~1 (0~100 %, 처음 50 %) | 0 %는 가운데, 올리면 가장자리로 간다. Pipe와 Tube에서는 쓰지 않는다 |
| 듣는 자리 | `Listening L`, `Listening R` | 0~1 (0~100 %, 처음 10 %와 90 %) | 좌우 공명체의 떨림을 재는 자리. 0 %는 가운데다. 장치 화면의 이름은 Pos. L과 Pos. R이다. Pipe와 Tube에서는 쓰지 않는다 |
| LFO 켜기와 깊이 | `LFO On`, `LFO Amount` | Off/On (처음 Off), 0~1 (0~100 %, 처음 0 %) | LFO가 공명 주파수를 흔드는 폭. 둘 다 켜고 올려야 들린다 |
| LFO 파형 | `LFO Wave` | Sine, Square, Triangle, SawUp, SawDown, Sample & Hold, Random Ramp (처음 Sine) | 뒤의 둘은 계단 잡음과 부드러운 잡음이다 |
| LFO 속도 | `LFO Sync`, `LFO Freq`, `LFO Synced` | Free, Sync (처음 Free), 0~1 (0.01~10 Hz, 처음 0.32 Hz), 0~21 (8~1/64, 처음 2) | Free면 `LFO Freq`, Sync면 `LFO Synced`만 쓴다 |
| LFO 좌우 관계 | `LFO Stereo Mode` | Phase, Spin (처음 Phase) | 좌우 LFO의 시점을 어긋나게 할지 빠르기를 어긋나게 할지. Sample & Hold와 Random Ramp에서는 둘 다 듣지 않는다 |
| LFO 좌우 시점 차이 | `LFO Phase` | 0~360° (처음 180°) | 180°면 좌우가 반대로, 0°나 360°면 같이 움직인다. raw 값이 도다 |
| LFO 좌우 빠르기 차이 | `LFO Spin` | 0~0.5 (0~50 %, 처음 0 %) | `LFO Sync`가 Free이고 `LFO Stereo Mode`가 Spin일 때만 쓴다 |
| LFO 시작 위치 | `LFO Offset` | 0~360° (처음 0°) | 박자에 대한 시작점을 옮긴다. `LFO Sync`가 Sync일 때만 쓴다 |
| 필터 켜기와 주파수 | `Filter On/Off`, `Mid Freq` | Off/On (처음 Off), 0~1 (50 Hz~18 kHz, 처음 1 kHz, raw 0.5가 949 Hz) | 처리된 소리에 거는 밴드패스와 그 가운데 주파수. 장치 화면의 이름은 Freq다 |
| 필터 폭과 좌우 폭 | `Width` | 인덱스 29, 36. 인덱스 29는 0.5~9 (처음 4), 인덱스 36은 0~1 (0~100 %, 처음 100 %) | 이름이 같은 파라미터가 둘이다. 인덱스 29는 필터의 대역폭이고 장치 화면의 이름은 Bdwidth다. 인덱스 36은 좌우 폭이다. 0 %면 모노, 100 %면 공명체마다 한쪽 채널로만 나간다 |
| MIDI로 음높이 정하기 | `MIDI Frequency` | Off/On (처음 Off) | 켜면 다른 트랙의 MIDI 음이 음높이를 정한다. 장치 화면의 이름은 Frequency다 |
| MIDI 입력 고르기 | 없음 | - | MIDI From의 트랙과 탭 지점은 장치 화면의 사이드체인 영역에서 사용자가 고른다. 장치의 속성에도 없어서 도구로 할 수 없다 |
| 음이 겹칠 때 | `MIDI Mode` | Last, Low (처음 Last) | 마지막 음을 따를지 가장 낮은 음을 따를지 |
| 피치 벤드 폭 | `PB Range` | 0~24 st (처음 5 st) | 피치 벤드가 음높이를 옮기는 폭 |
| 음을 뗄 때 멈추기 | `Note Off`, `Off Decay` | Off/On (처음 Off), 0~1 (0~100 %, 처음 0 %) | `Note Off`를 켜면 음을 뗄 때 울림을 죽인다. 장치 화면의 Off Decay 스위치로 본다 [미검증]. `Off Decay`는 죽이는 정도다. 0 %면 떼도 그대로 울리고 100 %면 바로 멎는다 |
| 원음 흘려 넣기 | `Bleed` | 0~1 (0~100 %, 처음 0 %) | 처리된 소리에 원음을 조금 섞는다. 낮은 `Tune`이나 품질에서 잃은 고역을 되살린다. Pipe와 Tube에서는 쓰지 않는다 |
| 출력 음량 | `Gain` | 0~1 (-15~15 dB, 처음 0 dB, raw 0.5가 0 dB) | 처리된 소리의 크기. 크면 리미터가 걸린다 |
| 원음과 섞는 양 | `Dry Wet` | 0~1 (0~100 %, 처음 50 %) | 내려도 이미 울리던 소리는 바로 사라지지 않는다. 새 입력이 덜 들어갈 뿐이다 |

## 헷갈리는 이름
- `Width`가 둘이다. 이름으로 쓰면 인덱스 29(필터 폭)에 들어간다. "좌우로 넓게"는 `{"36": {"text": "100 %"}}`처럼 인덱스로 쓴다.
- 섞는 양의 이름은 `Dry Wet`이다. 사이에 `/`가 없다.
- 음높이가 셋이다. `MIDI Frequency`가 Off면 `Tune`, On이면 MIDI 음에 `Transpose`와 `Fine`을 더한 값이다. Off에서 `Transpose`를 바꿔도 소리가 그대로일 수 있다 [미검증].
- "울림 짧게"는 `Decay`다. `Off Decay`는 MIDI 음을 뗄 때만 쓴다.
- `Spread`는 좌우의 음정 차이다. 좌우 폭은 인덱스 36의 `Width`다.
- 종류에 따라 듣지 않는 값이 많다. Pipe와 Tube에서는 `Material`, `Brightness`, `Inharmonics`, `Hit`, `Bleed`가 듣지 않는다.

Live 12.4.6까지의 이름(옛 이름 → 새 이름). 옛 이름이 거부되지 않고 비슷한 이름에 들어갈 수 있다. `LFO Shape`를 쓰면 `LFO Phase`가 바뀐다 [미검증].

- `LFO On/Off` → `LFO On`
- `LFO Shape` → `LFO Wave`
- `LFO Rate` → `LFO Freq`
- `LFO Sync Rate` → `LFO Synced`
- `Spin` → `LFO Spin`
- `Phase` → `LFO Phase`
- `Offset` → `LFO Offset`

## 레시피
아래 값은 매뉴얼과 파라미터 범위로 만든 시작점이다. 소리는 사용자가 확인한다 [미검증]. `Tune`의 `text`는 Hz 숫자만 쓴다.

드럼에 막 울림 더하기
스네어나 탐에 짧은 몸통을 더한다.

```json
{"Resonance Type": {"item": "Membrane"}, "Tune": {"text": "110"}, "Decay": {"text": "300 ms"}, "Material": {"text": "-30 %"}, "Dry Wet": {"text": "30 %"}}
```

금속 타악기
하이햇이나 클릭을 쇳소리로 바꾼다.

```json
{"Resonance Type": {"item": "Plate"}, "Tune": {"text": "523.25"}, "Decay": {"text": "2 s"}, "Material": {"text": "70 %"}, "Inharmonics": {"text": "30 %"}, "36": {"text": "100 %"}, "Dry Wet": {"text": "50 %"}}
```

MIDI 음을 따라 울리는 현
MIDI From의 트랙은 사용자가 장치 화면에서 고른다. 음을 떼면 울림이 줄어든다.

```json
{"Resonance Type": {"item": "String"}, "MIDI Frequency": {"item": "On"}, "MIDI Mode": {"item": "Last"}, "Decay": {"text": "3 s"}, "Note Off": {"item": "On"}, "Off Decay": {"text": "60 %"}, "Dry Wet": {"text": "70 %"}}
```

## 한계
- MIDI 입력의 트랙은 파라미터가 아니다. `MIDI Frequency`만 켜고 트랙을 고르지 않으면 음높이가 따라오지 않는다.
- 리미터가 걸리는지는 읽을 수 없다. 장치 화면에서 `Gain` 옆의 표시등을 사용자가 본다.
- 공명체 종류에 따라 쓰지 않는 파라미터도 목록에 그대로 있고 값도 써진다. `Resonance Type`을 먼저 읽는다.
- `Tune`은 Hz다. 음 이름으로 받지 않는다. Live의 표기로 C3(MIDI 60)이 261.63, C2가 130.81, A1이 110이다.
