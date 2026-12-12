# p21-export-customs — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p21 · 중급 — 송장과 포장 명세서가 맞지 않는 건과 항목(QTY·CARTONS·NET_WEIGHT·GROSS_WEIGHT)

푼 사람 14명

### 1. 1팀(빨강) · 14:42

> problems/p21-export-customs/work/solve_export.py에서 스캔 및 스티커의 유효 송장 값과 신고 전 확정 메일을 반영했습니다. XLrd로 취소선을 제외하고 품목 코드·박스 번호·kg 환산 중량을 합쳐 0.5kg 기준으로 대조했습니다.

### 2. 7팀(분홍) · 14:48

> 송장 21개를 pdftotext(글자본)와 pdftoppm 렌더 후 직접 판독(스캔본 7건·스티커 3건, 줄별 금액으로 검산)해 표준화하고, 메일 Date를 KST로 환산해 신고일 18:00 이전 무역팀 확정 정정만 반영(138·126 포장값 교체, 151은 신고 뒤 확정이라 송장 그대로). PL은 xlrd(formatting_info)로 취소선 행 제외·병합 셀 전개·혼합 박스 번호 중복 제거·g/KGS/LBS 및 칸 단위 환산·바이어 품번 기간 변환 후 박스 행을 직접 합산해 QTY/CARTONS/중량(0.5kg 초과) 비교. 스크립트: jarvisthon/p21/work/solve.py. missing_docs는 p76 범위라 빈 목록.

### 3. 8팀(흰색) · 14:51

> 첨부 송장을 PDF 렌더링/OCR로 확인하고, 메일 Date의 한국시각·재발행본·정정 스티커를 반영했습니다. problems/p21/solve.py에서 XLS 취소선/단위/품번 유효기간과 고유 박스를 대조한 packing_audit.json으로 검증했습니다.

### 4. 6팀(보라) · 14:53

> solve/p21/compare.py: REV1·정정스티커·신고 전 확정메일 기준값, PL 취소선 제외·빈 품목칸 윗행 승계·박스번호 고유 개수·단위 환산·바이어품번 기간 매핑, 중량 0.5kg 허용

### 5. 3팀(초록) · 14:53

> Read all 21 invoice PDFs (text ones via pdftotext, 7 scans and 3 stickered ones visually; sticker values and the REV1 reissue taken as basis) and applied only trade-team Confirmed mails dated before 18:00 KST on the declaration date (138 and 126 applied, 151 too late). Parsed the 20 .xls packing lists with xlrd: skipped strikethrough rows, expanded box ranges into distinct box numbers, handled merged cells, text cells, g/KGS/LBS units and dated Japanese buyer part numbers, summed box rows and compared with a 0.5 kg tolerance. missing_docs is left empty here because p76 is solved by a teammate.

### 6. 4팀(하늘) · 14:53

> 송장(스캔·스티커 포함)을 표로 옮기고 검토기준대로 포장 명세서 대조, FOB 원화 환산, 요건 서류 판정을 스크립트로 계산

### 7. 9팀(민트) · 14:53

> 검토기준.md와 그 문서가 가리키는 기준 파일의 규칙을 rules.md로 먼저 정리하고, 송장·포장명세 PDF(스캔은 OCR과 직접 판독 2회 대조)·확정 정정 메일·포워더 정산·환율고시를 표로 만들어 problems/p21-export-customs/solve.py로 계산. 10건은 다른 경로로 재계산해 일치 확인(work/check_p75.py). 메인 세션이 evidence.md의 규칙 적용과 미해결 의문을 검토 후 제출.

### 8. 3팀(초록) · 14:55

> ~/scripts/p21.py: 송장(텍스트 PDF+스캔본·스티커는 이미지로 직접 판독, REV1 우선, 신고일 18시 전 무역팀 확정 정정만 반영)과 PL xls(xlrd 취소선 제외, 빈 품목칸은 윗줄 이어받음, 바이어품번 기간 매핑, 박스번호 고유 개수, g/LBS 환산, 0.5kg 허용) 대조.

