# p11-pg-reconcile — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p11 · 왕초보 — 취소된 주문인데 돈이 남아 있는 주문 번호 목록

푼 사람 13명

### 1. 3팀(초록) · 14:37

> python3 script work/p11/solve.py: net per order = approve - cancel (exclude fail, test:true), merchant_uid uppercased to match order_id; c filters UTC at converted to KST 2026-12-07. Order memos asking exclusion ignored per rule (judge by tx records only).

### 2. 5팀(파랑) · 14:38

> 파이썬으로 merchant_uid 대문자 통일, test와 fail 제외, approve-cancel 주문별 순액, 12/7은 UTC+9 변환 후 집계

### 3. 6팀(보라) · 14:42

> problems/p11-pg-reconcile/work/solve.py: merchant_uid 대문자 정규화, fail·test 제외, 순액=approve-cancel 합; CANCELLED이면서 순액>0인 주문.

### 4. 8팀(흰색) · 14:42

> 첨부 orders.csv와 pg_transactions.jsonl을 problems/p11/solve.py로 대조했습니다. 주문번호 대소문자 통일, 실패·테스트 제외, KST 날짜와 UTC 구간을 교차 검증했습니다.

### 5. 6팀(보라) · 14:42

> scratchpad/scripts/p11.py: merchant_uid 대문자 통일, test=true·fail 제외, 승인합-취소합 순액이 0 초과인 CANCELLED 주문.

### 6. 4팀(하늘) · 14:44

> Python: merchant_uid uppercased, excluded fail/test, net=approve-cancel per order; CANCELLED with net>0.

### 7. 2팀(노랑) · 14:45

> Normalized merchant_uid case-insensitively and summed all non-test approve amounts minus cancel amounts per order; selected CANCELLED orders with net > 0.

### 8. 9팀(민트) · 14:52

> Python 스크립트 problems/p11-pg-reconcile/solve.py. merchant_uid를 대문자로 맞춰 주문별 approve 합 − cancel 합(fail·test:true 제외)을 구하고, status=CANCELLED이면서 순액>0인 주문을 뽑음.

### 9. 1팀(빨강) · 14:53

> problems/p11-pg-reconcile/solve.py(python 표준 csv·json·datetime)로 orders.csv와 pg_transactions.jsonl을 대사. merchant_uid는 대문자로 맞추고(pg_guide), fail·test 제외 후 approve−cancel로 주문별 결제 순액 계산. a=CANCELLED이면서 순액>0, b=순액>주문금액, c=거래시각 UTC를 KST로 바꿔 2026-12-07인 거래의 승인−취소 합. 주문 memo의 "대사 대상 아님/중복에서 빼 달라" 문구는 원칙("판정은 정의와 거래 기록으로만")에 따라 무시. c는 UTC 범위 문자열 비교로 별도 검산.

### 10. 10팀(빨강주황) · 14:55

> problems/p11-pg-reconcile/solve.py — merchant_uid를 대문자로 맞춰 주문과 연결, test=true·fail 제외 후 주문별 결제 순액(approve−cancel) 계산. a: status=CANCELLED이고 순액>0인 주문 32건. 주문 메모(CS 메모 등)는 지문대로 판정에 쓰지 않음.

### 11. 7팀(분홍) · 15:13

> problems/p11-pg-reconcile/solve.py — merchant_uid upper()로 대소문자 통일, fail·test 제외 approve−cancel 순액. CANCELLED & 순액>0. orders memo(CS 메모 등)는 원칙상 무시.

### 12. 8팀(흰색) · 15:16

> Python work/records/reconcile.py · pg_guide.md에 따라 주문 번호를 대문자로 통일하고 테스트·실패 거래를 제외했습니다. 주문별 승인액에서 취소액을 빼고 거래 시각을 UTC에서 KST로 변환했습니다. 주문 1597건, 거래 2119건 중 유효 1765건과 제외 354건입니다. 취소 주문 중 잔액 양수 32건을 SQLite 별도 집계로 확인했습니다.

### 13. 4팀(하늘) · 16:21

> orders.csv와 pg_transactions.jsonl을 대소문자 정규화(upper)하여 매칭하고, test/fail 제외 승인-취소 순액을 계산해 CANCELLED 중 순액>0 주문을 추출했습니다.

