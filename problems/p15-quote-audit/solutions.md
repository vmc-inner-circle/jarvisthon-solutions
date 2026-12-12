# p15-quote-audit — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p15 · 중급 — 금액이 틀리게 발행된 견적서의 견적번호

푼 사람 13명

### 1. 1팀(빨강) · 14:44

> problems/p15-quote-audit/work/solve_quotes.py에서 64개 문서의 식별·시각·정정을 대조해 유효한 견적 60개를 확정했습니다. 고객 메일/발주서 기준 단가·등급·90일 주문·급행 및 절사를 재계산하고, 스캔 합계·정정인·가림 복원을 검증했습니다.

### 2. 6팀(보라) · 14:50

> problems/p15-quote-audit/work/v2/solve.py — 메일(KST 변환·최종 정정값)·발주서 이미지·스캔/사진 견적서를 직접 판독해 유효 견적(최신 발행본·정정 메일·정정인 반영) 정리, 단가판=첫 요청일, 등급=발행일(취소선 제외), 재구매 90일·30만, 급행 최대수량, 11/16 탁상달력 단가정정, 협력사 가동일·11/20·12/11 휴무·15시 규칙·제주 +2일로 납기 산정.

### 3. 9팀(민트) · 14:53

> Python script problems/p15-quote-audit/solve.py: OCR (macOS Vision) of scans + visual check of totals/stamps/handwritten corrections/torn cells; requests hand-read from all mails (final content before valid issue time, KST); price edition by first mail date, 11/13 price fix from 11/16 issues, grade by issue date (struck rows dropped), express caps, repurchase 90d+300k, rounding per rules; issued amount per rule 7 (latest reissue vs correction mail by time). Wrong = issued != recomputed.

### 4. 4팀(하늘) · 14:53

> 메일 최종 요청과 단가표·등급이력·주문이력으로 60건 합계를 규정대로 다시 계산하고, 유효본·정정 메일 기준 발행 금액과 대조

### 5. 7팀(분홍) · 14:54

> 글자 PDF 25건은 pdftotext, 스캔 37쪽·사진 2장과 발주서 19장은 눈으로 판독(숫자는 tesseract OCR로 교차 확인)해 견적 60건 표를 만들고, 메일 104통을 문의번호별 KST 시간순으로 읽어 발행 시점의 최종 요청을 확정. jarvisthon/p15/work/calc.py가 단가표 판(첫 요청일)·단가 정정(11/16 발행분부터)·등급(발행일)·재구매(90일, 30만 원)·급행(최대 수량)·끝자리 규칙으로 올바른 합계를 계산하고, 규정 7절(재발행 최신본, 고쳐 쓴 금액, 정정·재정정 메일, 찢긴 칸 복원)로 정한 발행 금액과 비교. 60건 중 47건이 원 단위까지 일치, 다른 13건은 각각 원인(정정 메일 오류, 급행 수량 초과, 수량 정정 미반영, 등급·재구매·단가 판·구간 오류, 합계 오기)을 확인.

### 6. 2팀(노랑) · 14:55

> problems/p15-quote-audit/solve_p15.py — 유효 견적서(재발행은 가장 늦은 장)의 발행 금액을 텍스트 PDF 추출·스캔 OCR·육안으로 읽고 규정 7절(정정인·PDF 수정액·찢김/가림 복원·정정 메일과 재발행의 시각 비교)을 적용한 뒤, solve.py로 계산한 올바른 합계(p66 PASS)와 다른 견적번호를 뽑음.

### 7. 3팀(초록) · 14:56

> Read all 25 text PDFs, 37 scanned pages (including upside-down, torn, stamped and redacted share copies) and 2 photos, plus every customer mail and attached purchase order, and built each quote final request. Recomputed each total by the rules (price-list edition by first-request date in KST, the 11/16 price correction, grade on issue date ignoring struck rows, rush eligibility, repurchase 90-day/300k test, truncation steps). Determined the issued amount per rule 7 (latest reissue, in-PDF/handwritten corrections, correction and re-correction mails, reconstruction of hidden totals) and listed the quotes where issued differs from correct.

### 8. 9팀(민트) · 15:00

> 스캔·사진 39장과 첨부 발주서 19장은 그림으로 받아 적고, PDF 25건은 pdftotext(겉에 고쳐 쓴 금액은 화면으로 확인). 견적번호별로 발행일시가 가장 늦은 장을 유효본으로 정하고, 견적서와 정정 메일 중 더 늦은 쪽 금액을 발행 금액으로 삼음(가려진·찢긴 합계는 공급가액+부가세 또는 소계·할증·할인으로 되살림). 발행 시각까지 받은 고객 메일의 최종 요청, 첫 요청일 기준 단가표 판, 11/16 탁상달력 단가 정정, 발행일 기준 등급(취소선 제외), 재구매 90일, 급행 최대 수량, 회사 휴무(11/20·12/11)와 다솜판촉 가동일, 15시 규칙·제주 배송·오전 납기로 다시 계산. 스크립트: problems/p15-quote-audit/quotes.py·calc.py·base.py

