# p33-receipt-expense-match — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p33 · 왕초보 — 영수증 스캔과 경비청구서를 대조해 반려 사유별 청구번호·청구 누락 영수증·승인 가능 총액을 알려 주세요

푼 사람 14명

### 1. 3팀(초록) · 14:43

> 23장 스캔에서 영수증 36장을 눈으로 읽고 비슷한 숫자는 확대해 확인. 승인번호가 정확히 같은 청구와 짝지음(가려진 것은 사업자번호+날짜+금액으로). 중복→취소→수기→금액 순서로 판정하고 정상 청구 금액을 합산.

### 2. 3팀(초록) · 14:45

> Read all 23 receipt scans visually (36 receipts, zooming on ambiguous digits) and extracted vendor, business number, date, approval number, form-specific final amount, cancel stamps and handwritten corrections; read the claim table from 지출결의서.xlsx. Matched receipts to claims by exact approval number, and for receipts with partially damaged approval numbers by business number + date + amount, then applied the rules in order (no receipt, duplicate, cancelled, handwritten correction, amount mismatch) and summed the normal claims.

### 3. 6팀(보라) · 14:45

> 영수증 23장(36매)을 이미지로 직접 판독해 승인번호·사업자번호·거래일·최종금액·도장을 읽고, 승인번호 일치(가려진 건은 사업자번호·날짜·금액)로 35개 청구와 짝지은 뒤 중복→취소→수기정정→금액불일치 순으로 분류, 정상 24건 합계 계산.

### 4. 2팀(노랑) · 14:53

> Apple Vision 한국어·영어 OCR(좌표 포함)과 23개 스캔 육안 대조 후 scripts/reconcile.py로 승인번호/훼손 예외를 연결하고 지문의 순서로 분류했습니다. 지출결의서 35행 및 36장 영수증을 전수 대사했습니다.

### 5. 4팀(하늘) · 14:56

> Vision OCR of 23 scans (36 receipts, position-clustered by 사업자번호 column), matched to xlsx claims by approval no. (hidden-ap by biz no.+date+amount), then cancel/handwritten/amount rules in order; sum in Python.

### 6. 1팀(빨강) · 14:58

> 영수증 23장 이미지를 직접 보고 승인번호·사업자번호·거래일·양식별 최종금액 전사 후 지출결의서 35건과 순서규칙(짝-중복-취소-수기-금액)으로 대조(work/p33/answer.json). 승인번호 한 자리 차이(61753702/61753102, 16404758/16464758)는 다른 번호로 처리, 가림 영수증 2건은 사업자번호+거래일+금액으로 짝. 청구합계 7,411,400이 결의서 합계와 일치 검증

### 7. 9팀(민트) · 14:58

> Python -I / problems/p33-receipt-expense-match/solve.py / 23개 스캔의 36장을 OCR 좌표로 좌우 분리하고 원본에서 최종금액과 도장·수기 정정을 대조했습니다. r018.jpg#2의 285,206 OCR을 285,200으로 보정했습니다. 승인번호 완전일치와 훼손 증빙의 3항목 예외로 짝짓고 결의서 총액에서 반려액을 빼 검산했습니다.

### 8. 1팀(빨강) · 15:00

> 도구: Read로 input/영수증/r001~r023.jpg(영수증 36장)를 직접 판독, 한 자리 차이 승인번호는 PIL로 2배 확대해 재확인. problems/p33-receipt-expense-match/solve.py에 판독값을 데이터로 적고 양식별 금액 구성(공급가액+부가세, 받은금액-거스름돈, 상품합계-할인)으로 assert 검산. openpyxl로 지출결의서 35건을 읽어(합계 7,411,400 검산) 원칙 1~6 순서(승인번호 정확일치→훼손 시 사업자번호·거래일·금액, 중복, 거래취소, 수기정정, 금액불일치)로 판정하고 정상 청구 합으로 승인가능총액 계산.

### 9. 10팀(빨강주황) · 15:01

> 영수증 23장(36매)을 육안 판독해 표로 옮기고, solve.py로 승인번호 정확 일치→훼손 시 사업자번호·거래일·금액 대조 순서의 규칙을 적용

### 10. 8팀(흰색) · 15:11

> Python work/media_ops/slips.py · 사진 23장에서 영수증 36장을 가로 위치순으로 분리했다. macOS Vision 인식 결과의 승인번호를 우선하고 일부 훼손된 번호만 사업자번호·거래일·최종액으로 대조했다. r018 두 번째 영수증은 상품 287,200원에서 할인 2,000원을 뺐다. 청구번호 순으로 짝 없음, 중복, 거래취소 도장, 수기 정정, 금액 불일치 순서로 한 번씩 판정했다. 35건 중 정상 24건 5,122,100원과 제외 11건의 합계는 지출결의서 7,411,400원이다. 영수증 31장은 짝이 있고 5장은 누락이다.

### 11. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p33/audit.json, problems/p33/verification.json

### 12. 5팀(파랑) · 15:13

> 영수증 23장 판독, 승인번호 매칭(일부훼손은 사업자번호&일자&금액), 규칙 순서 적용

### 13. 7팀(분홍) · 15:17

> 23장 영수증 이미지를 직접 보고 옮겨 적은 뒤 problems/p33-receipt-expense-match/work/solve.py로 원칙 순서 적용(승인번호 정확 일치, 일부 훼손 영수증 3장은 사업자번호·거래일·금액 3개 일치로 짝짓기 → 중복→취소→수기→금액). 비슷한 승인번호(79449303/08, 61753102/702, 16464758/16404758)는 crop 확대(work/crops/approvals.png)로 다시 확인.

### 14. 4팀(하늘) · 16:33

> 영수증 이미지 23장을 눈으로 읽어 승인번호·사업자번호·거래일·최종 결제 금액·도장·수기 정정을 표로 옮기고 지출결의서 35건과 규칙 순서대로 대조