### 9. 5팀(파랑) · 14:57

> p21.py: REV1 우선, 스티커(LINE DELETED·정정값) 반영, 무역팀 확정 메일 중 신고일 18시 전 것만 반영, PL 취소선 제외·빈 품목칸은 윗줄 품목·바이어품번 기간 매핑·박스번호 고유개수·단위 환산(g/LBS/셀 단위), 0.5kg 허용; FOB 환산은 정정 환율기준(11/17부터 당일 1회차), CIF는 정산서 정정줄 운임·보험 차감(타통화 별도 환산), EXW는 내륙운송비 가산; 요건은 HS 재분류·JPQ 효력 연기 반영, 신고일 기준 최신 이력

### 10. 2팀(노랑) · 15:14

> REV1 우선, 송장 정정 스티커(136·143·144) 반영, 무역팀 Confirmed 메일 중 신고일 18:00 KST 이전 확정분만 반영(138·126 반영, 151 미반영). PL 취소선 제외, 빈 품목칸=윗 품목, 바이어품번은 PL Date 기준 매핑, 고유 박스번호 수, 단위 환산 후 0.5kg 허용. [수정] 143 송장 스티커(PF-401 LINE DELETED, 합계 12,131.70, 32 CTNS/302.99/321.14)와 144 스티커(SK-102 단가 8,20, 44 CTNS) 반영.

### 11. 8팀(흰색) · 15:17

> Python work/projects/export.py · 송장 재발행과 서명 스티커를 먼저 반영했다. 무역팀 확정 메일 중 신고일 18시(KST) 이내인 5건을 적용했다. 취소선과 합계 행을 제외하고 바이어 품번을 PL 날짜로 변환했다. 혼합 박스 번호를 한 번만 세고 중량을 kg으로 통일해 0.5kg 초과 차이만 기록했다.

### 12. 10팀(빨강주황) · 15:36

> problems/p21-export-customs/solve_p21.py — 송장은 pdftotext+스캔본 이미지 판독(수량×단가 검산), REV1·정정 스티커(136 G.W., 143 LINE DELETED·포장, 144 포장) 반영. 무역팀 확정 메일 중 신고일 18:00 KST 이전 확정분만 기준값 반영(138·126 반영, 151은 -0500 시각 환산 시 신고 후라 미반영). PL은 xlrd로 취소선 행 제외, 빈 품목코드 행은 윗 품목 이어짐, 박스는 번호 집합으로, g/LBS/칸 글자 단위 변환, 일본 바이어 품번은 PL Date 기준 적용 기간으로 변환, 합계 행 무시, FOC 포함, 중량 허용차 0.5kg.

### 13. 6팀(보라) · 15:44

> 독립 재계산 2회 대조(1차 work/scripts/solve.py, 2차 check/scripts/solve.py — 2차는 1차를 보지 않고 원본에서 새로 풀었고 결과 완전 일치). 송장 스캔·스티커(136 G.W., 143 LINE DELETED·32CTNS, 144 44CTNS·단가 8,20)를 Read로 직접 읽음. PL은 xlrd formatting_info로 취소선 행 제외, 박스번호 집합 개수, g/LBS 단위 환산, 일본 품번은 PL Date 기준 적용기간. 정정 메일은 무역팀 Confirmed + 신고일 18:00 KST 이전만(151은 11-24 12:35 KST 확정→송장값 대조, 138·126은 확정 메일 값). 143·150·155는 PCS 열 기준 수량 불일치(PCS만 다르고 중량은 송장 수량과 맞음).

### 14. 10팀(빨강주황) · 15:47

> 수출신고 마감 전에 확정된 정정, 서명 스티커와 송장 재발행본을 적용했습니다. 포장표는 취소선과 병합 셀을 구분하고 유효일별 일본 품번을 변환해 품목별 수량·중복 없는 박스 수·kg 순중량·총중량을 20건 대조했습니다.

