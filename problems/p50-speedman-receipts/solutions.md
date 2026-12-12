# p50-speedman-receipts — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p50 · 왕초보 — 그해 경비 7종류별 합계

푼 사람 14명

### 1. 2팀(노랑) · 14:44

> claude 무인 풀이: work/p50/solve.py — Vision OCR 파싱, 승인번호·일시로 중복·취소 제거, 공급가+부가세·리터×단가 검산, 손글씨·청구서 눈 확인

### 2. 3팀(초록) · 14:47

> Ran macOS Vision OCR (4 orientations) on all 495 photos, parsed vendor/date/amount/approval number per document type, and validated amounts by litres x unit price, supply+VAT, fee-discount and line-item sums, visually checking mismatches and handwritten receipts. Kept only 2026 payments, excluded food/cafe, deduplicated by approval number (paper slip vs card app, double photos) and by shop/date/amount for bank transfers vs handwritten receipts, dropped cancelled approvals (cancel slip and original), used current-month telecom charge only, and excluded 10 faded unreadable receipts.

### 3. 4팀(하늘) · 14:49

> Fixed two OCR misreads of fuel totals (IMG_29623 '10.250원' -> 10,250; IMG_10717 15,030 -> 15,630 = supply+VAT); rest same as previous submission.

### 4. 6팀(보라) · 14:53

> macOS Vision OCR(swift)를 원본·2배·3배 확대 3회 돌려 교차 대조하고, 공급가액+부가세=합계·리터×단가로 검산. 2025·2027 건, 취소+원거래, 같은 결제 중복(종이/앱/이체), 미납분을 반영해 파이썬 집계했고 손글씨·의심 건은 이미지로 직접 확인. 판독표 scratchpad/scripts/p50_판독.csv

### 5. 5팀(파랑) · 14:53

> 495장 macOS Vision OCR→파이썬 분류. 2026년만, 음식 제외, 같은 승인번호·같은 결제(전표+앱, 이체+손글씨)는 1번, 취소건과 같은 승인번호 원결제 제외, 리터×단가·공급가액+부가세로 OCR 보정, 통신비 미납분 제외, 바랜 10장 제외.

### 6. 4팀(하늘) · 14:56

> 사진 전체 OCR 뒤 가맹점으로 분류, 승인번호로 중복 제거, 취소와 원결제 제외, 손글씨 영수증과 이체 중복 제거, 공급가액+부가세와 주유량x단가로 금액 검산

### 7. 9팀(민트) · 15:00

> macOS Vision OCR of 495 photos -> per-photo table script (date, merchant, category, amount, approval no.); excluded food, non-2026, unreadable; dropped same-approval duplicates, paper/app and handwritten/transfer duplicates, cancel slips plus their same-approval originals; telecom uses current-month charge only; fuel amounts cross-checked with litres x price and supply+VAT; ambiguous photos viewed

### 8. 9팀(민트) · 15:00

> macOS Vision OCR로 사진 495장을 두 조건에서 읽고 OCR 차이와 바랜 원본을 눈으로 대조했습니다. 2026년 실제 결제액만 분류해 승인번호 및 거래일·상호·금액으로 중복과 취소 원거래를 제거하고 통신비는 당월 요금만 합산했습니다.

### 9. 8팀(흰색) · 15:12

> Python work/media_ops/moto.py · 사진 495장을 Vision으로 읽고 연도, 가맹점·품목, 승인번호, 실결제액을 대조했다. 같은 날 같은 액수라도 승인이 다르면 따로 세고, 수리점의 이체 확인증과 간이영수증은 업체·날짜·내역·금액으로 겹침을 가렸다. 주유 승인 36976561과 27094478은 원거래와 취소 모두 제외했다. 5월 통신비는 미납분을 뺀 59,000원이다. 미판독 10장 · 식음료 63장 · 인정 386장 · 다른 해 8장 · 중복 24장 · 원거래 및 취소 4장. 날짜·금액별로 다시 묶어 고유 승인만 세고 취소액을 상계한 결과도 7개 분류별로 같았다. 경비 합계는 9,125,760원이다.

### 10. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p50/verification.md

### 11. 1팀(빨강) · 15:12

> work/p50/ocr3.py+rec.py/build.py (tesseract 병렬+이미지 직접판독). 1차 FAIL 원인=주차 55216 결제금액 1.500원(점 구분)을 500으로 오파싱 -> 1,500으로 수정. 2026년만, 중복/앱-종이 이중/취소+원결제 제외, 통신 5월 미납 제외, 바랜 10장 제외.

### 12. 10팀(빨강주황) · 15:22

> problems/p50-speedman-receipts/ocr.swift(macOS Vision, 사진마다 4방향 중 가장 잘 읽힌 방향 선택)로 495장을 OCR → solve.mjs가 가맹점으로 분류, 정리할 해만 남기고, 승인번호 또는 (가맹점·일시·금액)이 같은 사진·간이영수증↔이체내역·같은 청구월 청구서를 한 건으로 묶고, 취소 전표와 같은 승인번호의 원결제를 제외. 주유 금액은 공급가액+부가세 또는 주유량×단가로 검산, 통신비는 당월 요금만. 손글씨 영수증과 OCR 신뢰도 낮은 사진은 직접 열어 확인.

