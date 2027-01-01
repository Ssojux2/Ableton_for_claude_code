---
name: mix-check
description: 재생 중 미터로 밸런스를 점검하고 batch 하나로 고친 뒤 다시 재는 절차. "믹스 점검", "밸런스 봐줘", "소리 뭉개져", "클리핑 나"면 쓴다.
---

# 믹스 점검

이 문서는 절차만 담는다. 판단 기준은 `ableton-mix`에 있다.

## 단계

1. **현재 상태:** `get_mixer_snapshot`으로 트랙·리턴·마스터 상태를 기준으로 잡아 둔다.
2. **재생:** 재생 중이 아니면 `fire_scene <사용자가 말한 씬 또는 0>`을 보낸다. Arrangement를 점검할 때는 `set_session_state back_to_arrangement=true`(재생 중인 Session 클립이 멈추므로 사용자가 Session을 듣고 있으면 먼저 묻는다) → `transport action=play position=0`. 결과의 `arrangement_overridden`이 false인지 본다. 1초 기다린다.
3. **기준 측정:** `get_meters samples=10 interval_ms=300`(루프 한 바퀴를 덮는다). 트랙별 `peak`/`avg`와 master `peak`를 기록한다.
4. **판정**(→ `ableton-mix` 2·5절). 미터는 raw 0~1이고 dB가 아니다.
   - master `peak ≥ 0.95`: 모든 트랙을 −3 dB.
   - `peak == 0`: 소리가 없다. 악기·클립·뮤트를 확인한다.
   - 코드·패드의 `avg`가 킥·베이스보다 높으면 코드를 내린다.
5. **조정:** **batch 하나**로 `set_track volume_db/pan/sends_db`를 보낸다. 필요하면 `set_device`로 EQ·Utility도 바꾼다. 3 dB 단위로 움직인다.
6. **재측정:** 2초 기다린 뒤 다시 `get_meters samples=10 interval_ms=300`.
   - `peak`는 이전 피크를 잠깐 들고 있을 수 있으니 `avg` 변화로 판정한다.
   - `avg`도 그대로면 `get_track`으로 볼륨이 실제로 바뀌었는지 확인하고 한 번만 더 잰다.
7. **정리:** `transport action=stop`.
   - 보고 표: `track | before vol | after vol | avg before → after`
   - 남은 제안도 적는다. 그룹·마스터링은 사용자가 한다.

## 규칙

- 마스터 볼륨은 건드리지 않고, 리미터도 걸지 않는다.
- 리버브 양처럼 사용자가 듣고 정할 것은 제안으로만 적는다.
- 변경은 batch 하나로 묶는다. 그래야 Cmd+Z 한 번에 되돌아간다.