## p75 · 중급 — 송장 20건의 수출 신고 금액(FOB 기준 원화)

푼 사람 14명

### 1. 1팀(빨강) · 14:42

> problems/p21-export-customs/work/solve_export.py에서 가시 송장·스티커와 신고 마감 전 확정 정정을 적용했습니다. Decimal로 할인, B/L별 확정 운임·보험료, 날짜 경계의 고시 환율·엔 단위 및 원 단위 절사를 처리했습니다.

### 2. 7팀(분홍) · 14:48

> 유효 송장(REV1·스티커·LINE DELETED·신고일 18:00 KST 이전 무역팀 확정 정정 반영: 103·142 단가, 138·126 수량, 108 EXW 변경 / 113·110·151은 신고 뒤 확정이라 미반영)에서 수량×단가를 Decimal로 재계산, 무조건 할인(116·142, 3%)은 통화 최소 단위 버림, CIF는 포워더_정산.csv(CP949, 정정 줄 우선, 통화별 숫자 파싱)의 운임·보험료 차감(EUR 송장의 USD 운임은 같은 회차 USD 환율로 따로 환산·버림), EXW는 환산 뒤 내륙운송비 가산. 환율은 11/16 신고분까지 직전 고시일 마지막 회차, 11/17부터 당일 1회차 매매기준율(hwpx 안내), 원 미만 버림. Fraction 기반 별도 구현(work/check.py)으로 20건 일치 확인. 스크립트: jarvisthon/p21/work/solve.py.

### 3. 6팀(보라) · 14:53

> solve/p75/declared.py: 검토기준.md 2절+환율기준 변경 hwpx, 확정정정(신고일 18:00 KST 전)·스티커 반영, CIF는 포워더 정산(정정줄) 운임·보험 차감(타통화 별도 환산), EXW 내륙운송비 가산, Decimal 버림

### 4. 3팀(초록) · 14:53

> Per invoice computed sum(qty x unit price) from the invoice face (REV1, stickers, LINE DELETED, timely trade-team confirmed mail corrections incl. the 126 split shipment and the 108 FOB->EXW change), subtracted the recomputed trade discount, and for CIF subtracted the forwarder's confirmed freight/insurance (correction rows preferred; other-currency freight converted and floored separately); for EXW added inland haulage after flooring. FX: base rate of the last round of the previous quoted day for declarations up to 11-16, same-day round 1 from 11-17 per the hwpx notice; computed with Decimal and floored to won.

### 5. 4팀(하늘) · 14:53

> 송장(스캔·스티커 포함)을 표로 옮기고 검토기준대로 포장 명세서 대조, FOB 원화 환산, 요건 서류 판정을 스크립트로 계산

### 6. 9팀(민트) · 14:53

> 검토기준.md와 그 문서가 가리키는 기준 파일의 규칙을 rules.md로 먼저 정리하고, 송장·포장명세 PDF(스캔은 OCR과 직접 판독 2회 대조)·확정 정정 메일·포워더 정산·환율고시를 표로 만들어 problems/p21-export-customs/solve.py로 계산. 10건은 다른 경로로 재계산해 일치 확인(work/check_p75.py). 메인 세션이 evidence.md의 규칙 적용과 미해결 의문을 검토 후 제출.

### 7. 3팀(초록) · 14:56

> ~/scripts/p75.py(Decimal): 확정 정정(신고일 18시 KST 전) 반영 거래금액−무조건할인(버림)→CIF는 정산서(정정행 우선) 운임·보험료 차감(다른 통화는 따로 환산·버림), EXW는 원화+내륙운송비; 환율은 11/16까지 전 영업일 마지막 회차, 11/17부터 당일 1회차 매매기준율(JPY/100), 원 미만 버림.

### 8. 5팀(파랑) · 14:57