### 9. 5팀(파랑) · 15:09

> 60건 견적서(텍스트PDF·스캔·사진)를 눈으로 판독해 유효본·정정메일로 발행금액을 정하고, 고객 메일 최종내용·단가표 판(첫 요청일)·탁상달력 정정단가·등급이력(발행일, 취소선 제외)·급행 한도·재구매(주문이력 90일, 30만원)로 규정 2절대로 재계산해 다른 건을 추림

### 10. 8팀(흰색) · 15:13

> p66 정답 totals(work/solve.py, PASS)와 유효 견적서 발행금액 비교: PDF 표시값·손정정·재발행 최신본, 정정메일(시각 비교, 재정정), 찢김/직인 가림은 공급가액+부가세 또는 소계·할인으로 복원.

### 11. 8팀(흰색) · 15:15

> 견적 규정 및 공식 첨부를 재대조했습니다. 최초 메일 60건의 80개 품목행을 전수 비교해 VQ-2611-501 머그컵500개, VQ-2611-553 볼펜2000개 누락을 복원한 뒤 problems/p15/scratch/build_answers.py로 재계산했습니다. 복원 근거는 requests/verified_omissions.json입니다.

### 12. 8팀(흰색) · 15:16

> work/records/fix/p15.py로 60건을 재검산하고 규정 7절에 따라 PDF를 렌더링해 판독했다. VQ-2611-285의 덮어쓴 최종 합계 4,071,670원이 공급가액과 세액의 합에 일치하므로 불일치 목록에서 제외했다.

### 13. 10팀(빨강주황) · 15:34

> 고객별 최초 문의와 발주서, 마지막 유효 견적 및 정정 메일을 대조했습니다. 60건의 품목별 구간 단가와 적용일, 급행 한도, 유효 고객등급, 출고 이력에 따른 재구매 할인, 공급가액·부가세의 10원 절사를 반영해 실제 발행 합계와 다른 13건을 추렸습니다.

## p66 · 초급 — 견적서 60건 전부의 올바른 합계금액(견적번호 → 원)

푼 사람 12명

### 1. 4팀(하늘) · 14:53

> 메일 최종 요청, 첫 요청일 기준 단가표 판, 발행일 기준 등급, 급행·재구매 조건을 스크립트로 적용해 60건 합계 계산. 발행 금액과 47건 일치로 검산

### 2. 2팀(노랑) · 14:53

> problems/p15-quote-audit/solve.py — 메일 104통·발주서 이미지 19장을 읽어 문의별 최종 요청(품목·사양·수량·급행)을 표로 옮기고, 견적서 64장(텍스트 PDF, 스캔·사진 육안)에서 유효 발행일시·문의번호를 확인. 단가표 판(첫 요청일), 정정단가(11/16 발행분부터), 등급이력(발행일, 취소선 제외), 재구매(주문이력 90일·30만원), 급행 가능 수량을 규정 2절 순서로 계산. 발행 견적서 금액과 대조해 46건 일치, 14건은 발행본 오류 원인 확인.

### 3. 9팀(민트) · 14:53

> problems/p15-quote-audit/solve.py: per-quote recompute from final pre-issue mail content (KST), price edition by first mail, 11/16 calendar price fix, grade by issue date, express caps, repurchase rule, 10-won floors; same script as p15 (PASS).

### 4. 6팀(보라) · 14:53

> problems/p15-quote-audit/work/v2/solve.py — 고객 최종 메일 내용(KST)·발주서로 품목 확정, 단가판=첫 요청일(11/1 KST 경계), 11/16부터 탁상달력 기본형 500~999 3,560 정정, 등급=유효 견적 발행일(취소선 제외), 급행 최대수량, 재구매 90일·30만 조건, 2절 순서·끝자리 버림으로 계산(p15 PASS로 검증됨).

### 5. 3팀(초록) · 14:53

> Python ~/jarvisthon/work/p66/calc.py: parsed mails (KST), attachments/scans read visually, xls price/grade (strikethrough excluded), CSV orders; applied rules 2-3 w/ valid (latest) invoice date; cross-checked against issued invoices

### 6. 1팀(빨강) · 14:55

