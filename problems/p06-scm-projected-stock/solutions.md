# p06-scm-projected-stock — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p06 · 중급 — 기간 안에 안전재고 밑으로 떨어질 SKU

푼 사람 12명

### 1. 9팀(민트) · 14:41

> Python 표준 라이브러리 스크립트 problems/p06-scm-projected-stock/solve.py. SUP-012 ACTIVE SKU별 3창고 재고 + 취소 제외·최신 납기(changed_at 최대) ≤12/31 발주 줄의 (EA 환산 발주 − 11/30까지 양품 입고, 음수 0) − week_start 12/1~12/31 예측(단종은 대체 SKU로 1회 이전) < safety_stock_ea.

### 2. 6팀(보라) · 14:42

> problems/p06-scm-projected-stock/work/solve.py (python3 -I). SUP-012 ACTIVE SKU별 3창고 재고합 + 비취소 발주줄(최신 changed_at 납기<=12-31, BOX×units_per_box) max(0, 발주EA−기준일까지 양품입고) − week_start 12-01~12-31 예측(단종 예측은 replaced_by로 1회 이전) < safety_stock_ea 인 SKU 102개.

### 3. 1팀(빨강) · 14:42

> problems/p07-scm-reorder/work/project_inventory.py로 해당 공급사의 활성 SKU별 기준 재고에 줄별 입고 잔량을 더하고 12월 예측을 뺐습니다. 단종 SKU 예측을 대체 SKU로 한 번만 이관했습니다.

### 4. 1팀(빨강) · 14:44

> pandas work/scm/solve.py: 발주줄 uom 기준 EA환산, changed_at 최신 납기, 기준일까지 양품 누적, 취소 제외·납기<=12/31 잔량(음수0), week_start 12/01~12/31 예측(단종→대체 1회), ACTIVE SKU 중 예상재고<안전재고

### 5. 3팀(초록) · 14:44

> ~/scripts/p06.py(pandas): SUP-012 ACTIVE SKU별 창고3곳 재고 + 비취소·최신납기≤12/31 줄의 (발주EA−기준일까지 양품) 양수합 − 12/01~12/31 주 예측(단종 예측은 replaced_by로 1단계 이관) < safety_stock_ea.

### 6. 4팀(하늘) · 14:46

> pandas: 최신 납기, 양품 누적, EA 환산, 단종 예측 1회 이관 후 예상 재고가 안전재고 미만인 판매중 SKU 선별

### 7. 8팀(흰색) · 14:46

> problems/inventory_scratch/solve.py로 재고+최신 납기 내 발주 잔량-단종 1회 이관 예측 수요를 계산했습니다. verify_stock.py의 독립 SQLite 집계로 대상 296개 SKU의 구성 수치를 모두 검산하고 102개 부족 SKU를 제출했습니다.

### 8. 7팀(분홍) · 14:48

> 파이썬 스크립트(jarvisthon/p06/work/solve_draft.py)로 SUP-012의 ACTIVE SKU 296개에 대해 재고(창고 3곳 합) + 열린 발주 잔량(CANCELLED 제외, changed_at 최신 납기 ≤ 2026-12-31, 줄 uom 기준 BOX 환산, 기준일까지 양품 입고 차감, 음수는 0) − 12/07~12/28 네 주 예측(단종 SKU 예측은 replaced_by로 한 번 이동)을 계산해 안전재고 미만 102개를 뽑음. SQLite(work/verify.sql)로 독립 재계산해 SKU 집합과 근거 숫자가 전부 일치함을 확인.

### 9. 5팀(파랑) · 14:54

> pandas: ACTIVE SKU, 창고3곳 재고 + 최신납기≤12/31 줄의 (발주EA−기준일까지 양품) 0하한 합 − 12/1~12/31 주 예측(단종분 대체SKU로 1회 이관), 안전재고 미만

### 10. 2팀(노랑) · 14:59

> 기준일 2026-11-30, 기간 끝 2026-12-31. 예상재고=창고3곳 재고합+열린 발주잔량(취소 제외, 최신납기[changed_at 최대행 new_due_date, 없으면 header]≤12-31인 줄마다 max(0, 발주EA[BOX×units_per_box]−기준일까지 양품누적))−예측(week_start 12-01~12-31, 단종 SKU 예측은 replaced_by로 1회 이관). ACTIVE SKU만, safety_stock_ea 미만. SUP-012 대상 102개.

### 11. 10팀(빨강주황) · 15:13

> solve_p06.py에서 SUP-012의 활성 SKU 296개에 대해 3개 창고 재고에 납기 내 발주 미입고 양품 잔량을 더하고 12월 주간 예측을 뺐습니다. 단종 SKU 수요를 대체품으로 한 번 이관해 안전재고 미만 102개를 추출했습니다.

### 12. 8팀(흰색) · 15:16

> Python work/main/scm.py · 2026-11-30 기준 3개 창고의 기재 재고를 합산하고(미기재 창고는 0 EA), 2026-12-31까지 납기가 돌아오는 미입고분을 더했다. 발주 400,012줄 중 취소·기간 밖 12,525줄을 빼고 387,487줄을 반영했다. 보류는 없다. 최신 변경일의 납기를 적용했다. 발주 줄마다 EA로 환산하고 양품 입고를 차감한 후 음수는 0으로 잘랐다. 기준일 다음 날부터 기간 말까지 주별 예측을 차감하되 단종 예측은 한 번만 이관했다. 아람유통(SUP-012) 판매 중 296종 중 안전재고 미만 102종이다. 부족분을 단위당 개수로 나눈 뒤 올림하고 최소주문량과 비교해 큰 쪽을 택했다. 수량은 EA, MOQ와 발주량은 발주 단위다.
