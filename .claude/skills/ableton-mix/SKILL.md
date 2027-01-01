---
name: ableton-mix
description: Ableton Live 믹싱·게인 스테이징·리턴/센드 구성·EQ·컴프 가이드와 미터 확인 순서. "믹스 잡아줘", "소리가 작아", "밸런스 맞춰줘", "리버브 센드", "클리핑"이면 쓴다.
---

# Ableton 믹스

## 1. 순서

1. `get_mixer_snapshot`으로 트랙·리턴·마스터의 볼륨, 팬, 센드, 출력, 장치를 본다.
2. 목표를 한 줄로 정한다. 기준은 킥과 베이스다. 코드·패드는 그보다 6~10 dB 아래, 멜로디는 코드보다 조금 위다.
3. **batch 하나**로 `set_track volume_db/pan/sends_db`를 보낸다. 그래야 Cmd+Z 한 번에 되돌릴 수 있다.
4. 재생 → 측정 → 조정 → 재측정 → 정지 순서는 `mix-check` 스킬을 따른다.
5. 바꾼 내용을 표로 보고한다(트랙, 이전 → 이후).

## 2. 게인 스테이징

- 미터 값은 **raw 0~1**이며 dB가 아니다. 트랙끼리 비교하는 용도로만 쓴다.
- 미터는 재생 중에만 의미가 있다. `playing`이 false면 먼저 재생한다.
- 레벨을 바꾼 직후 `peak`는 이전 값을 잠깐 들고 있을 수 있다. 2초 기다린 뒤 `get_meters samples=10 interval_ms=300`으로 다시 재고 `avg`로 비교한다.
- 마스터 peak가 1.0에 붙으면 각 트랙을 고르게 내린다. 마스터 볼륨을 내리는 것보다 낫다.
- 마스터에 리미터를 걸어 숨기지 말고 헤드룸을 남긴다. 마스터링은 사용자에게 알린다.

## 3. 리턴·센드·라우팅

- 기본 구성은 리턴 A = Reverb, B = Delay(Echo)다. 각 리턴의 이펙트는 `Dry/Wet` 100 %로 둔다. 섞는 파라미터의 이름은 장치마다 다르다(Echo는 `Dry Wet`, Grain Delay는 `DryWet`). 그 장치의 문서를 본다.
- 센드는 `sends_db={"Reverb": -15}`처럼 −18~−8 dB에서 시작한다. 베이스와 킥에는 보통 보내지 않는다.
- 트랙 그룹은 API로 만들 수 없다. 사용자에게 안내한다.
- 라우팅은 `get_track_routing`/`set_track_routing`으로 본다. Live 12에서 마스터 출력의 이름은 "Main"이다. 예: 출력 "Sends Only", 모니터 in/auto/off.

## 4. EQ·다이내믹스 가이드

파라미터 이름과 범위는 장치 문서에 있다. 값을 쓰기 전에 `device_catalog guide="<이름>"`으로 읽는다(`eq-eight`, `channel-eq`, `compressor`, `glue-compressor`, `limiter`, `utility`). 아래는 믹스에서 겨냥할 값이다.

- **`Channel EQ` / `EQ Eight`:**
  - 킥과 베이스 외 트랙은 로우컷 80~150 Hz. Channel EQ의 로우컷은 80 Hz에 고정돼 있다. 그보다 높게 자르려면 EQ Eight를 쓴다.
  - 탁한 소리는 250~400 Hz를 조금 깎는다.
  - 공기감은 하이 셸프를 살짝 올린다.
- **`Compressor`:** 보컬·베이스는 Ratio 3~4, Attack 10~30 ms, Release 100~200 ms. Threshold는 게인 리덕션이 3~6 dB 되게 맞춘다.
- **`Glue Compressor`:** 드럼 버스나 마스터에 아주 약하게 쓴다(1~2 dB).
- **`Utility`:** 게인(`Output`), 저역 모노(`Bass Mono`, `Bass Freq`), 스테레오 폭(`Stereo Width`).

## 5. 체크리스트

- 클리핑 없음(마스터 peak < 1.0)
- 베이스는 모노·센터
- 리버브 과다 금지: 센드를 3 dB씩 줄여 가며 들어 본다
- 팬 균형: 하이햇과 퍼커션은 살짝 좌우, 킥·베이스·스네어는 센터
- 페이드·필터 자동화가 있으면 `get_automation`으로 확인
- 끝나면 재생을 멈추고, 바꾼 내용과 남은 제안(예: 사용자가 할 그룹·마스터링)을 정리한다