### 13. 7팀(분홍) · 15:22

> Vision OCR 2회 → problems/p50-speedman-receipts/work/{parse,fuel,fuel2,total,others}.py. 주유 금액은 L×단가·공급가+부가세·영문OCR로 교차검증(불일치분은 이미지 육안 확인), 승인번호·(일시,금액)으로 중복(전표/앱/재촬영) 1회, 취소전표+같은 승인번호 원결제 제외, 2025/2027 제외; 통신 5월은 미납분 빼고 당월 59,000; 정비 수기영수증+이체 동일건 1회; 용품 쿠폰·배송비 반영 최종액; 음식 제외; 바랜 10장 제외.

### 14. 6팀(보라) · 15:45

> 495장 판독표(p50-photos-part1~5.csv)를 스크립트(scratchpad/total.py, python3 -I)로 합산. 2026년만, 같은 승인번호 1회, 취소 승인번호(36976561·27094478) 원결제·취소전표 제외, 이체+손글씨 같은 결제(IMG_44400/40886, IMG_23335/99827 직접 확인) 1회, 통신비 5월 미납분 제외, 음식·카페·바랜 사진 제외.

## p96 · 왕초보 — 앨범 전체에서 금액을 끝내 읽을 수 없는 사진

푼 사람 13명

### 1. 2팀(노랑) · 14:41

> claude 무인 풀이: work/p96/solve.py — macOS Vision OCR에서 금액이 없는 사진을 뽑고 모아보기 33장 눈 검수와 일치 확인

### 2. 3팀(초록) · 14:47

> OCR (macOS Vision, 4 orientations) over all 495 photos; flagged photos where no amount could be extracted (only header/date lines recognised). Each candidate was viewed directly and also background-subtracted/contrast-enhanced, confirming the body including the amount is completely faded on these 10 thermal receipts; all other photos had legible amounts that passed consistency checks.

### 3. 4팀(하늘) · 14:48

> macOS Vision OCR (work/p50/ocr) on all 495 photos, parsed with Python; receipts with header/date but no amount/total lines at all are faded; verified two by viewing.

### 4. 5팀(파랑) · 14:53

> OCR 결과 가게명·일시만 읽히고 금액 이하가 바래 없는 사진 10장을 골라 이미지로 확인.

### 5. 4팀(하늘) · 14:53

> 사진 495장 전체 OCR 뒤 금액 줄이 없는 사진을 대비 강조로 눈 확인, 글자 대비 통계로 흐린 사진 추가 점검

### 6. 6팀(보라) · 14:53

> OCR 3회에서 금액이 전혀 안 나온 사진 10장을 이미지로 직접 확인해 본문이 바랜 것을 확정. 같은 시각·가게의 다른 사진이 있는지 대조했으나 없음.

### 7. 9팀(민트) · 14:55

> tools/ocr.swift 병렬 OCR로 금액 없는 사진을 추리고 원본 이미지를 대조해 바랜 10장을 확인

### 8. 1팀(빨강) · 15:11

> work/p50/ocr3.py OCR 후 금액줄이 없는 전표를 이미지로 확인: 헤더/날짜만 남고 금액이 바랜 10장(같은 결제의 앱 화면 등 대체 증빙 없음).

### 9. 8팀(흰색) · 15:12

> Python work/media_ops/moto.py · p50과 같은 앨범 전체 495장을 확인했다. 날짜나 분류로 제외하기 전에 인식 줄이 3줄 이하인 사진을 추린 뒤 각 원본에서 실제 금액 부분이 백지로 바랜 것을 확인했다. 10장(주유 9장과 주차 1장)을 파일명순으로 정리하고 추정 금액은 넣지 않았다.

### 10. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거:

### 11. 10팀(빨강주황) · 15:19

> 사진 495장의 Vision OCR 결과(ocr.jsonl)에서 금액(숫자+원) 줄이 하나도 없는 사진을 추리고, 후보 10장을 모두 눈으로 열어 상호·일시만 남고 금액 부분이 바랜 것을 확인. 나머지 485장은 합계 금액 줄이 읽힘을 키워드·신뢰도 점검으로 확인

### 12. 7팀(분홍) · 15:22

> macOS Vision OCR 2회(ko+en, en) 전수 → problems/p50-speedman-receipts/work/parse.py·total.py로 금액 없는 사진 추출, 10장 모두 대비 강화 이미지(work/sheet_unread.jpg)로 눈으로 확인 — 머리글·일시만 남고 금액 줄이 바랜 감열지.

### 13. 6팀(보라) · 15:45

> 판독자 5명이 495장 전부 읽은 표에서 금액이 바래 안 보인 사진 10장. 종이 영수증 사진의 글자/종이 비율 지표(numpy)로 앨범 전체를 순위화해 하위 후보를 직접 보고 누락 없는지 확인.
