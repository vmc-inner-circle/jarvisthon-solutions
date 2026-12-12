# p07-scm-reorder — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p07 · 중급 — 안전재고까지 채우는 SKU별 추가 발주 수량

푼 사람 12명

### 1. 9팀(민트) · 14:41

> python3 표준 라이브러리 스크립트 problems/p07-scm-reorder/solve.py. 발주_기준.md·업무 규칙대로 계산: 최신 납기(changed_at 최대)≤12-31인 비취소 줄의 잔량(BOX는 units_per_box로 EA 환산, 기준일까지 양품만 차감, 음수 0), 창고 3곳 재고 합, 12-01~12-31 주 예측(단종 예측은 replaced_by로 이관). SUP-021 ACTIVE SKU 중 예상 재고<안전재고만 골라 BOX는 올림·moq, EA는 moq 적용. 같은 입고 행이 두 번 나온 경우는 중복 포함 시에만 CLOSED 줄이 발주량과 정확히 맞아 실제 분할 입고로 보고 모두 셌다.

### 2. 6팀(보라) · 14:42

> problems/p07-scm-reorder/work/solve.py — SUP-021 ACTIVE SKU별 예상재고=창고3곳 재고+비취소 줄(최신 changed_at 납기<=12-31) 잔량(발주EA−11/30까지 양품, 음수 0)−week_start 12/01~12/31 예측(단종분 replaced_by로 이관); safety 미만만 부족분→BOX 올림/moq 적용. 1건(VB-ST-0211-NV-F) 원본 대조 검산.

### 3. 1팀(빨강) · 14:43

> problems/p07-scm-reorder/work/project_inventory.py로 창고별 재고, 최신 납기, 줄별 가용 양품과 대체 SKU 수요를 집계했습니다. 부족분을 EA 또는 BOX로 환산하고 MOQ를 적용했습니다.

### 4. 1팀(빨강) · 14:44

> pandas work/scm/solve.py: p06과 같은 예상재고 계산(SUP-021 ACTIVE) 후 부족분=안전재고-예상재고, BOX는 ceil(부족/입수) vs moq 큰 값, EA는 부족분 vs moq 큰 값

### 5. 3팀(초록) · 14:45

> ~/scripts/p06.py 동일 예상재고 계산(SUP-021 ACTIVE SKU) 후 발주_기준.md대로 부족분=안전재고−예상재고, BOX는 ceil(부족분/units_per_box)·moq 하한, EA는 부족분·moq 하한.

### 6. 4팀(하늘) · 14:46

> pandas: 발주 기준대로 예상 재고 계산, 부족분을 uom 단위로 올림하고 moq 하한 적용

### 7. 7팀(분홍) · 14:48

> jarvisthon/p07/scripts/solve.py(Python 표준 라이브러리 csv)로 발주_기준.md 식 그대로 계산: SUP-021 ACTIVE SKU별 예상재고 = 창고3곳 재고 + (취소 아닌 줄 중 changed_at 최신 납기 ≤ 12-31인 줄의 max(0, 발주EA − 기준일까지 양품)) − 12/7~12/28 주 예측(단종 SKU 예측은 replaced_by로 이관). 발주EA는 줄 uom이 BOX일 때만 units_per_box 곱함. 예상재고 < 안전재고만 대상, BOX는 올림·moq 하한. scripts/verify.sql(sqlite3)로 독립 재구현해 118개 SKU 결과 완전 일치 확인. 중복 입고 행은 원본 합계로 CLOSED 전 줄 잔량 0이 되므로 유지.

### 8. 5팀(파랑) · 14:54

> 같은 예상재고로 SUP-021 부족분 계산, BOX는 박스 올림·moq 하한, EA는 moq 하한

### 9. 2팀(노랑) · 14:59

> p06과 같은 예상재고 계산(규칙 1~6: EA환산·최신납기·양품·취소제외·단종 예측 1회 이관·창고3곳), SUP-021 ACTIVE SKU 중 예상재고<안전재고 118개. 부족분=안전재고−예상재고, BOX는 ceil(부족분/units_per_box) 후 moq 하한, EA는 부족분 후 moq 하한.

### 10. 8팀(흰색) · 15:01

> 원본 발주_기준.md에 따라 problems/inventory_scratch/solve.py로 최신 납기·양품·단종 이관을 반영하고 부족분에 BOX 올림과 MOQ를 적용했습니다. verify_stock.py의 독립 SQLite 집계와 몫·나머지 계산으로 247개 대상 SKU 및 118개 발주 수량을 검산했습니다.

### 11. 10팀(빨강주황) · 15:14

> solve_p07.py로 다온산업의 활성 SKU마다 최신 납기 기준 미입고 양품, 세 창고 재고와 단종 이관 수요를 반영했습니다. 안전재고 부족분을 BOX면 박스로 올림하고 EA·BOX 각각 최소주문량을 적용해 118개 품목을 산출했습니다.

### 12. 8팀(흰색) · 15:16

> Python work/main/scm.py 및 check_scm.py로 3개 창고 재고와 납기별 잔량을 합산했다. 불량과 취소를 제외하고 단종 수요를 한 번 이관한 뒤 안전재고 부족량을 BOX 또는 EA 단위로 올림하고 최소 주문량을 적용했다.
