---
name: ableton-instruments
description: Live 내장 악기·오디오 이펙트·MIDI 이펙트마다 파라미터 이름과 뜻을 매뉴얼 기준으로 정리한 장치 문서. 장치(Operator, Compressor, EQ Eight 등)의 파라미터를 set_device나 set_automation으로 바꾸기 전에 읽는다. "컷오프 낮춰줘", "컴프 어택 느리게", "리버브 길게", "이 신스 소리 바꿔줘"처럼 특정 장치의 값을 만지는 요청이면 쓴다.
---

# Ableton 장치 문서

## 1. 규칙

- 장치의 파라미터를 바꾸기 전에 그 장치의 문서를 읽는다. 장치마다 같은 기능의 이름이 다르고, 같은 이름의 뜻이 다르다.
- 문서는 `device_catalog guide="<문서>"`로 읽는다. 도구 결과에 `guide`나 `chain_guides`가 있으면 그 이름을 쓴다.
- 같은 세션에서 이미 읽은 문서는 다시 읽지 않는다.
- 문서의 표에 있는 이름을 글자 그대로 쓴다. 문서에 없는 기능은 `device_catalog device="<삽입 이름>"`이나 `get_device`에 나온 이름을 쓴다.
- 문서의 이름은 Live 12.4.17 기준이다. `set_device`가 이름을 모른다고 하면 `get_device`에 나온 이름을 쓰고, 문서의 "Live 12.4.6까지의 이름" 목록을 본다.
- 이름이 정확히 맞지 않으면 `set_device`는 거부하거나 비슷한 이름의 파라미터에 쓴다. 쓴 뒤에 결과의 `set`에 있는 `name`이 쓰려던 이름인지 본다. 다르면 그 파라미터를 원래 값으로 되돌리고 맞는 이름으로 다시 쓴다.
- 종류를 고르는 파라미터에 따라 이름이 바뀌는 파라미터가 있다(Meld의 오실레이터 노브, Tension의 익사이터 노브). 자리는 그대로라서 인덱스로 쓴다. 문서가 표에 인덱스를 적은 행은 이름 대신 인덱스를 키로 쓰고(`{"8": {"norm": 0.4}}`), 쓰기 전후에 `get_device`의 이름을 본다. 이런 행은 결과의 `name`이 문서와 달라도 결과의 `i`가 그 인덱스면 맞게 쓴 것이므로 되돌리지 않는다.
- 스위치를 켜야 생기는 파라미터가 있다(Sampler의 `Osc On`, `Pe On`, `Shaper On`, `L 1 On`~`L 3 On`, `Ae On`). 이름은 그대로이고 뒤의 자리가 밀리므로 이름으로 쓴다. 스위치를 먼저 켜고, `get_device`로 다시 읽은 뒤, 따로 `set_device`를 부른다.
- 두 경우 모두 그 장치의 문서가 적은 키를 쓴다. 종류나 스위치를 바꾼 뒤에는 `get_device`로 이름을 다시 본다.
- 문서의 `싣기` 줄이 `load_browser_item`이면 `insert_device`로 싣지 않는다. `device_catalog device="<삽입 이름>"`의 `browser` 값을 쓴다.
- 문서에 `[미검증]`이 붙은 줄은 매뉴얼이나 이름으로 짐작한 것이다. 쓴 뒤에 `get_device`로 값을 다시 읽고, 소리는 사용자가 확인한다.

## 2. 문서 목록

