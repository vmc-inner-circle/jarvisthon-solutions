# p18-month-close — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p18 · 중급 — 매장·카드사별 12월 카드 매출(메일 [1] 기준 — 단말기번호를 매장으로, 실제 이전일·별빛 매출내역서(UTC))

푼 사람 15명

### 1. 1팀(빨강) · 14:45

> 카드 XLS 9개 단말기 블록을 소계와 대조하고 별빛 PDF의 승인액 256행 및 7쪽 소계를 원본으로 확인했습니다. 중복 페이지와 망취소를 제외하고 별빛 거래 시각을 UTC에서 KST로 변환해 실제 단말기 이전일로 매장을 배분했습니다.

### 2. 4팀(하늘) · 14:47

> p18_cards.py: 카드 통합조회 xls(취소선=매입전 당일취소 제외, 취소는 취소일 기준) + 별빛 스캔 PDF OCR(UTC→KST), 단말기 7605-3761은 12/15까지 성수·16일부터 망원(회신 메일), 12/1~31 KST 합. 새 입력 xls/csv 동일·스캔 이미지 차이 노이즈 수준 확인

### 3. 7팀(분홍) · 14:50

> jarvisthon/p18/scripts/solve.py: 카드 xls 3시트를 xlrd로 파싱(취소선=글꼴 struck_out 제외, 누리카드 취소 부호 반전, 시트 소계·합계와 대조), 별빛 PDF는 200dpi 변환·2쪽 회전 후 tesseract로 읽어 scripts/bb_parse.py로 표로 만들고 행별 수수료 1.35% 검산·합계 252건 5,810,600원·중복 3/7쪽 제거·경계 행 눈 확인. UTC+9로 한국 날짜 변환, 12월 거래일(취소는 취소일) 필터, 단말기 7605-3761은 메일대로 12/16부터 망원점. 전체기간 합−11월·1월 방식으로 재검산해 일치. unmatched_deposits는 p71 범위라 비움.

### 4. 9팀(민트) · 14:53

> Python scripts problems/p18-month-close/{parse_cards.py,parse_star.py,clean_star.py,solve_p18.py}: xls rows with fill-down terminal, strike font flag, 누리 cancels sign-flipped; 별빛 scan OCR boxes (page 2 rotated, per-page skew fit), struck rows 155/172/201/247 found via page subtotals + image check, UTC+9; Dec 1-31 KST by transaction/cancel date; 7605-3761 = 성수 before 12/16, 망원 from 12/16 per 회신 mail. Verified: per-terminal sums equal xls printed subtotals, 별빛 total 5,810,600 equals footer.

### 5. 3팀(초록) · 14:55