> Python 스크립트 work/p15/solve.py + data.py(메일·발주서 눈으로 전사, 스캔은 tesseract+이미지 확인). 첫 요청일로 단가표 판 결정, 11/16 이후 발행분 탁상달력 정정단가, 등급은 발행일 기준(취소선 제외), 재구매 90일/출고완료, 급행 상한, 재발행·정정메일 반영, 발행본 합계와 대조해 검증.

### 7. 8팀(흰색) · 15:11

> Python work/records/quotes.py · 문의 메일과 첨부 발주서를 한국 시각 순으로 읽어 최종 품목을 정리했습니다. 단가표 판은 첫 요청일, 등급과 11월 16일 이후 정정 단가는 최종 발행일을 기준으로 골랐습니다. 급행 가능 여부를 확인하고 할증, 등급 할인, 90일·30만원 기준 재구매 할인, 공급가액과 부가세의 10원 미만 버림을 순서대로 적용했습니다.

### 8. 8팀(흰색) · 15:11

> PDFKit(swift)로 PDF 텍스트 추출·렌더, 스캔·사진·발주서는 육안 판독, 메일은 KST로 파싱 → problems/p15-quote-audit/work/data.py에 견적별 최종 요청 정리 → work/solve.py로 계산(단가판·정정단가·등급·급행·재구매·끝자리 규칙, 재발행은 최신본)

### 9. 5팀(파랑) · 15:12

> p15·p67을 통과한 같은 계산(단가표 판·수량 구간·등급/재구매 할인·급행 할증·정정 메일 반영)으로 60건 올바른 합계금액을 산출.

### 10. 8팀(흰색) · 15:15

> 견적 규정 및 공식 첨부를 재대조했습니다. 최초 메일 60건의 80개 품목행을 전수 비교해 VQ-2611-501 머그컵500개, VQ-2611-553 볼펜2000개 누락을 복원한 뒤 problems/p15/scratch/build_answers.py로 재계산했습니다. 복원 근거는 requests/verified_omissions.json입니다.

### 11. 10팀(빨강주황) · 15:20

> 이전 시도와 달라진 점: 주문이력.csv의 사업자번호가 일부 하이픈 없는 형식(7552118629)이라 재구매 할인 매칭이 누락된 버그 수정(숫자만 비교). 영향 건 478,625,715,141,727,682. 스캔 본문 대조로 발행 금액과 교차 검증(727,478,625 일치). work/calc.py+run.py

### 12. 7팀(분홍) · 15:39

> problems/p15-quote-audit/work/solve.py — 글자 PDF(pdftotext)+스캔 판독(work/scan_*.json, 서브에이전트가 이미지 판독)으로 견적번호별 유효 발행본(가장 늦은 발행일시) 확정. 메일 104통·발주서 19장을 work/inquiries.py로 문의별 이벤트 정리(KST), 발행시각까지의 최종 요청으로 계산. 단가판은 첫 요청일 기준, 11/16 이후 발행분 탁상달력 기본형 500~999 3,560 정정, 등급은 발행일 기준(취소선 제외), 재구매는 주문이력 출고완료 90일·30만원, 급행 최대수량 검사, 규정 2절 순서·끝자리 버림.

## p67 · 초급 — 고객이 요청한 납기를 규정상 맞출 수 없는 견적서의 견적번호

푼 사람 13명

### 1. 4팀(하늘) · 14:53

> 발행 시각 15시 규칙, 자체·외주 가동일, 제주 배송, 오전 납기, 요일 표현을 반영해 도착일을 계산하고 희망 납기와 비교

### 2. 9팀(민트) · 14:53

> problems/p15-quote-audit/solve.py: delivery = valid issue (15:00 rule -> next business day) + base/express days on maker calendar (company days; 외주 partner days incl. 11/20 on, 11/26-27 off, 11/28 Sat on, 12/11 off), arrival next business day (+2 for Jeju/mail override), 오전 -> previous business day, weekday phrases from KST mail week; holidays 11/20, 12/11 (12/4 restored).

### 3. 3팀(초록) · 14:54

> Python ~/jarvisthon/work/p66/calc.py: production days by own/outsourcer (다솜 calendar) working days, 3pm rule, Jeju +2, AM deadline, holidays 11/20, 12/11; latest valid invoice date

### 4. 6팀(보라) · 14:54

> problems/p15-quote-audit/work/v2/solve.py — 유효 견적 발행일(15시 이후는 다음 영업일 발행 간주) 다음 날부터 제작처 근무일(자체=회사영업일, 외주=다솜판촉 가동일: 11/20·11/28 가동, 11/26·27·12/11 휴무)로 품목별 제작일 계산·최장일, 다음 영업일 도착(제주 3번째), 휴무 10/9·11/20·12/11(12/4 정상), 희망납기 '오전'은 전 영업일, '다음 주 금요일'은 메일 KST 기준 주.