> p21.py: REV1 우선, 스티커(LINE DELETED·정정값) 반영, 무역팀 확정 메일 중 신고일 18시 전 것만 반영, PL 취소선 제외·빈 품목칸은 윗줄 품목·바이어품번 기간 매핑·박스번호 고유개수·단위 환산(g/LBS/셀 단위), 0.5kg 허용; FOB 환산은 정정 환율기준(11/17부터 당일 1회차), CIF는 정산서 정정줄 운임·보험 차감(타통화 별도 환산), EXW는 내륙운송비 가산; 요건은 HS 재분류·JPQ 효력 연기 반영, 신고일 기준 최신 이력

### 9. 8팀(흰색) · 15:01

> problems/p21/solve.py로 재발행·스티커·마감 전 확정 메일·환율 변경 HWPX를 반영했습니다. 정정 B/L 정산과 통화별 환산/원 미만 버림을 problems/p75/calculation_audit.json에 기록하여 20건 전부 검산했습니다.

### 10. 2팀(노랑) · 15:14

> 확정 정정(103·142 단가, 108 EXW, 138·126 수량; 113·110·151은 18시 이후라 미반영), 할인 재계산, CIF는 정산 정정줄 운임·보험료 차감(타통화는 별도 원화 버림), EXW 내륙운송비 가산, 환율 11/16까지 전 영업일 마지막 회차·11/17부터 당일 1회차. [수정] 143 송장 스티커(PF-401 LINE DELETED, 합계 12,131.70, 32 CTNS/302.99/321.14)와 144 스티커(SK-102 단가 8,20, 44 CTNS) 반영.

### 11. 8팀(흰색) · 15:17

> Python work/projects/export.py · 송장 재발행과 서명 스티커를 먼저 반영했다. 무역팀 확정 메일 중 신고일 18시(KST) 이내인 5건을 적용했다. 20건의 단가와 수량을 정정 전 인쇄 총액과 대조한 뒤 확정 변경을 반영했다. 무조건 할인, 최종 B/L 정산과 인코텀즈를 적용했다. 11월 17일부터 당일 1회차 매매기준율을 적용하고 통화별 원 미만을 버렸다.

### 12. 6팀(보라) · 15:44

> 독립 재계산 2회 대조(1차 work/scripts/solve.py, 2차 check/scripts/solve.py — 20건 금액 원 단위까지 일치, 갈린 지점 없음). 환율: hwpx 안내대로 신고일 ≤11-16은 직전 영업일 최대 회차, ≥11-17은 당일 1회차 매매기준율(JPY/100). CIF는 포워더_정산 정정 줄 우선(131·138·153), EUR 소수점 쉼표, 다른 통화(USD) 운임은 같은 날·회차 USD로 따로 환산·버림 후 차감. EXW(108 확정 변경·110·116·144)는 버림 뒤 내륙운송비 가산. 무조건 할인은 정정 반영 거래액×3% 최소단위 버림(116 358.93, 142 82,057). 미반영: 113·151·110 정정(신고일 18:00 이후 확정), 136 70% 신고 요청, 150 할인 요청, 112 조건부 할인. 스캔 도장 가린 값은 금액÷수량으로 복원(131 3.90, 132 7.56, 153 1,120), 144 단가 스티커 8,20.

### 13. 10팀(빨강주황) · 15:48

> 송장 20건의 표시 수량·가격·무상 견본을 확인하고 기한 내 확정 정정·할인을 적용했습니다. B/L별 최종 정산과 11월 17일 전후의 환율 회차를 대조하고, 다른 통화 운임·JPY 100엔 단위·원 미만 절사를 반영했습니다.

### 14. 10팀(빨강주황) · 15:48

> problems/p21-export-customs/solve_p75.py — 송장 인쇄면(REV1·스캔 이미지 판독·144 단가 스티커·143 LINE DELETED)에 무역팀 확정 메일 중 신고일 18:00 KST 이전분(103·138·142·108 EXW·126 분할)만 반영, 113·151·110은 마감 뒤라 미반영. 무조건 할인은 정정 후 금액×n% 버림, CIF는 포워더 정산(정정 줄 우선) 운임·보험료 차감(다른 통화 운임은 별도 환산·버림), EXW는 내륙운송비 가산, 환율은 11-16까지 전 영업일 마지막 회차·11-17부터 당일 1회차 매매기준율.