- 악기: `analog`, `collision`, `drift`, `drum-rack`, `drum-sampler`, `ds-clang`, `ds-clap`, `ds-cymbal`, `ds-fm`, `ds-hh`, `ds-kick`, `ds-snare`, `ds-tom`, `electric`, `external-instrument`, `impulse`, `instrument-rack`, `meld`, `operator`, `sampler`, `simpler`, `tension`, `wavetable`
- 오디오 이펙트: `align-delay`, `amp`, `audio-effect-rack`, `auto-filter`, `auto-pan-tremolo`, `auto-shift`, `beat-repeat`, `cabinet`, `channel-eq`, `chorus-ensemble`, `compressor`, `corpus`, `delay`, `drum-buss`, `dynamic-tube`, `echo`, `envelope-follower`, `eq-eight`, `eq-three`, `erosion`, `external-audio-effect`, `filter-delay`, `gate`, `glue-compressor`, `grain-delay`, `hybrid-reverb`, `lfo`, `limiter`, `looper`, `multiband-dynamics`, `overdrive`, `pedal`, `phaser-flanger`, `redux`, `resonators`, `reverb`, `roar`, `saturator`, `shaper`, `shifter`, `spectral-resonator`, `spectral-time`, `spectrum`, `tuner`, `utility`, `vinyl-distortion`, `vocoder`
- MIDI 이펙트: `arpeggiator`, `cc-control`, `chord`, `envelope-midi`, `expression-control`, `midi-effect-rack`, `midi-monitor`, `mpe-control`, `note-echo`, `note-length`, `pitch`, `random`, `scale`, `shaper-midi`, `velocity`

색인은 `INDEX.md`에 있다. MCP 서버가 읽는다. 목록에 없는 장치(플러그인, 사용자의 M4L 장치, `INDEX.md`의 제외 표)는 `device_catalog`와 `get_device`로 이름을 확인하고 쓴다.

## 3. 공통 규칙

- 값 형식은 `ableton-sound-design` 스킬 2절을 따른다(`text`, `db`, `norm`, `item`, 숫자는 raw 값).
- 랙은 매크로보다 체인 안의 장치에 쓴다. 결과의 `chain_guides`에 나온 `device` 경로가 그 장치다. 매크로 이름은 프리셋마다 달라서 `get_device`에 나온 이름을 쓴다. 체인과 패드를 다루는 절차는 랙 문서(`instrument-rack`, `drum-rack`, `audio-effect-rack`, `midi-effect-rack`)에 있다.
- 플러그인은 Configure 목록에 올린 파라미터만 보인다. 쓰기 전에 `get_device`의 이름과 문서의 "Configure에 올릴 파라미터"를 비교한다. 문서에는 있는데 `get_device`에 없는 이름이 있으면 쓰지 않는다. 빠진 이름을 알려 주고 사용자에게 Configure를 부탁한다.
- 같은 말이 장치마다 다른 이름이다. 예를 들어 필터 컷오프는 Operator·Tension·Sampler·Simpler에서 `Filter Freq`, Wavetable에서 `Flt 1 Freq`, Drift에서 `LP Freq`, Analog에서 `F1 Freq`, Meld에서 `A Filter Freq`다. 다른 장치에서 쓴 이름을 그대로 가져오지 않는다.
- 이펙트도 같다. 저역의 게인은 EQ Three에서 `GainLo`이고, EQ Eight에서는 밴드마다 `1 Gain A`처럼 번호가 붙는다. 원음과 섞는 양은 Echo에서 `Dry Wet`, Delay와 Reverb에서 `Dry/Wet`이다.
- 리턴 트랙의 이펙트는 원음과 섞는 양을 100 %로 둔다. 문서 `## 쓰임새`의 `Dry/Wet` 줄에 그 장치의 이름이 있다.
- 같은 이름이라도 범위와 단위가 장치마다 다르다. 숫자만 쓰면 raw 값으로 들어간다. raw 값과 표시가 비례하지 않는 파라미터가 많으므로 문서의 범위 칸을 보고 `{"text": "300 Hz"}`, `{"db": -6}`, `{"item": "Saw"}`처럼 쓴다.
- 악기에 없는 기능이 있다. Electric에는 필터와 음량 엔벨로프가 없고, Tension과 Collision에는 음량 엔벨로프가 없다. 문서의 `## 헷갈리는 이름`이 그럴 때 무엇을 만지는지 알려 준다.
- 스위치가 꺼져 있거나 양이 0이면 값을 바꿔도 소리가 그대로다. 쓰기 전에 `get_device`로 스위치와 양을 읽는다.
- 기능 표에서 파라미터가 `없음`인 기능은 `set_device`로 바꿀 수 없다. 뜻 칸에 적힌 방법을 따르거나 사용자에게 넘긴다.
- 한 장치에 같은 이름이 여러 번 나올 수 있다. 이름으로 쓰면 맨 앞의 것에 들어간다. 나머지는 이름 대신 `get_device`의 인덱스를 키로 쓴다(`{"36": {"norm": 0.5}}`). 그런 장치의 문서에는 인덱스가 적혀 있다.
- Max for Live 모듈레이터(LFO, Envelope Follower, Shaper 등)가 무엇을 움직일지는 장치 화면의 Map 버튼으로 사용자가 정한다.