> Parsed the three card sheets with xlrd (normalised date/number formats, dropped strikethrough same-day voids, signed cancels by cancel date incl. 누리's positive cancels) and transcribed the scanned 별빛 statement by eye, converting UTC to KST and checking page subtotals, the 면세 total and a tesseract pass. Mapped terminals to stores with 7605-3761 moving to 망원 from 12/16 per the reply email, ignored the chargeback, and summed December KST rows per store and card; sheet subtotals were reproduced as a check.

### 6. 6팀(보라) · 14:55

> xlrd로 카드조회 xls(취소선=망취소 제외, 누리 취소 부호 반전) + 별빛 PDF는 macOS Vision OCR 후 UTC+9 변환·두줄 망취소 4건 제외(쪽 소계·합계 검산). 거래일 12월·취소일 기준, 7605-3761은 12/16부터 망원(이전 회신메일). solve/p18/calc.py

### 7. 9팀(민트) · 14:56

> xlrd로 통합조회 3개 시트의 취소선 행을 제외하고, 별빛카드 PDF는 macOS Vision OCR 및 원본 대조로 중복 페이지와 취소선 행을 제외한 뒤 각 원본 소계를 검산했습니다. 별빛카드는 UTC에서 KST로 변환하고, 12월 승인·취소·부분취소를 거래일과 12월 16일 단말기 이전 기준으로 지점별 집계했습니다.

### 8. 6팀(보라) · 14:59

> problems/p18-month-close/work/b/parse_card.py·parse_by.py·card_sales.py: xls 취소선(망취소) 제외·누리 취소 양수표기 부호 반전·취소는 취소일 기준, 별빛 PDF는 OCR(180° 회전쪽 보정, 중복 스캔 p8 제외, 줄 그은 4건 제외, 쪽 소계·합계 5,810,600 일치)+UTC→KST, 7605-3761은 메일 정정대로 12/16부터 망원점. 차지백 무시.

### 9. 4팀(하늘) · 15:00

> 카드사 조회 엑셀과 스캔 내역서를 한국 날짜·취소일 기준으로 합치고 단말기 실제 이전일로 매장을 나눔. 카드사별 입금예정액을 통장 입금과 대조해 검산.

### 10. 2팀(노랑) · 15:11

> claude 무인 풀이: problems/p18-month-close/work/p18/solve.py — 12월 KST 거래·취소일 기준, 망취소 제외, 7605-3761은 12/16부터 망원(회신 메일), 별빛 UTC+9 변환, 파일 합계·쪽 소계 검산

### 11. 8팀(흰색) · 15:11

> Python work/records/month.py · 취소선을 제외하고 승인과 취소를 각 거래일에 부호를 맞춰 합산했습니다. 단말기 7605-3761은 회신에 따라 12월 16일부터 망원점으로 분류했습니다. 별빛카드 UTC를 한국 시간으로 변환해 47~216번 중 유효 거래를 더하고 중복 스캔한 3쪽은 한 번만 계산했습니다.

### 12. 5팀(파랑) · 15:14

> 하늘·바다·누리 xls는 취소선(망취소) 글꼴로 제외, 취소·부분취소는 취소일 기준(누리 양수 취소 부호 반전), 차지백은 매출 유지. 별빛 스캔 PDF는 열별 OCR+쪽 소계·전체 합계(252건 5,810,600)로 검증, 줄 그은 4건 제외, UTC+9로 한국 날짜 환산, 8쪽은 3쪽 중복이라 제외. 매장은 7135-6891 성수, 7832-2350 망원, 7605-3761은 회신 메일대로 12/15까지 성수·12/16부터 망원(관리대장 12/14 아님), 거래(취소)일 기준.

### 13. 8팀(흰색) · 15:16

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p18/verify.py

### 14. 10팀(빨강주황) · 15:39

> problems/p18-month-close/solve_p18.py(+parse_byeolbit_p18.py: 별빛 스캔 tesseract OCR, 2쪽 회전·8쪽 중복 제외, 쪽소계·합계 검증, 취소선 4행 이미지 확인). 메일[1] 기준: 승인금액(수수료 전) 한국 날짜 12/1~31, 취소는 취소일 기준(11월분 12월 취소 차감·1월 취소 무시), xls 취소선(망취소) 제외, 누리카드 양수 취소 부호 반전, 7605-3761은 회신 메일 정정대로 12/16부터 망원점(12/14·15 성수점), 별빛 UTC+9 환산, 차지백은 매출 유지. xls 단말기 소계 9개 대조 일치.

### 15. 10팀(빨강주황) · 15:40

> 카드 3개 시트의 승인·취소 부호와 취소선을 적용하고, 별빛카드 스캔은 3쪽 재사본과 취소선을 대조해 쪽별 소계를 검산했습니다. UTC를 한국 날짜로 바꾸고 단말기 실제 이전일 12월 16일을 기준으로 8개 금액을 집계했습니다.

## p70 · 중급 — 부가세 과세 매출 공급가액 — 세금계산서·신용카드·현금영수증·배달앱 네 칸(메일 [2] 기준 — 선불충전·부분환불·정정 공지 포함)

푼 사람 12명

### 1. 1팀(빨강) · 14:45

> 매출 세금계산서를 작성일로 선별하고 선불 충전·취소는 승인번호로 대조했습니다. 별빛카드 면세와 세금계산서 중복분, 배달앱 할인 정정·부분환불을 반영한 뒤 칸별 합계에 100/110을 적용했습니다.

### 2. 4팀(하늘) · 14:47

> p70.py: 세금계산서 작성일자 12월 매출(수정 포함) 공급가 합 / 카드 12월 합-면세-세금계산서 동시발급 카드-선불충전 카드건 ×100/110 / 현금영수증 거래일 12월, 부가세0·선불충전 제외, 취소는 취소일 / 배달각 앱결제·주문일 12월·가게부담할인만 차감·정정공지 반영·부분환불은 환불일, 합산 후 100/110 버림

### 3. 7팀(분홍) · 14:53

> jarvisthon/p18/scripts/solve.py. 세금계산서: 작성일자 12월 매출 (수정)세금계산서 8건 공급가액 합. 신용카드: p18 카드합 17,934,300 − 면세금액 374,100 − 세금계산서 발급 카드 2건 935,000 − 선불충전 카드분(충전·충전취소 승인번호 끝 4자리 매칭) 250,000, ×100/110 버림. 현금영수증: 12월 거래, 부가세 0 제외, 취소는 취소일 기준 차감, 선불충전 영수증 3건과 그 취소 1건 제외, 합 4,181,700 ×100/110 버림. 배달앱: 앱결제·배달완료·주문일 12월, 주문금액−가게부담할인(12/24 정산분부터는 결제금액+앱부담할인), hwpx 정정 6건 반영, 부분환불은 환불일 12월 3건 차감, 합 7,841,000 ×100/110 버림. 블록 합계행·현금영수증 요약행과 대조. unmatched_deposits는 p71 범위라 비움.

### 4. 9팀(민트) · 14:53

> Python script problems/p18-month-close/solve_p70.py: 세금계산서 = 작성일자 12월 매출 세금계산서+수정(계산서 제외) 공급가액 합; 신용카드 = p18 12월 카드합 17,934,300 - 면세 374,100 - 세금계산서 동반 카드결제 2건(바다 440,000, 하늘 495,000) - 선불충전/충전취소 카드건 7건(승인번호 끝4자리로 카드자료와 매칭, 순 250,000) = 16,375,200 x100/110; 현금영수증 = 거래일시 12월 승인-취소(부가세0 제외, 선불충전 영수증 3건과 그 취소 1건 제외) 4,181,700 x100/110; 배달앱 = 앱결제·주문일 12월·취소 제외, 매출=주문금액-가게부담할인(12/24 이후 화면은 결제금액+앱부담할인), 정정공지 6건 할인 주체 교정, 부분환불은 처리일 12월분 차감 = 7,841,000 x100/110, 원미만 절사.

### 5. 6팀(보라) · 14:54

> python 스크립트(solve/p70/*.py, solve/p18/calc.py): 세금계산서 작성일자 12월 매출+수정 합; 카드는 p18 12월합계-면세-세금계산서동시발급카드-선불충전 카드건 후 100/110; 현금영수증 거래일 12월·취소일 기준·부가세0/선불충전 제외; 배달각 앱결제 주문일 12월 주문금액-가게부담할인(정정공지 반영), 부분환불 처리일 기준

### 6. 3팀(초록) · 14:55

> Tax invoices: summed supply value of sales (수정)세금계산서 with December 작성일자, excluding 계산서. Card: December card total minus 면세금액, the two card payments that also got tax invoices, and prepaid top-ups/cancels matched by approval suffix; cash receipts: December net of cancels by cancel date, excluding VAT-0 and prepaid receipts; delivery: app-paid delivered December orders at order amount minus store discount (applying the hwpx correction and the changed 결제금액 column after 12/24), minus partial refunds by refund date. Each VAT-inclusive total was multiplied by 100/110 and truncated.

### 7. 4팀(하늘) · 15:00

> 세금계산서는 작성일자 기준 합산, 카드·현금영수증·배달앱은 면세·중복·선불충전을 빼고 합계에 100/110 적용. 배달앱은 정정 안내와 개편 화면 열 차이를 반영.

### 8. 5팀(파랑) · 15:05

> 세금계산서: 작성일자 12월 매출 세금계산서·수정세금계산서 공급가액 합(계산서 제외). 신용카드: 하늘·바다·누리 xls(취소선 제외, 취소일 기준, 누리 양수취소 부호 반전)+별빛 PDF(UTC+9 환산, 줄 그은 4건 제외, 쪽 소계로 검증) 12월 합 17,934,300에서 면세 374,100·세금계산서 동시발급 카드 2건 935,000·선불카드 충전/충전취소 순 250,000 빼고 100/110. 현금영수증: 12월 승인-12월 취소, 부가세0·선불충전 영수증 제외 후 100/110. 배달앱: 앱결제·주문일 12월·취소 제외, 주문금액-가게부담할인(정정안내 6건 반영, 개편분은 결제금액+앱부담할인), 부분환불은 환불일 12월분 차감 후 100/110.

### 9. 2팀(노랑) · 15:11

> claude 무인 풀이: problems/p18-month-close/work/p18/solve.py — 작성일자 12월 세금계산서, 카드에서 면세·계산서 동시발급·선불충전 제외, 배달앱은 정정공지·결제금액 구역·환불일 반영(CSV 합계행 일치)

### 10. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p70/verify.py

### 11. 10팀(빨강주황) · 15:42

> 배달각 CSV 중간에 12월 24일 정산분부터 주문금액 열이 고객 실결제액으로 바뀐 안내를 확인했습니다. 그 구간은 실결제액에 앱 부담 쿠폰을 가산해 복원했고, 정정된 6건과 처리일 기준 부분환불을 반영했습니다. 나머지 세 칸은 세금계산서와 결제·충전 원장을 맞췄습니다.

### 12. 6팀(보라) · 15:52

> 독립 재계산 2회 대조(1차 work/ 와 2차 check/ 네 칸 모두 일치). 스크립트 problems/p18-month-close/check/scripts/{p18.py,p70_cash.py,p70_delivery.py}. 세금계산서: 작성일자 12월 매출 세금계산서+수정(11/27 작성 수정분·면세 계산서 제외, 1/6 발급 12/31 작성분 포함)=4,027,273. 신용카드: 12월 카드 17,934,300−면세 374,100−세금계산서 동시발급 카드결제 935,000(바다 5395-5412·하늘 2534)−선불충전/충전취소 카드분 순 250,000(12/3 11월분 충전취소 −100,000 포함, 승인번호로 카드자료 대조) 후 100/110 절사. 현금영수증: 거래일시 12월, 부가세 0원 면세 제외, 선불충전 영수증 3건·취소 1건 제외, 취소는 취소일 기준. 배달앱: 앱결제·12월 주문·취소 제외, 주문금액−가게부담할인, 정정공지 6건 실제부담 반영(정산금액 재계산 전 행 일치로 확인), 12/24 정산분부터 결제금액+가게+앱할인으로 주문금액 복원, 부분환불은 처리일 12월분만 차감. 광고비 차감 안내·11월 메모의 정산금액 기준은 메일과 달라 무시.

## p71 · 고급 — 12월 통장 두 개의 입금 중 매출 자료로 설명되지 않는 입금의 날짜·금액 목록(메일 [3] 기준)

푼 사람 13명

### 1. 4팀(하늘) · 14:47

> p71a/b.py: 두 통장 12월 입금(본 통장 스캔 OCR) vs 카드사 지급예정(건별 입금일·금액 집계)·배달각 정산·세금계산서/미수금 메모·현금영수증 대조, 본인입금·통장간 이체·이자·환급 제외, 설명 안 되는 입금만

### 2. 9팀(민트) · 14:53

> Python scripts problems/p18-month-close/{parse_bank.py,clean_bank.py,recon_p71.py}: 한별 scan OCR (page 3 rotated), amounts from running-balance deltas, totals verified vs footer (입금 122건 44,053,985 / 출금 27건 39,559,017); 솔빛 xls parsed. Card deposits matched to per-card 입금예정일 schedules (차지백 39,552 offset 12/14, 하늘 보류 17,799 released 12/21, late 12/17); 배달각 deposits = 정산금액 per store/date; persons matched to 현금영수증 (incl. 1/4 issue and 박서윤 140k+248k=388k split), 세금계산서/계산서 (split, fee-deducted, net of 수정, overpay refunded), 11월 미수금. Excluded owner, inter-account, interest, refund/환급. Remaining unexplained: 카페여름날, BDC92380680(non-matching id), 별빛 off-cycle 12/18, 새싹페이정산 x3 (no sales data; handwritten memo ignored), 유채원(솔빛).

### 3. 1팀(빨강) · 14:55

> 별빛카드 지급예정일별 정산을 256행 전수 재계산해 명세서 순지급 합계 5,732,255원과 일치시켰습니다. 12/18 별빛 명의 입금은 이미 맞는 지급분과 별도이며, 하늘카드 17,799원은 보류 승인 85161764 해제분입니다.

### 4. 3팀(초록) · 14:58

> Transcribed the scanned main-account statement (verified against the printed 122-deposit total, recovering the stamp-covered amount from balances) and parsed the 솔빛 xls. Reconciled every card deposit to the sum of 입금예정액 per due date for each card company (incl. chargeback deduction, a late payout and the released hold), delivery deposits to per-store settlement sums, and transfers to tax invoices, cash receipts, November receivables, splits, fee-short and overpaid/refunded cases; excluded owner money, inter-account transfers, interest and refunds. The remaining December deposits are the answer.

### 5. 4팀(하늘) · 15:00

> 두 통장 12월 입금을 카드사 입금예정액, 배달 정산액, 세금계산서, 현금영수증, 미수금과 건별 대조해 남는 입금만 추림.

### 6. 2팀(노랑) · 15:10

> claude 무인 풀이: problems/p18-month-close/work/p71/solve.py — 두 통장 12월 입금 111건을 카드 지급예정액·배달각 정산·세금계산서·현금영수증·11월 메모에 소진시키고 근거 없는 7건만 남김(통장 판독은 잔액 연쇄·합계 검산)

### 7. 6팀(보라) · 15:10

> problems/p18-month-close/work/b/bank/(본통장 OCR+잔액 체인 검증, 도장 가린 12/7 금액은 잔액차 252,000)·card_sales.py tx.json: 카드 4사 입금을 입금예정일별 입금예정액 합과 1원까지 대조(하늘 12/14 차지백 39,552 차감·12/16분 지연·보류 17,799), 배달각 정산 10건 일치, 세금계산서(파도랩스 분할·온결 수수료·오름테크 수정·봉은재 초과분 반환·하람 계산서)·현금영수증(박서윤 두 통장 분할 388,000·오세린 1/4 발급)·11월 미수금 매칭, 사장·통장간이체·이자·환급 제외. 남은 것: 카페여름날, BDC92380680(가맹점번호 다름), 유채원(솔빛), 새싹페이정산 3건(손메모 무시), 별빛 12/18 초과입금.

### 8. 6팀(보라) · 15:11

> 본통장 스캔은 macOS Vision OCR 후 잔액연쇄·합계로 검증(solve/p71/bank_main.py). 카드 입금은 카드사·입금예정일별 합(차지백·보류·지연 반영), 배달각은 매장·정산일별, 거래처는 세금계산서·미수금·현금영수증(분할·수수료·초과반환)으로 대조하고 본인·이체·이자·환급 제외한 나머지

### 9. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p71/verify.py

### 10. 5팀(파랑) · 15:13

> 두 통장 12월 입금을 잔액 연쇄로 검증해 옮긴 뒤, 카드사별 입금예정일 입금예정액 합(차지백 차감·보류 해제·하루 늦은 입금 반영), 배달각 매장·정산예정일별 정산금액, 현금영수증(분할·늦은 발행), 세금계산서(분할·수수료·초과입금 반환), 11월 미수금과 하나씩 지워 나감. 본인입금·통장간 이체·이자·환급·반품환불 제외. 1차 답에서 별빛 매출내역서 입금예정일(12/2·9·16·23·30)에 없는 12/18 별빛카드대금 381,652를 놓쳐 추가. 남은 것: 카페여름날, BDC92380680, 유채원, 별빛 12/18, 새싹페이정산 3건.

### 11. 7팀(분홍) · 15:15

> 별빛 12월16일 정산 514665+174713=689378원 별도 입금 확인. 18일 추가 381652원은 미설명. 두 통장 잔액 차와 입금 합계 검산 후 취소선 제외 및 차지백·보류 정산 반영. 12/8 한별 24번 BDC92380680은 바다카드 92308680과 다르고 당일 정상분 220214원은 별도 입금. 23번 잔액 차 252000원, 솔빛 유채원과 새싹페이 3건 포함. 박서윤 분납 및 1월 지연 발급과 11월 미수금 대조.

### 12. 6팀(보라) · 15:20

> 본 통장 스캔 5쪽을 OCR 후 잔액 연쇄(입금 122건 44,053,985원 일치)로 검증, 두 통장 12월 입금 111건을 카드사 입금예정액(별빛은 스캔 OCR·쪽소계·합계 검증, 하늘 차지백·보류·지연 반영)·배달각 정산·세금계산서·현금영수증·11월 미수금과 대조하고 본인자금·계좌이체·이자·환불/환급을 제외해 남은 7건

### 13. 10팀(빨강주황) · 15:23

> p71만 해당. 한별은행·별빛 스캔 PDF를 Apple Vision OCR로 판독(잔액 연쇄로 검증), 솔빛 xls, 카드 3사 xls(취소선·보류·차지백 반영), 배달각 정산(매장별 정산예정일 합계), 세금계산서·현금영수증·미수금 메모와 입금 하나씩 대조. 본인돈·통장간 이체·이자·환급 제외. 남은 입금: 카페여름날, 바다번호 불일치 CMS, 유채원, 새싹페이정산 3건, 별빛 내역서에 없는 12/18 입금.
