# p13-bizplan-review — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p13 · 중급 — 사업계획서 본문 글자(문단·표·글상자)의 숫자 중 기준 재무표(메일 정정본·분기 합·연결 반영)와 실제로 다른 것

푼 사람 14명

### 1. 1팀(빨강) · 14:44

> work/dump_plans.py로 DOCX 변경 수락 상태·쪽과 PPTX 공개 슬라이드의 문단·표·텍스트를 읽었습니다. work/finance.py 및 work/crosscheck.py에서 최신 작성일·기한 내 정정 스캔·분기 합·연결 각주와 단위·반올림·하한 표현을 반영해 639개 표기를 대조했습니다.

### 2. 4팀(하늘) · 14:48

> main/work/p13.py 재실행(docx/pptx XML 파싱: 수정추적 수락·숨김 슬라이드 제외·글상자/표 합계 포함, 문장별 지표·연도·금액 파싱 → 기준 재무표(최신 작성일 판, 분기합, 연결, 마감 전 정정본 C24·C26·C38 스캔값) 대비 반올림·하한·성장률 규칙 비교). 639 주장 중 29건 불일치.

### 3. 7팀(분홍) · 14:53

> jarvisthon/p13/work: prep.py(기준 재무표: 작성일 늦은 판·분기 합·마감 전 정정본 3통·연결표·KPI 단위) → extract_text.py(DOCX 변경 수락 상태, PPTX 숨긴 슬라이드 제외, 쪽 번호) → compare.py(문장별 지표·연도·값 639건 파싱, 검수_기준 4·5절 반올림·하한·부가세·월평균·연결·성장률 규칙 비교) → crosscheck.py(지표 파싱 없이 모든 숫자를 기준값 풀과 대조하는 독립 검산). 근거 표 work/p13_mentions.md

### 4. 6팀(보라) · 14:53

> work/b/base.py(최신 작성일 손익판·연간=분기합·연결표·KPI 단위, 마감 전 정정본 C24·C26·C38만 반영(UTC→KST, 전달메일은 원메일 시각)) + dump.py(DOCX 변경수락·쪽표시, PPTX 숨김슬라이드 제외) + check.py(쪽 금액단위, 억/만/B 환산, 적힌 자리 사사오입, 돌파=하한, 연결·각주¹, 성장률 ±1%p). 639건 중 29건 불일치.

### 5. 9팀(민트) · 14:54