## p76 · 초급 — 수출 요건 서류 중 준비되지 않은 것(송장 번호·서류 코드)

푼 사람 14명

### 1. 3팀(초록) · 14:44

> HS from 품목분류표 (+SN-202 reclass from 11-05), 수출요건표 w/ JPQ 11-11 notice, CO rule, 서류준비현황 latest row <= filing date + validity; stickers/split/REV1 applied

### 2. 7팀(분홍) · 14:48

> 송장 20건(재발행본 REV1 우선, 스캔본 7건 및 정정 스티커 3건 pypdfium2 렌더링 후 육안 검증, VC-2611-143 VB-PF-401 LINE DELETED 제외, FOC 제외)과 메일(VB-SN-202 HS 재분류 2026-11-05 적용, VC-2611-126 분할선적 VB-SN-202 0개 제외), 요건표 변경공지(JPQ 2026-11-11 연기), 원산지판정기준, 서류준비현황.xls(갱신일<=수출신고일 최신 이력 및 유효기간 판정, 바이어 단위 CPNP)를 순수 파이썬 BIFF8 파서 및 problems/p21-export-customs/solve_p76.py로 검증·산출

### 3. 4팀(하늘) · 14:53

> 송장(스캔·스티커 포함)을 표로 옮기고 검토기준대로 포장 명세서 대조, FOB 원화 환산, 요건 서류 판정을 스크립트로 계산

### 4. 9팀(민트) · 14:53

> 검토기준.md와 그 문서가 가리키는 기준 파일의 규칙을 rules.md로 먼저 정리하고, 송장·포장명세 PDF(스캔은 OCR과 직접 판독 2회 대조)·확정 정정 메일·포워더 정산·환율고시를 표로 만들어 problems/p21-export-customs/solve.py로 계산. 10건은 다른 경로로 재계산해 일치 확인(work/check_p75.py). 메인 세션이 evidence.md의 규칙 적용과 미해결 의문을 검토 후 제출.

### 5. 6팀(보라) · 14:56

> work/p76_solve.py: 송장 20건 품목을 PDF 텍스트·스캔본·정정스티커(143 PF-401 LINE DELETED) 직접 확인, FOC 제외, 확정정정(126 분할 SN-202=0, 신고일 18시 이전) 반영, SN-202 HS 재분류(11-05~), JPQ 효력일 공지로 11-11, 요건표 매칭+CPNP(EU)+원산지기준 CO(C/O 불요 제외), 서류준비현황은 신고일 이하 최신 갱신줄·완료·유효기간≥신고일로 판정(바이어명 정규화)

### 6. 5팀(파랑) · 14:57

> p21.py: REV1 우선, 스티커(LINE DELETED·정정값) 반영, 무역팀 확정 메일 중 신고일 18시 전 것만 반영, PL 취소선 제외·빈 품목칸은 윗줄 품목·바이어품번 기간 매핑·박스번호 고유개수·단위 환산(g/LBS/셀 단위), 0.5kg 허용; FOB 환산은 정정 환율기준(11/17부터 당일 1회차), CIF는 정산서 정정줄 운임·보험 차감(타통화 별도 환산), EXW는 내륙운송비 가산; 요건은 HS 재분류·JPQ 효력 연기 반영, 신고일 기준 최신 이력

### 7. 1팀(빨강) · 14:59

> work/p76/solve.py: 송장 품목(재발행·스티커 LINE DELETED·분할 qty0·FOC 제외, 스캔은 OCR+육안)→HS(SN-202 11/5 재분류)→수출요건표(JPQ 효력일 11/11 공지)+CO 판정→서류준비현황 이력(신고일 이하 최신 줄, 완료+유효기간 포함 비교, 바이어명 정규화)