## 4. 문서 형식

형식은 셋이다. 절의 이름과 순서는 고정이다.

- 악기: `## 식별`, `## 신호 흐름`, `## 기능 → 파라미터`, `## 헷갈리는 이름`, `## 레시피`, `## 한계`. 종류가 plugin이면 `## 식별` 다음에 `## Configure에 올릴 파라미터`가 온다.
- 이펙트: 악기 형식에서 `## 식별` 다음에 `## 쓰임새`가 온다.
- 구조(랙 넷과 External 둘): `## 식별`, `## 쓰임새`, `## 구조`, `## 도구로 하는 일`, `## 기능 → 파라미터`, `## 헷갈리는 이름`, `## 절차`, `## 한계`.

절마다 쓰는 것.

- `## 식별`: 키, 종류, 버전, 출처, 확인한 날. `insert_device`로 실리지 않는 장치는 `- 싣기: load_browser_item`을 더한다.
- `## 쓰임새`: `쓰는 곳`, `놓는 자리`, `레벨`, `Dry/Wet` 네 줄.
- `## 기능 → 파라미터`: 4칸 표(기능, 파라미터, 범위·단위, 뜻). 파라미터 칸에는 LOM 이름을 백틱으로 싸서 쓰고, 여러 개면 쉼표와 공백으로 나눈다. LOM에 없는 기능은 `없음`이라고 쓴다. 카탈로그의 이름을 `Device On`만 빼고 모두 쓴다. 같은 이름이 여러 번 나오는 파라미터와 다른 값에 따라 이름이 바뀌는 파라미터는 행에 `인덱스 8, 9`처럼 인덱스를 적는다.
- `## 헷갈리는 이름`: 12.4.17에서 이름이 바뀐 장치는 끝에 "Live 12.4.6까지의 이름" 목록을 둔다.
- `## 레시피`: 이름과 설명, 그리고 `set_device`의 `params` 객체를 json 블록으로. 이름이 바뀌는 파라미터는 인덱스를 키로 쓴다.
- `## 도구로 하는 일`: 3칸 표(하려는 일, 도구, 비고).
- `## 절차`: 이름과 설명, 그리고 `batch`의 `ops` 배열을 json 블록으로.

## 5. 문서 추가 절차

1. `device_catalog device="<삽입 이름>"`으로 파라미터 이름, 범위, 항목을 본다. 플러그인은 사용자가 Configure를 끝낸 뒤 `scripts/dump_plugin_catalog.py`로 `catalog/plugins/<문서>.json`을 만든다.
2. 매뉴얼에서 그 장치의 절을 읽는다. 사용자가 준 PDF가 있으면 그것을 쓰고, 없으면 제조사의 공식 웹 문서를 쓴다.
3. 매뉴얼의 기능 이름을 LOM 이름에 잇는다. 이름이 비슷한 것끼리 무엇이 다른지 `## 헷갈리는 이름`에 적는다.
4. `INDEX.md`에 행을 더하고 2절의 목록에 이름을 더한다.
5. 표와 레시피를 쓰고 `cd mcp_server && uv run pytest tests/test_instrument_guides.py`를 돌린다.

출처 규칙.

- 매뉴얼의 문장, 표, 그림을 옮기지 않는다. 자기 말로 요약한다. PDF는 레포에 넣지 않는다.
- `출처`에는 매뉴얼 이름, 절 이름, 웹 주소나 PDF의 쪽수를 적는다.
- 파라미터 이름과 범위는 카탈로그에서 가져온다.
- 매뉴얼에 없어서 이름으로 짐작한 뜻에는 `[미검증]`을 붙인다.