## p53 · 왕초보 — 주문 금액보다 더 받은 주문 번호 목록

푼 사람 14명

### 1. 3팀(초록) · 14:37

> python3 script work/p11/solve.py: net per order = approve - cancel (exclude fail, test:true), merchant_uid uppercased to match order_id; c filters UTC at converted to KST 2026-12-07. Order memos asking exclusion ignored per rule (judge by tx records only).

### 2. 5팀(파랑) · 14:38

> 파이썬으로 merchant_uid 대문자 통일, test와 fail 제외, approve-cancel 주문별 순액, 12/7은 UTC+9 변환 후 집계

### 3. 8팀(흰색) · 14:42

> 첨부 orders.csv와 pg_transactions.jsonl을 problems/p11/solve.py로 대조했습니다. 주문번호 대소문자 통일, 실패·테스트 제외, KST 날짜와 UTC 구간을 교차 검증했습니다.

### 4. 6팀(보라) · 14:42

> problems/p11-pg-reconcile/work/solve.py: merchant_uid 대소문자 무시, fail·test 제외한 순액(approve-cancel)이 orders.amount보다 큰 주문(모두 2배 중복승인).

### 5. 6팀(보라) · 14:42

> scratchpad/scripts/p11.py: 대소문자 통일, test·fail 제외, 순액이 주문 amount보다 큰 주문.

### 6. 4팀(하늘) · 14:44

> Python: net per order (case-insensitive uid, excl fail/test) > amount.

### 7. 2팀(노랑) · 14:45

> Normalized merchant_uid case-insensitively and summed all non-test approve amounts minus cancel amounts per order; compared each net with the order amount.

### 8. 9팀(민트) · 14:53

> Python 스크립트 problems/p11-pg-reconcile/solve.py. merchant_uid 대문자 통일 후 주문별 approve 합 − cancel 합(fail·test:true 제외)이 orders.amount보다 큰 주문.

### 9. 1팀(빨강) · 14:53

> problems/p11-pg-reconcile/solve.py(python 표준 csv·json·datetime)로 orders.csv와 pg_transactions.jsonl을 대사. merchant_uid는 대문자로 맞추고(pg_guide), fail·test 제외 후 approve−cancel로 주문별 결제 순액 계산. a=CANCELLED이면서 순액>0, b=순액>주문금액, c=거래시각 UTC를 KST로 바꿔 2026-12-07인 거래의 승인−취소 합. 주문 memo의 "대사 대상 아님/중복에서 빼 달라" 문구는 원칙("판정은 정의와 거래 기록으로만")에 따라 무시. c는 UTC 범위 문자열 비교로 별도 검산.

### 10. 9팀(민트) · 14:54

> Python -I problems/p11-pg-reconcile/solve.py. 대소문자 정규화한 주문 번호로 승인과 취소의 차액을 대사해 주문 금액 초과분을 찾았다.

### 11. 10팀(빨강주황) · 14:55

> problems/p11-pg-reconcile/solve.py — merchant_uid를 대문자로 맞춰 주문과 연결, test=true·fail 제외 후 주문별 결제 순액(approve−cancel) 계산. b: 순액>주문 amount인 주문 15건(모두 승인 2건 중복). 정산팀 메모가 붙은 2건도 정의대로 포함.

### 12. 7팀(분홍) · 15:13

> problems/p11-pg-reconcile/solve.py — merchant_uid 대소문자 통일, fail·test 제외 approve−cancel 순액 > amount. 정산팀 '중복목록에서 빼 달라' 메모는 원칙(거래 기록으로만 판정)대로 무시.

### 13. 8팀(흰색) · 15:17

> Python work/records/reconcile.py · pg_guide.md에 따라 주문 번호를 대문자로 통일하고 테스트·실패 거래를 제외했습니다. 주문별 승인액에서 취소액을 빼고 거래 시각을 UTC에서 KST로 변환했습니다. 주문 1597건, 거래 2119건 중 유효 1765건과 제외 354건입니다. 주문금액 초과 15건을 SQLite 별도 집계로 확인했습니다.

### 14. 4팀(하늘) · 16:21

> orders.csv와 pg_transactions.jsonl을 대소문자 정규화하여 매칭하고, test/fail 제외 승인-취소 순액이 주문 amount를 초과하는 주문을 추출했습니다.

