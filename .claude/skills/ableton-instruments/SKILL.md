---
name: ableton-instruments
description: 악기마다 다른 파라미터 이름과 뜻을 매뉴얼 기준으로 정리한 악기 문서. 악기(Operator 등)의 파라미터를 set_device나 set_automation으로 바꾸기 전에 읽는다. "컷오프 낮춰줘", "어택 느리게", "FM 소리 만들어줘", "이 신스 소리 바꿔줘"처럼 특정 악기의 소리를 만지는 요청이면 쓴다.
---

# Ableton 악기 문서

## 1. 규칙

- 악기의 파라미터를 바꾸기 전에 그 악기의 문서를 읽는다. 악기마다 같은 기능의 이름이 다르고, 같은 이름의 뜻이 다르다.
- 문서는 `device_catalog guide="<문서>"`로 읽는다. 도구 결과에 `guide`나 `chain_guides`가 있으면 그 이름을 쓴다.
- 문서의 표에 있는 이름을 글자 그대로 쓴다. 문서에 없는 기능은 `device_catalog device="<삽입 이름>"`이나 `get_device`에 나온 이름을 쓴다.
- 문서에 `[미검증]`이 붙은 줄은 매뉴얼이나 이름으로 짐작한 것이다. 쓴 뒤에 `get_device`로 값을 다시 읽고, 소리는 사용자가 확인한다.
- 아래 색인에 없는 악기는 문서가 없다. `device_catalog`와 `get_device`로 이름을 확인하고 쓴다.

## 2. 색인

| 키 | 종류 | 삽입 이름 | 문서 |
|---|---|---|---|
| `Operator` | live | `Operator` | `operator` |
| `InstrumentVector` | live | `Wavetable` | `wavetable` |
| `Drift` | live | `Drift` | `drift` |
| `UltraAnalog` | live | `Analog` | `analog` |
| `InstrumentMeld` | live | `Meld` | `meld` |
| `LoungeLizard` | live | `Electric` | `electric` |
| `Collision` | live | `Collision` | `collision` |
| `StringStudio` | live | `Tension` | `tension` |
| `MultiSampler` | live | `Sampler` | `sampler` |
| `OriginalSimpler` | live | `Simpler` | `simpler` |

- 키: 종류가 live면 장치의 `class_name`이다. plugin이면 브라우저에 나오는 플러그인 이름이다.
- 삽입 이름: `insert_device`나 `load_browser_item`에 쓰는 이름이다.
- 문서: `instruments/<문서>.md`의 파일 이름이다.

## 3. 공통 규칙

- 값 형식은 `ableton-sound-design` 스킬 2절을 따른다(`text`, `db`, `norm`, `item`, 숫자는 raw 값).
- 랙 프리셋은 체인 안에 악기가 있다. 결과의 `chain_guides`에 나온 `device` 경로에 쓴다. 랙의 매크로 이름은 프리셋마다 달라서 문서에 없다. 매크로는 `get_device`에 나온 이름을 쓴다.
- 플러그인은 Configure 목록에 올린 파라미터만 보인다. 쓰기 전에 `get_device`의 이름과 문서의 "Configure에 올릴 파라미터"를 비교한다. 문서에는 있는데 `get_device`에 없는 이름이 있으면 쓰지 않는다. 빠진 이름을 알려 주고 사용자에게 Configure를 부탁한다.
- 같은 말이 악기마다 다른 이름이다. 예를 들어 필터 컷오프는 Operator·Tension·Sampler·Simpler에서 `Filter Freq`, Wavetable에서 `Flt 1 Freq`, Drift에서 `LP Freq`, Analog에서 `F1 Freq`, Meld에서 `A Filter Freq`다. 다른 악기에서 쓴 이름을 그대로 가져오지 않는다.
- 같은 이름이라도 범위와 단위가 악기마다 다르다. 숫자만 쓰면 raw 값으로 들어간다. raw 값과 표시가 비례하지 않는 파라미터가 많으므로 문서의 범위 칸을 보고 `{"text": "300 Hz"}`, `{"db": -6}`, `{"item": "Saw"}`처럼 쓴다.
- 악기에 없는 기능이 있다. Electric에는 필터와 음량 엔벨로프가 없고, Tension과 Collision에는 음량 엔벨로프가 없다. 문서의 `## 헷갈리는 이름`이 그럴 때 무엇을 만지는지 알려 준다.
- 스위치가 꺼져 있거나 양이 0이면 값을 바꿔도 소리가 그대로다. 쓰기 전에 `get_device`로 스위치와 양을 읽는다.
- 기능 표에서 파라미터가 `없음`인 기능은 `set_device`로 바꿀 수 없다. 뜻 칸에 적힌 방법을 따르거나 사용자에게 넘긴다.

## 4. 문서 형식

문서의 절은 이 순서로 고정이다.

1. `## 식별`: 키, 종류, 버전, 출처, 확인한 날
2. `## Configure에 올릴 파라미터`: 종류가 plugin일 때만
3. `## 신호 흐름`: 한 문단
4. `## 기능 → 파라미터`: 4칸 표(기능, 파라미터, 범위·단위, 뜻). 파라미터 칸에는 LOM 이름을 백틱으로 싸서 쓰고, 여러 개면 쉼표와 공백으로 나눈다. LOM에 없는 기능은 `없음`이라고 쓴다
5. `## 헷갈리는 이름`
6. `## 레시피`: 이름과 설명, 그리고 `set_device`의 `params` 객체를 json 블록으로
7. `## 한계`

## 5. 악기 추가 절차

1. `device_catalog device="<삽입 이름>"`으로 파라미터 이름, 범위, 항목을 본다. 플러그인은 사용자가 Configure를 끝낸 뒤 `scripts/dump_plugin_catalog.py`로 `catalog/plugins/<문서>.json`을 만든다.
2. 매뉴얼에서 그 악기의 장을 읽는다. 사용자가 준 PDF가 있으면 그것을 쓰고, 없으면 제조사의 공식 웹 문서를 쓴다.
3. 매뉴얼의 기능 이름을 LOM 이름에 잇는다. 이름이 비슷한 것끼리 무엇이 다른지 `## 헷갈리는 이름`에 적는다.
4. 표와 레시피를 쓰고 `cd mcp_server && uv run pytest tests/test_instrument_guides.py`를 돌린다.
5. 색인에 행을 더한다.

출처 규칙.

- 매뉴얼의 문장, 표, 그림을 옮기지 않는다. 자기 말로 요약한다. PDF는 레포에 넣지 않는다.
- `출처`에는 매뉴얼 이름, 절 이름, 웹 주소나 PDF의 쪽수를 적는다.
- 파라미터 이름과 범위는 카탈로그에서 가져온다.
- 매뉴얼에 없어서 이름으로 짐작한 뜻에는 `[미검증]`을 붙인다.
