---
name: arrange-song
description: Session 클립을 곡 구조(intro/verse/chorus...)로 Arrangement에 배치하고 확인하는 절차. "곡으로 늘려줘", "구조 깔아줘", "Arrangement로 보내줘"면 쓴다.
---

# 곡 구조 배치

이 문서는 절차만 담는다. 폼과 템플릿은 `ableton-compose`에 있다.

## 단계

1. **세트 보기:** `get_session_overview`로 Session 클립 목록과 `arr`(이미 있는 Arrangement 클립 수)를 본다.
   - `arr > 0`이면 덮어써도 되는지 묻는다. `arrange_sections`는 겹치는 클립을 덮어쓴다.
2. **구조 제안:** `section | bars | tracks(clips)` 표로 구조를 제안하고 확인받는다.
   - 기본 폼 → `ableton-compose` 2절(`arrange_sections`)과 5절 템플릿.
   - 변주가 필요하면 먼저 Session에서 `duplicate_scene`(undo 단계가 따로 생긴다)을 한 뒤 `transform_notes`(요청마다 undo 1번)로 바꾼다.
3. **배치:** `arrange_sections sections=[...]`를 보낸다. batch 밖에서 보내며 요청 하나가 undo 한 단계다.
   - 64개 넘게 복제하면 결과에 `undo_steps > 1`이 나온다.
   - 확인: 섹션별 시작 beats와 클립 수.
   - 결과의 `arrangement_overridden`이 true면 Session 클립을 실행한 트랙이 Arrangement를 재생하지 않는 상태다. 5단계에서 돌려놓는다.
4. **검증:** `get_track`으로 트랙 하나의 Arrangement 클립 시작·길이가 표와 맞는지 본다.
   - Session 클립의 엔벨로프는 복제본에 따라간다. 하지만 Arrangement 클립에는 엔벨로프를 새로 쓸 수 없다(Live가 거부한다). 자동화는 Session 클립에서 미리 끝낸다.
5. **들려주기:**
   1. `set_session_state view="arrangement" back_to_arrangement=true`. 화면이 Arrangement로 바뀌고 Session을 따르던 트랙이 Arrangement로 돌아온다. 재생 중인 Session 클립은 멈춘다. 1단계에서 `playing`이 true였으면 먼저 묻는다.
      - 확인: 결과의 `arrangement_overridden`이 false이고 `view`가 `"arrangement"`다.
      - 오류에 `needs a newer ClaudeBridge`가 있으면 `back_to_arrangement=true`만 다시 보낸다. 화면은 사용자에게 Tab 키를 부탁한다.
   2. `transport action=play position=0`. 결과의 `arrangement_overridden`이 false여야 한다. true면 1번을 다시 한다(한 번만).
   3. `transport action=stop`.
   - 보고: 마디 표와 총 길이(마디, 초 = `bars * 4 * 60 / tempo`).