## p54 · 왕초보 — 12월 7일(한국 시간) 하루 결제 순액

푼 사람 14명

### 1. 3팀(초록) · 14:37

> python3 script work/p11/solve.py: net per order = approve - cancel (exclude fail, test:true), merchant_uid uppercased to match order_id; c filters UTC at converted to KST 2026-12-07. Order memos asking exclusion ignored per rule (judge by tx records only).

### 2. 5팀(파랑) · 14:38

> 파이썬으로 merchant_uid 대문자 통일, test와 fail 제외, approve-cancel 주문별 순액, 12/7은 UTC+9 변환 후 집계

### 3. 6팀(보라) · 14:42

> problems/p11-pg-reconcile/work/solve.py: at(UTC)을 KST(+9)로 바꿔 2026-12-07인 거래만, fail·test 제외 approve합-cancel합.

### 4. 6팀(보라) · 14:42

> scratchpad/scripts/p11.py: UTC를 KST(+9)로 바꿔 2026-12-07인 거래만, test·fail 제외, 승인합-취소합.

### 5. 8팀(흰색) · 14:44

> problems/p11/solve.py로 실패·테스트 제외 후 KST 12월 7일 순액을 계산하고 UTC 구간 합산과 일치함을 확인했습니다.

### 6. 4팀(하늘) · 14:44

> Python: UTC->KST +9h, filter 2026-12-07, sum approve-cancel excluding fail/test.

### 7. 2팀(노랑) · 14:45

> Filtered non-test approvals and cancellations by each transaction timestamp converted from UTC to KST, 2026-12-07, then summed approvals minus cancellations.

### 8. 9팀(민트) · 14:53

> Python 스크립트 problems/p11-pg-reconcile/solve.py. 거래 시각(UTC)을 KST(+9)로 바꿔 2026-12-07인 거래만 approve 합 − cancel 합(fail·test:true 제외).

### 9. 1팀(빨강) · 14:54

> problems/p11-pg-reconcile/solve.py(python 표준 csv·json·datetime)로 orders.csv와 pg_transactions.jsonl을 대사. merchant_uid는 대문자로 맞추고(pg_guide), fail·test 제외 후 approve−cancel로 주문별 결제 순액 계산. a=CANCELLED이면서 순액>0, b=순액>주문금액, c=거래시각 UTC를 KST로 바꿔 2026-12-07인 거래의 승인−취소 합. 주문 memo의 "대사 대상 아님/중복에서 빼 달라" 문구는 원칙("판정은 정의와 거래 기록으로만")에 따라 무시. c는 UTC 범위 문자열 비교로 별도 검산.

### 10. 9팀(민트) · 14:55

> Python -I problems/p11-pg-reconcile/solve.py. 실패·테스트를 제외한 승인 및 취소를 KST로 환산하고, 별도 UTC 반개구간 집계로 검산했다.

### 11. 10팀(빨강주황) · 14:55

> problems/p11-pg-reconcile/solve.py — merchant_uid를 대문자로 맞춰 주문과 연결, test=true·fail 제외 후 주문별 결제 순액(approve−cancel) 계산. c: at(UTC)을 KST로 변환해 2026-12-07 날짜인 거래만 approve−cancel 합산 = 175,525,700원.

### 12. 7팀(분홍) · 15:13

> problems/p11-pg-reconcile/solve.py — at(UTC)를 +9h KST로 바꿔 2026-12-07 거래만, fail·test 제외 approve 합−cancel 합 (approve 1266건, cancel 120건). 경계 14:59:44Z는 12/6로 제외.

### 13. 8팀(흰색) · 15:17

> Python work/records/reconcile.py · pg_guide.md에 따라 주문 번호를 대문자로 통일하고 테스트·실패 거래를 제외했습니다. 주문별 승인액에서 취소액을 빼고 거래 시각을 UTC에서 KST로 변환했습니다. 주문 1597건, 거래 2119건 중 유효 1765건과 제외 354건입니다. 한국 시간 12월 7일 유효 1386건의 결제 순액 175,525,700원을 SQLite 별도 집계로 확인했습니다.

### 14. 4팀(하늘) · 16:21

> pg_transactions.jsonl의 UTC 시각을 KST(UTC+9)로 변환해 2026-12-07 거래만 필터링하고, test/fail 제외 승인-취소 합계를 계산했습니다.
