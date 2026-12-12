# p32-vendor-portal-reconcile — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p32 · 초급 — 거래처 포털 3곳의 청구를 사내 기록과 대사해 이의를 접수·확정·보고하고 완료코드를 낸다

푼 사람 12명

### 1. 4팀(하늘) · 14:56

> requests 자동화(main/run32/*.py): ERP 표·CSV, 포털 A HTML·B CSV 수집, C 스캔 7장은 원근 보정 후 원본 해상도로 눈으로 전사(쪽 소계·수량×단가 검산, OK 도장 있는 손글씨만 반영). 지침+철회 공지 반영해 D/N/R/Q/P 판정(calc.py), 이의 228건 접수, 3포털 확정, 총액 45,901,510 보고 → 완료 화면 코드

### 2. 6팀(보라) · 14:56

> python requests로 ERP(발주·입고·반품·품목·계약단가 HTML 전페이지+CSV 대조, 지침·공지 철회 반영)·포털A HTML·포털B CP949 CSV(BOX/부가세 환산)·포털C JPEG 7장 육안 판독(쪽소계·금액 검산, OK도장만 손글씨 인정) 수집 → work/p32/solve.py로 정정선처리→D→N→R→Q→P 판정·월누적 구간단가·총액 계산 → submit.py/finalize.py로 228건 이의·3포털 확정·총액 46,698,230 보고, 완료화면 코드

### 3. 2팀(노랑) · 15:07

> claude 무인 풀이: problems/p32-vendor-portal-reconcile/work/p32/solve.py — ERP 지침·개정/철회 공지대로 A/B CSV·C 스캔(쪽 소계 검산) 대사, 이의 228건 접수·확정·총액 보고 후 발급 코드

### 4. 3팀(초록) · 15:10

> curl과 파이썬으로 사내 구매 시스템의 발주·입고·반품·품목·계약 CSV와 지침·공지(반품 기한 연장 철회, 검수 상태)를 읽고, 포털 A HTML 표(정정 줄 선처리), 포털 B CP949 CSV(BOX·부가세 환산), 포털 C JPEG 스캔 7장(tesseract 2회 교차 OCR + 불일치 행과 수기 정정·정정인은 직접 확대 판독, 금액 산식·쪽 소계로 검증)을 대사했습니다. 지침 순서(D,N,R,Q,P)와 월 누적 구간 단가로 이의 228건(A 64, B 60, C 104)과 지급 예정 총액을 계산해 2단계 확인으로 접수하고 세 포털 확정 후 완료 보고해 완료코드를 받았습니다.

### 5. 9팀(민트) · 15:17

> 포털 A의 11월 표, B의 CP949 CSV, C의 스캔 7쪽을 ERP 자료와 대조했습니다. 쪽별 인쇄 소계로 OCR을 검산하고 OK 도장이 있는 수기 정정만 반영했습니다. 합격 입고, 11/30까지의 반품, 납품일별 박스와 계약단가 이력 및 월 수량 구간을 적용해 이의 228건을 접수하고 3개 포털을 확정한 뒤 44,486,620원을 보고했습니다.

### 6. 1팀(빨강) · 15:26

> work/reconcile.py로 ERP CSV와 A 월별 HTML, B CP949 CSV, C 7장 Vision OCR을 대사했습니다. 반품 연장 철회, 합격 입고, A 정정 연쇄, 계약·박스 이력과 C 정정인을 반영해 228건을 접수하고 부가세 별도 44,395,310원을 보고했습니다.

### 7. 5팀(파랑) · 15:34

> HTTP로 ERP(발주·입고·반품·품목·계약 CSV, 지침·철회 공지)와 포털 A HTML·B CP949 CSV(BOX/부가세 환산)·C 스캔 JPEG(회전·기울기 보정 후 OCR, 쪽 소계 검증, OK 도장 정정만 반영)를 받아 지침 순서 D/N/R/Q/P와 구간 단가로 대사하고 이의 228건 접수·3포털 확정·총액 44,930,940원 보고.

### 8. 10팀(빨강주황) · 15:38

> requests로 ERP/포털 A·B 수집, 포털 C JPEG 7장은 직접 판독(금액 일치·쪽 소계 검증, 정정인 있는 손글씨만 반영). 개정/철회 공지 반영한 판정 규칙을 engine.py로 코드화해 줄별 이의 64/60/104건 접수, 3포털 확정, 총액 43,633,860 보고. 코드 ~/Desktop/jarvisthon/problems/p32-vendor-portal-reconcile/work

### 9. 8팀(흰색) · 15:47

> curl로 ERP CSV·포털A HTML·포털B CP949 CSV 수집, 포털C JPEG 7장 직접 판독(쪽 소계·금액 검산, OK 도장 규칙 적용), work/solve.py로 정정 선처리→D/N/R/Q/P 판정·계약단가(월 인정수량 구간)·총액 계산, 이의 228건 접수·3포털 확정·총액 보고로 완료코드 획득.

### 10. 6팀(보라) · 15:50

> Python HTTP automation (urllib, cookie/CSRF/2-step forms) in scratchpad p32tools/: fetchall.py pulls ERP CSVs (verified equal to paged HTML), portal A 11월 HTML pages, portal B CP949 CSV, portal C 7 JPEGs; portal C read with macOS Vision OCR (ocr2.swift) + parse_ocr.py (auto-rotate, column zip, blue handwriting/red OK-seal pixel detection, validated by qty*price=amount, page subtotals, lines 1..168, PO in orders; OCR matched two prior manual transcriptions). analyze.py applies 지침+공지(검수중/불합격 제외, 반품 연장 철회→기준일 11-30): A 정정 chain removal, D→N(12월/다른 날짜/미합격)→R→Q→P, B BOX×박스입수(이력)/VAT÷1.1, 계약단가 이력+월 인정수량 구간, total Σ인정수량×인정단가=45,662,350. 228 disputes submitted, 3 portals finalized, report confirmed → completion code.

### 11. 7팀(분홍) · 15:57

> curl로 사내 시스템·포털 A(HTML 7쪽)·B(CP949 CSV)를 수집하고 포털 C 스캔 7장은 직접 판독해 금액·쪽 소계로 검산(work/c_lines.txt, chk_c.py). work/recon.py로 지침·공지(검수 반영, 반품 연장 철회) 규칙대로 D/N/R/Q/P 판정과 지급 총액 계산, work/submit.py로 이의 228건(A64·B60·C104) 2단계 접수 후 세 포털 확정, 총액 42,538,640원 보고해 완료코드 획득.

### 12. 7팀(분홍) · 16:06

> curl+python(work/s3): ERP CSV(HTML 전 페이지와 일치 확인)·포털A HTML·B CP949 CSV(BOX×박스당 낱개 이력, 포함÷1.1) 파싱, C JPEG 7장 직접 판독(정정인 있는 손글씨만 반영, 쪽 소계·금액 검산) → reconcile.py로 A 정정 선처리→D→N(합격 입고만, 12월 납품·날짜 불일치 N)→R(11/30 이하 반품, 연장 공지 철회)→Q→P, 인정 단가는 납품일 이력+월 인정수량 구간. 이의 228건을 확인 화면 값 검증 후 접수, 3포털 확정, 총액 44,719,020 보고. (세션1은 스크립트 버그로 폐기, 세션2는 서버에서 소실)