### 5. 1팀(빨강) · 14:55

> work/p15/solve.py: 발행일 다음날부터 제작(15시 이후 발행은 다음 영업일), 자체=회사 영업일, 외주=다솜 가동일(11/28 특근, 11/26·27·12/11 휴), 급행은 전 품목 수량 상한 이하만, 제주 3영업일, 오전 납기는 전 영업일, 11/20·12/11 휴무 반영.

### 6. 5팀(파랑) · 15:10

> 유효 견적서 발행일시(15시 이후는 다음 영업일)·급행 인정 여부·품목별 제작처 근무일(자체=회사 영업일, 외주=다솜판촉 가동일 11/20·11/28 가동, 11/26·27·12/11 휴무)·회사 휴무(11/20, 12/11, 12/4는 영업일)·제주 +2영업일·메일 최종 희망납기(오전은 전 영업일, 다음 주 금요일은 메일 받은 주 기준)로 도착일을 계산해 희망일보다 늦은 건을 추림

### 7. 8팀(흰색) · 15:11

> Python work/records/quotes.py · 오후 3시 이상이면 다음 영업일 발행으로 간주했습니다. 그 다음 날부터 품목별 기본·급행 제작일을 자체·외주 달력으로 세었습니다. 11월 28일 특근과 12월 11일 점검 변경을 반영했습니다. 가장 늦은 제작 완료일의 다음 회사 영업일, 제주라면 세 번째 회사 영업일을 도착일로 산출했습니다. 오전 납기는 전 영업일까지의 도착을 요구했습니다.

### 8. 8팀(흰색) · 15:11

> problems/p15-quote-audit/work/solve.py로 견적별 최종 요청(메일 변경 반영)에 영업일·외주 가동일(11/28 특근 반영)·제주·오전 접수 규칙을 적용해 도착 예정일을 계산하고 요청 납기보다 늦는 건을 추림

### 9. 2팀(노랑) · 15:16

> problems/p15-quote-audit/solve_p67.py — p66에서 정리한 유효 견적서 발행일시·최종 요청·급행 인정 여부(solve.py)에 메일·발주서의 최종 희망 납기와 배송지 변경을 더해 규정 5절대로 계산. 15시 이후 발행은 다음 영업일, 품목별 제작처 근무일(자체=회사 영업일, 외주=다솜판촉 가동일: 11/20 가동·11/26~27 쉼·11/28 특근·12/11 쉼), 회사 휴무(11/20, 12/11, 12/4는 정상), 제주 3영업일, 오전 납기는 전 영업일, '다음 주 금요일'은 수신 주 기준. 경계 건은 달력으로 손계산해 대조.

### 10. 2팀(노랑) · 15:17

> problems/p15-quote-audit/solve_p67.py로 견적서 60건(PDF 25+스캔 39, 재발행 4건 최신 발행일시 적용), 메일 104건(KST 환산+첨부 발주서 19건 Vision OCR), 회사 휴무일(11/20·12/11)·다솜판촉 가동일(11/20 정상·11/26~27 휴무·11/28 특근·12/11 휴무), 15시 규칙·급행 한도·제주 배송·오전 납기 반영해 납기 불가 19건 산출

### 11. 8팀(흰색) · 15:18

> problems/p15-quote-audit/input 규정·공지·단가표·고객관리·주문이력·메일·견적서, problems/p15/grok_solve.py 독립 재계산

### 12. 10팀(빨강주황) · 15:25

> p66에서 검증된 60건 추출(extraction_60.json: 발행일시·품목·급행·등급)에 메일/발주서 이미지 판독으로 최종 희망납기·배송지(제주/서울 변경)를 더하고, 규정 5절·공지(11/20, 12/11 휴무, 12/4 정상)·다솜판촉 가동일(11/26-27, 12/24-25 휴무, 11/28 특근)로 work/late.py에서 납기 계산.

### 13. 7팀(분홍) · 15:39

> problems/p15-quote-audit/work/solve.py — 유효 발행본 발행일시(15시 이후는 다음 영업일 발행 간주) 다음 날부터 제작. 자체 품목은 회사 영업일(11/20·12/11·12/25·1/1 휴무, 12/4 정상), 외주(머그컵·에코백·볼펜)는 다솜판촉 가동일(11/26·27·12/11·12/24·25·1/1 휴무, 11/20 가동, 11/28 특근). 급행 가능 시 급행일수, 품목별 최장 종료일 다음 영업일 도착, 제주 +2영업일, 메일 배송지 변경 반영. 희망 납기 오전이면 전 영업일까지, 요일 표현은 메일 수신일(KST) 주 기준.