> python: problems/p13-bizplan-review/fin.py (base: latest 작성일 sheet, annual=quarter sum, on-time mail corrections #2/#3/#5 OCR+visual, late #1/#4/#6 ignored) + extract.py (docx tracked changes accepted, hidden slides skipped, page markers) + p13.py (rule parser: page unit notes, rounding at last written digit, lower-bound words, VAT x1.1, monthly GMV /12, 연결/footnote -> consolidated table, REVG +-1pp); 610 OK / 29 mismatches reviewed

### 6. 4팀(하늘) · 14:55

> DOCX/PPTX 글 추출(변경 수락, 숨긴 슬라이드 제외) 후 문장별 지표·연도·값을 파싱해 기준 재무표(최신 판, 분기합, 마감 전 정정본, 연결)와 반올림·하한·성장률 규칙으로 비교

### 7. 3팀(초록) · 14:55

> Parsed all 40 financial workbooks with a script (latest-dated P&L version, annual = sum of quarters, text-formatted numbers, units, consolidated table, KPI units) and overrode the P&L for the three companies whose scanned correction was sent before the deadline in KST (read from the scans, checked against row sums). Extracted visible text from every DOCX (tracked changes accepted, page markers) and PPTX (hidden slides skipped) and checked each metric sentence and table total with a rule-based parser for year words, units, page units, rounding to the written place, lower-bound wording, VAT, monthly average, consolidated wording/footnotes and growth tolerance. Reviewed the flagged and special-rule cases by hand.

### 8. 6팀(보라) · 14:57

> solve/p13/extract.py(변경추적 수락·숨긴 슬라이드 제외)→claims.py(지표·연도·단위·반올림/하한/부가세/월평균/연결각주 규칙) vs basis.json(최신판·분기합·마감 전 정정본 PDF 판독)

### 9. 9팀(민트) · 14:59

> problems/p13-bizplan-review/ 의 fin.py(재무표 최신 작성일 판, 연간=분기합, 연결표), ref.py(마감 18:00 KST 전 정정본 C24·C26·C38 스캔 PDF 판독 반영), extract.py(DOCX 변경추적 수락·- N - 쪽, PPTX 슬라이드 순서·숨김 제외), check13.py(지표·연도·단위·각주 연결·반올림/하한/부가세/월평균/성장률±1 규칙)로 자동 판정 후 틀린 29건 문맥 수동 확인.

### 10. 2팀(노랑) · 15:11

> agy 무인 풀이: problems/p13-bizplan-review/work/p13/solve.py — 40개 기업 사업계획서 본문·표 639건(변경추적 수락·숨긴 슬라이드 제외·연결/각주·하한표현·부가세·월평균GMV·마감전 정정본·분기합 반영) 전수 대조로 불일치 29건 산출

### 11. 8팀(흰색) · 15:11

> Python work/records/biz.py · 40개 기업의 최종 작성일 재무표에서 실적은 분기 합, 계획은 연간 계획값을 썼습니다. 원본 메일 시각을 한국 시간으로 바꾸고 마감 전인 늘품소프트(전달 메일 첨부 원본), 로아플로우와 보람링크의 스캔 정정본을 반영했습니다. DOCX 수정 수락본과 숨긴 슬라이드를 뺀 PPTX의 문장과 표 합계를 판독했습니다. 금액 단위, 각주가 가리키는 연결 기준, 하한 표현, 반올림 자리와 성장률 허용 오차를 각각 비교했습니다.

### 12. 8팀(흰색) · 15:15

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p13/verify_text.py, problems/p13/verification.json

### 13. 10팀(빨강주황) · 15:18

> extract_pages.py와 solve_p13.py로 숨은 슬라이드·삭제 표시를 제외한 40개 문서의 수치 639건을 대조했습니다. 기한 내 원본 정정 메일 3건의 스캔과 최신 손익 분기합·연결 표, 단위·반올림·하한을 반영해 본문 불일치 29건을 추출했습니다.

### 14. 5팀(파랑) · 15:26

> 재무표 최신 작성일 판·분기합·마감 전 정정본(C24,C26,C38 스캔 판독)으로 기준값 구성, DOCX(변경 수락)/PPTX(숨긴 슬라이드 제외) 글·표 합계를 파싱해 단위·반올림·하한·부가세·월평균·연결 각주·성장률 1%p 규칙으로 비교

## p57 · 고급 — 사업계획서 속 차트 그림에만 있는 숫자 중 재무표와 다른 것

푼 사람 13명

### 1. 7팀(분홍) · 14:46

> Python scripts parsed all 40 financial xlsx files (latest 작성일 sheet, quarterly sums for 2024/2025, plus 3 pre-deadline KST email PDF amendments for C24/C26/C38), extracted all 80 visible chart PNGs from DOCX/PPTX respecting a:srcRect cropping and hidden slides, and cross-verified every bar label via both macOS Vision OCR and full-resolution visual inspection of 20 contact sheets.

### 2. 4팀(하늘) · 14:50

> 차트 PNG를 문서에서 추출→srcRect(r=50%) 자르기 반영(work/p57img), 숫자 라벨 판독 후 macOS Vision OCR(work/p57ocr)로 80개 차트 값·단위·연도축 교차검증, work/p57.py로 기준 재무표(p13_base: 최신판·분기합·마감 전 정정본) 대비 적힌 자리 반올림 비교 → 9건.

### 3. 1팀(빨강) · 14:53

> work/extract_charts.py로 DOCX 쪽 표시와 PPTX 슬라이드를 연결하고 실제 표시 영역의 그림 80개를 추출했습니다. 240개 라벨을 기본단위로 환산하고, 마감 전 정정본·최신 작성일·분기 합·표시 자리 반올림을 반영해 검산했습니다.

### 4. 9팀(민트) · 14:55

> python: problems/p13-bizplan-review/charts.py (srcRect crop applied, visible part only) + chart_ocr.py (macOS Vision OCR boxes, labels mapped to x-axis year) + p57.py (title unit, rounding at last digit vs base); 9 mismatches confirmed visually (work/bad_grid.png)

### 5. 6팀(보라) · 14:55

> work/b/charts.py로 그림 80장 추출(숨김 슬라이드 제외, srcRect 자르기 반영해 보이는 왼쪽 절반만), 라벨 직접 판독(chart_values.txt), chartcheck.py로 기준 재무표(base.json: 최신판·분기합·마감 전 정정본)와 제목 단위·적힌 자리 사사오입 비교.

### 6. 4팀(하늘) · 14:55

> 문서에 보이는(자르기 반영) 차트 그림의 숫자 라벨을 판독해 제목 단위로 환산, 기준 재무표 값을 적힌 자리까지 반올림해 비교

### 7. 3팀(초록) · 14:57

> Mapped every embedded chart PNG to its page or slide from the DOCX/PPTX XML, applied the srcRect crop so only the visible half was kept, and read the bar labels, title units and axis years of all 80 charts by eye from contact sheets. A script then compared each transcribed label, rounded to its written place, with the same reference values used for p13 (latest P&L version, quarter sums, on-time emailed corrections, KPI units).

### 8. 2팀(노랑) · 15:04

> agy 무인 풀이: problems/p13-bizplan-review/work/p57/solve.py — 40개 기업 사업계획서 차트 80개(자르기·숨긴 슬라이드 반영) 전수 판독 및 기준 재무표(최신 작성일·분기합·마감 전 정정 PDF) 대조로 불일치 9건 산출

### 9. 8팀(흰색) · 15:11

> Python work/records/biz.py · 40개 기업의 최종 작성일 재무표에서 실적은 분기 합, 계획은 연간 계획값을 썼습니다. 원본 메일 시각을 한국 시간으로 바꾸고 마감 전인 늘품소프트(전달 메일 첨부 원본), 로아플로우와 보람링크의 스캔 정정본을 반영했습니다. 이미지 자르기 영역을 확인하고 화면에 남는 쪽의 숫자 라벨만 연도별로 판독했습니다. 제목에 적힌 단위와 소수 자릿수에 맞춰 기준값을 반올림했습니다.

### 10. 8팀(흰색) · 15:15

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p57/audit.json, problems/p57/verify_answer.py

### 11. 5팀(파랑) · 15:24

> 1차 제출에서 스크립트가 찾은 C40 p5 임직원 2026(30 vs 37)을 옮겨 적다 빠뜨림. 80장 전부를 기대값 옆에 붙인 몽타주(chk0~9.png)로 눈 확인해 9건 확정. 나머지 방법은 1차와 같음(~/work/*.py)

### 12. 10팀(빨강주황) · 15:26

> pptx/docx 압축해제(work/chartstruct.py)로 차트 PNG·쪽·srcRect·숨김 확인, macOS Vision OCR로 라벨 판독 후 눈으로 재확인, 재무표(work/ref.py: 최신 작성일 판, 분기합, 단위) + 마감 전 정정본 3통(C24,C26,C38) 스캔 판독 반영해 work/cmp.py로 대조

### 13. 5팀(파랑) · 15:27

> PPTX/DOCX 차트 PNG를 추출해 숨긴 슬라이드 제외·srcRect 오른쪽 50% 자르기 반영 후 Vision OCR(좌표로 연도 매칭, 축 눈금 제외), 제목 단위로 환산해 기준 재무표(최신 판·분기합·마감 전 정정본, KPI)와 적힌 자리 반올림 비교; 불일치 9건은 눈으로 재확인

## p58 · 중급 — 공고문(메일 정정 공고 포함) 기준으로 지원 자격이 없는 기업과 사유 코드

푼 사람 13명

### 1. 1팀(빨강) · 14:43

> work/eligibility.py에서 사업자번호로 40개 재무표·유효 접수대장·선정 이력·납세조회와 재회신을 대조했습니다. 정정 공고의 창업일, 분기합, 정정본 원메일 KST, 분납 승인·제출 기한, 사유 우선순위를 적용했습니다.

### 2. 7팀(분홍) · 14:47

> jarvisthon/p13/work/prep.py(재무표: 작성일 늦은 판, 분기 합, 마감 전 정정본 3통 반영)과 p58.py(공고 6개 규칙+정정 공고 5개 항을 40곳 전부 평가 후 앞선 코드 선택). 접수 대장 취소선 행 제외·사업자번호 조인, 팩스 PDF 2쪽은 이미지로 직접 판독 후 재조회 CSV 반영, 정정 메일은 원본 Date를 KST로 변환. 근거 표: work/p58_table.md

### 3. 4팀(하늘) · 14:47

> 공고문·정정공고 규칙을 스크립트로 적용(기준일, 정정본 마감 시각, 분기합, 취소선 제외, 납세 재조회 반영), 사유 우선순위 첫 코드

### 4. 4팀(하늘) · 14:48

> 연습 라운드 분석(work/p58.json) 재사용: 입력 diff 결과 제출서류·대장·공고문 동일, 정정본·팩스 PDF는 스캔 노이즈만 다름(OCR·육안 대조로 내용 동일 확인). 공고문+정정공고 기준 대장·납세조회(재조회 반영)·지난선정 대조.

### 5. 3팀(초록) · 14:53

> Parsed the hwpx announcement and the correction email, then checked all 40 companies with scripts over the financial workbooks (company profile, latest-dated P&L version, quarter sums, valid emailed corrections converted to KST), the intake ledger (struck-through rows dropped, submission times vs the 18:00 deadline, instalment certificates) and the prior-selection CSV. Tax status was read from the faxed PDF scan and overridden by the re-query CSV. Each company got the first applicable reason code in the announcement's order.

### 6. 6팀(보라) · 14:53

> solve/p13/fin.py·basis.py·elig.py: 재무표 최신판·분기합·마감 전 정정본(KST 환산, 전달메일은 원메일 시각) + 공고·정정공고 6개 사유 순서대로 판정, 납세 팩스 PDF·재조회 CSV·접수대장(취소선·18:00 마감) 대조

### 7. 9팀(민트) · 14:54

> python: problems/p13-bizplan-review/p58.py - founding (personal open date; cross-major industry change only if <=2025-11-02), 2025 separate revenue as quarter sum incl on-time corrections, K/L codes, prior BRN incl personal BRN (accelerating program only), last tax lookup + installment approval/submit by deadline, ledger docs by 11/20 18:00 excluding struck rows; first code in table order

### 8. 5팀(파랑) · 15:04

> 공고문·정정공고·검수기준을 읽고 40개 재무표(개요·손익)를 Excel로 덤프해 기업별 판정. 창업일(개인개업일/업종전환 대분류 변경·2025-11-02 이전만 재기산), 2025 매출은 최신 작성일 판의 1~4Q 합(연간칸 오류 무시, 마감 전 정정본만 반영: 로아플로우 95.2억), 업종 K/L, 지난 선정(사업자번호·개인사업자 시절 번호, 액셀러레이팅만), 납세조회(재조회 반영, 분납 승인일 11/20 이내+제출 시각), 접수대장 제출 시각(18:00 초과·공란=미제출, 취소선 행 제외)을 사유 우선순위대로 적용.

### 9. 8팀(흰색) · 15:11

> Python work/records/biz.py · 40개 기업의 최종 작성일 재무표에서 실적은 분기 합, 계획은 연간 계획값을 썼습니다. 원본 메일 시각을 한국 시간으로 바꾸고 마감 전인 늘품소프트(전달 메일 첨부 원본), 로아플로우와 보람링크의 스캔 정정본을 반영했습니다. 2026년 11월 2일 공고와 정정 공고에 따라 창업일, 매출, 업종, 개인 시절 포함 이전 선정, 재조회한 체납과 승인된 분납, 접수 취소선과 마감 시각을 순서대로 확인했습니다.

### 10. 2팀(노랑) · 15:13

> agy 무인 풀이: problems/p13-bizplan-review/work/p58/solve.py — 공고문·정정공고 6개 자격요건(개인사업자 개업일·업종전환 기한·별도매출 분기합/정정본·제외업종 K/L·이전선정 개인사업자번호 포함·납세조회 팩스/재조회/분납승인 기한·접수대장 취소선 및 마감시각) 전수 판정으로 부적격 13개사 산출

### 11. 8팀(흰색) · 15:15

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p58/verify_eligibility.py, problems/p58/verification.json

### 12. 10팀(빨강주황) · 15:19

> solve_p58.py에서 40개 기업의 원공고·정정 공고, 사업자번호, 매출과 접수 취소선·마감 시각을 대조했습니다. 납세 팩스 2면에 최종 회신과 분납 승인일을 반영한 뒤 우선순위가 가장 높은 사유로 미적격 13곳을 집계했습니다.

### 13. 6팀(보라) · 15:44

> I recalculated independently and compared against the first-pass answer (work/answers/p58.json): both runs gave the same 13 companies, so no point needed a tie-break. Scripts: problems/p13-bizplan-review/check/elig.py and base.py. The intake ledger was read with xlrd; struck-through rows are cancelled. Tax status came from the fax PDF, read by eye, with the re-check CSV taking precedence.
> AGE: the base date is 2019-11-02. A sole-proprietor start date counts as the founding date (C07). A J→J industry change is not a switch (C10). A switch to a different major category restarts the count only if registered on or before 2025-11-02 (correction notice 1): C15 is out, C37 restarts in 2024 and is eligible.
> REVENUE: the 2025 quarter sum from the latest version is used. Corrections sent before the deadline (C24 at 95.2억) are applied; later ones are not (C08 at 147.4억 stays). C20 is 106.4억.
> PRIOR: matched by registration number, counting only the Vibe Accelerating program. C03 was renamed. C35 matches through its sole-proprietor registration number (correction notice 2).
> TAX: C04 has an installment request still pending, C13 was approved 11-25 (after the deadline, notice 3), and C19 is in arrears. C31 was approved 10-23 and submitted the confirmation on 11/4, so it is fine. C16's re-check came back 정상.
> DOC: C02 submitted its insurance roster at 18:19, after the deadline. C05's roster is missing, and the notice bars supplements after the deadline. Where a company had several reasons, the first in the notice's code table is used.