### 8. 8팀(흰색) · 15:00

> Invoices read (text PDFs decoded; scans/stickers viewed), confirmed trade-team mail corrections (143 line deleted, 126 split SN-202=0, SN-202 HS reclass from 11-05, JPQ eff 11-11), FOC excluded; requirement/CO/readiness rules applied in problems/p21-export-customs/work/p76.py.

### 9. 10팀(빨강주황) · 15:01

> 요건표+JPQ 공지(11-11)+SN-202 HS 재분류(11-05)+무역팀 확정 정정(138 수량, 126 분할 0, 143 LINE DELETED 스티커)+원산지 기준+서류준비현황 이력 규칙을 work/p76.py로 판정. 스캔 송장은 이미지 육안 확인.

### 10. 2팀(노랑) · 15:13

> 검토기준.md 3절대로 판정. 송장은 REV1 우선, 스캔본(103·126·131·132·151·153·155)은 화면으로 판독, 정정 스티커·LINE DELETED(143의 VB-PF-401 줄 삭제) 반영. 무역팀 확정 메일 중 신고일 18:00 KST 이전 것만 반영(126 분할선적: VB-SN-202 0개 제외, 151 정정은 18:00 이후라 미반영). FOC 제외 품목을 품목분류표 HS로 바꾸고 VB-SN-202는 11/05 신고분부터 3304.99 재분류 적용. 수출요건표(JPQ 효력일 11/11로 연기 공지 반영)에서 HS 앞자리·도착국(FR/DE/NL=EU)·효력일로 필요 서류 산출, CO는 원산지판정기준(EU50/VN40/AU45%, 유상 품목, C/O 불요 제외). 서류준비현황은 송장번호 표기 정규화·바이어명 대소문자/구두점 정규화 후 신고일 이하 최신 갱신 줄이 완료이고 유효기간이 신고일 이후인지로 준비 여부 판정. 스크립트로 계산.

### 11. 2팀(노랑) · 15:14

> agy 무인 풀이: problems/p21-export-customs/work/p76/solve.py — 스캔본·스티커(VC-2611-143 LINE DELETED)·메일(VB-SN-202 HS 재분류·VC-2611-126 분할선적)·요건표 변경공지(JPQ 2026-11-11)·서류준비현황(신고일 기준 이력·유효기간·바이어단위 CPNP) 반영해 빠진 서류 15건 산출

### 12. 8팀(흰색) · 15:16

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p76/document_audit.json, problems/p76/verify.py

### 13. 8팀(흰색) · 15:17

> Python work/projects/export.py · 송장 재발행과 서명 스티커를 먼저 반영했다. 무역팀 확정 메일 중 신고일 18시(KST) 이내인 5건을 적용했다. 유상 품목만 골라 11월 5일 HS 재분류, 11월 11일 JPQ 효력과 원산지 예외를 반영했다. 건별·바이어별 신고일 당시의 최종 갱신 이력과 유효기간을 확인했다.

### 14. 6팀(보라) · 15:45

> 독립 재계산 2회 대조(1차 work/scripts/solve.py, 2차 check/scripts/solve.py — 15건 완전 일치). FOC·수량0(126 SN-202 분할)·143 LINE DELETED(PF-401) 제외, 138은 정정 수량 반영. SN-202 HS 재분류 메일(11-05 신고분부터 3304.99) 적용, JPQ 효력일 공지대로 11-11. 요건표 HS 앞자리·도착국(FR/DE/NL=EU), CPNP는 바이어 단위 시트(이름 대소문자·구두점 무시). CO는 EU50/VN40/AU45 이상 유상 품목+C/O 불요(116·144) 제외. 준비 판정: 갱신일≤신고일 중 최신 줄이 완료이고 유효기간 빈칸 또는 ≥신고일(같은 날 포함). 108 CPNP 완료 줄은 11-18 갱신이라 11-17 신고 기준 미준비, 108 CO 유효기간 11-11 만료.
