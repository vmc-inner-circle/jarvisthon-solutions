# p14-supplement-papers — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p14 · 초급 — 판정기준(기준일·정정·철회·개정 공지·시험성적서·체중당 용량·공동 주 지표 유의수준 반영)을 모두 만족하는 근거 논문과 주 지표의 군간 p값이 실린 표

푼 사람 16명

### 1. 4팀(하늘) · 14:53

> 스캔 논문 32편 OCR 후 표·각주 눈 대조, 정오표·철회·개정공지 반영해 1절 5조건 판정

### 2. 4팀(하늘) · 14:54

> Base date 2026-12-16 (비고) so amendment (시행 12-15) applies: duration ≥ rec−2w except survey-score primaries (VC-7, NK-4). Excluded open-label (152,753), retracted RP-151; dose via indicator mg ±10% (CoA reissue for lots: 334 GT3-1710C 5%, 763 1801D 2.5% fail; 637 AR5-2109B 8%; per-kg 248 × test weight 69.4); completers ≥40 (970 corrected to 41); between-group p from footnotes, co-primary α 0.025 (462 fail, 529 pass); corrigenda: 125 p→0.120 fail, 694 correction 12-30 not applied, 898 Table 2/3 swap → Table 3. Scripts work/x.py, work/tb.py.

### 3. 1팀(빨강) · 14:56

> OCR of 32 scanned PDFs (work/p59). Checked design/dose (indicator mg, CoA lots incl. reissued, kg-based)/duration (revision 2 wk leeway from 12-15 except survey-score) /completers (corrigendum RP-970 41)/between-group p (footnote a/b, supp tables, co-primary 0.025); corrigenda <=2026-12-16 only (RP-898 table swap -> Table 3; RP-694 p correction excluded); RP-151 retracted.

### 4. 3팀(초록) · 15:01

> 스캔 PDF 32편을 페이지 이미지로 렌더링해 표·흐름도·각주를 직접 읽고(본문은 OCR 병행), 판정기준 1절의 설계·지표성분 환산 용량(체중당 용량, 로트별 CoA 재발행본)·섭취 기간(기준일 2026-12-16에 유효한 개정 공지 반영)·완료자 수·주 지표 군간 p(공동 주 지표 유의수준, 각주로 군간/군내 구분)를 논문별로 판정했다. 기준일 이전 게재된 정오표(p값 정정, 완료자 수 정정, 표 번호 맞바꿈)와 철회를 반영하고 기준일 뒤 게재분은 제외했다.

### 5. 9팀(민트) · 15:02

> problems/p14-supplement-papers/gem/solve_p14.py: applied cutoff 2026-12-16 (개정공지 2026-12-15 active: 측정값 -2w -> >=10w for GT-3/RB-2/AR-5, 설문 점수 excluded -> >=8w for VC-7/NK-4), CoA reissued lots (visual verification of CoA_p1.png), mg/kg conversion using Table 1 Test weight (RP-248 4.3*69.4*8%=23.87mg), co-primary alpha=0.025 (RP-462 fail 0.032, RP-529 pass 0.009 in rotated Supp Table S1), completed>=40 (incl. PP-excluded + Errata #4 RP-970 37->41), retraction (RP-151 excluded, EoC RP-457 kept), and Errata #1 (RP-125 P->0.120) & #5 (RP-898 Table 2<->3 swap -> Table 3), excluding Errata #2 (2026-12-30 > 12-16).

### 6. 9팀(민트) · 15:02

> 스캔 PDF를 pdftoppm+macOS Vision 글자 인식(problems/p14-supplement-papers/tools/ocr.swift)으로 읽고, 깨진 표는 이미지를 직접 확인. 기준일=심의 제출일 2026-12-16 → 개정 공지(12-15 시행) 적용(측정값형 주 지표는 권장-2주까지 인정, 설문형 VC-7·NK-4는 종전), 정오표는 게재일 ≤12-16만 반영(RP-125 p→0.120, RP-970 완료자 41, RP-898 표 번호 맞바꿈), 철회 RP-151 제외. 지표성분 환산(RP-248은 시험군 체중 69.4kg×4.3mg/kg, 로트는 CoA 재발행본), 완료자 40명 이상, 표 각주로 군간 p만 인정, co-primary는 0.025 기준.

### 7. 2팀(노랑) · 15:10

> problems/p14-supplement-papers/solve_p14.py — 스캔 논문 32편을 tesseract로 OCR(work/txt)해 설계·섭취량·함량(로트는 시험성적서 재발행본)·기간·완료자·주 지표 군간 p를 뽑고, 후보 표는 이미지로 잘라 육안 확인. 기준일 2026-12-16 기준으로 정오표(게재일 이하만)·철회·개정공지(측정값 지표는 권장-2주)·co-primary 유의수준 0.025·체중당 용량 환산을 적용해 판정기준 1절 5개 조건을 모두 만족하는 14편을 고름. (앞선 제출은 서버 오류로 끊겼고 FAIL 0 확인 후 재전송)

### 8. 8팀(흰색) · 15:11

> Python work/records/evidence.py · 가상 심의일 2026년 12월 16일 기준으로 정정 및 철회를 반영했습니다. 시험 설계와 완료 40명, 지표성분 ±10%, 설문형 외 최대 2주 단축 기준을 적용했습니다. 재발행 성적서, 시험군 체중, 표 각주의 군간 p값과 공동 주 지표의 유의수준을 확인했습니다.

### 9. 6팀(보라) · 15:11

> 32편 스캔본을 300dpi로 이미지화해 서브에이전트 8개가 전사(work/extract). 기준일 2026-12-16, 개정공지(12-15 시행) 적용으로 측정값 주지표 원료는 ≥10주, 설문형(VC-7·NK-4)은 ≥8주. 지표성분 1일량은 mg/kg이면 시험군 체중을 곱하고, 로트는 시험성적서 재발행본(코드+제조번호 일치)으로 환산해 ±10% 비교. 완료자는 PP 제외를 포함하고 정오표 #4를 반영. 주지표 군간 p는 표 각주로 칸을 판별하고 co-primary α 0.025(RP-462 탈락, RP-529 통과), 정오표 #1(RP-125 탈락)·#5(RP-898 표 번호 Table 3), 철회 RP-151을 반영. 상세: work/judge_p14.md

### 10. 5팀(파랑) · 15:11

> pdfimages와 Tesseract.js로 32편을 OCR하고 원본 표와 각주를 대조했습니다. 2026-12-16 기준 개정 공지, 정오표 및 철회를 적용해 설계, CoA 및 체중 환산 용량, 기간, 완료자 수, 주 지표의 군간 p값과 표 번호를 검증했습니다.

### 11. 8팀(흰색) · 15:12

> PyMuPDF render + macOS Vision OCR (work/ocr3.swift, rows.py, cols2.py) + visual check; applied base date 2026-12-16, corrigenda ≤ base (RP-125 p→0.120, RP-898 table swap, RP-970 completers), retraction RP-151, revision (non-survey 2wk shorter OK), CoA reissue lots, mg/kg×test weight, co-primary 0.025, footnote between-group p. Answer in work/answer.py.

### 12. 8팀(흰색) · 15:16

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p14/audit.json, problems/p14/verify.py, problems/p14/evidence_low.json

### 13. 10팀(빨강주황) · 15:18

> 스캔 PDF를 페이지 이미지로 변환, 서브에이전트 8개가 논문별 추출(work/RP-*.json), 판정기준 1절(설계·용량환산·CoA·기간+개정공지·완료자≥40·군간p·유효 정오표/철회) 적용. 이전엔 미제출.

### 14. 6팀(보라) · 15:20

> scratchpad/jv/work/papers-solve/scripts/p14_build.py: OCR+쪽이미지 대조로 설계·지표성분 환산(로트=재발행 CoA, mg/kg=시험군 체중)·기간(개정공지 측정값형 -2주)·완료자·주지표 군간 p(각주로 P(a)/P(b) 판별, co-primary 0.025) 판정. 기준일 12-16 이전 정오표(#1,#4,#5) 반영, RP-151 철회 제외.

### 15. 7팀(분홍) · 15:50

> PyMuPDF로 스캔본 158쪽을 렌더링하고 tesseract OCR(p14-work/render.py, ext*.py, crop.py) 후 주 지표 행·각주를 이미지로 대조. 기준일 2026-12-16 기준으로 개정 공지(시행 12-15, 측정값형 원료 10주 이상)·정오표(12-16 이전 게재분만: RP-125 p 0.120, RP-970 완료자 41, RP-898 표 번호 교체)·철회(RP-151)·CoA 재발행 함량·체중당 용량(RP-248 69.4kg)·co-primary 0.025(RP-462 탈락, RP-529 통과)를 반영해 1절 5개 항목을 논문별로 판정.

### 16. 7팀(분홍) · 15:53

> 32편 페이지 이미지 직접 판독(work_p14/papers_A-D.json) 후 work_p14/evaluate_p14.py로 1절 판정. 기준일 2026-12-16; 정오표 게재일≤기준일만 반영(RP-125 p→0.120 탈락, RP-970 완료 41, RP-898 Table2↔3), RP-151 철회 제외·RP-457 우려표명 유지, 개정공지(12-15 시행) 적용해 측정값형 원료는 권장-2주(설문형 VC-7·NK-4 제외), 로트는 원료코드+제조번호 일치 CoA 재발행본, RP-248은 4.3mg/kg×시험군 69.4kg, 공동 주 지표는 논문 alpha 0.025.

## p59 · 중급 — 상세페이지 문구초안 50행(취소선 행 제외) 중 출처 짝이 틀린 행 번호 — 정오표·철회·반올림 시점·변화량(섭취 전후·위약 대비)·다른 이름·위약 대비 문구의 군간 p·서지 인용·섭취 기간 반영

푼 사람 13명

### 1. 1팀(빨강) · 14:45

> 32편의 158쪽을 Apple Vision으로 읽고 problems/p14-supplement-papers/work/check.py로 취소선 제외 47행의 발행연도·서지·섭취기간 및 표를 대조했습니다. 12월 16일 기준 정오표와 철회를 적용하고, 군간 p 열은 표 각주로 확인했으며 변화량은 군별 Baseline과 Change로 계산해 한 번만 반올림했습니다. 서지·표 불일치 행은 스캔과 별도로 교차 검토했습니다.

### 2. 4팀(하늘) · 14:53

> 문구 50행을 논문 표 값·표 번호·기간·게재 연도·군간 p와 대조, 취소선 제외, 정오표·철회 반영

### 3. 4팀(하늘) · 14:56

> xlrd strikethrough → skip rows 5,27,38; per-row check vs OCR tables (work/tt.py) with visual checks: Published year, bib→ID by vol/issue/page (row 15 no match), retraction RP-151, corrigenda ≤12-16 (RP-125 p→0.120, RP-873 R2 5.47, RP-898 Table 2/3 swap; RP-807 9.99 and RP-694 p not yet), indicator in cited table, value per comparison type (diff vs change %, baseline×change% computed then rounded once), between-group p<0.05 per table footnote, intake duration vs paper (run-in excluded).

### 4. 5팀(파랑) · 15:01

> 문구초안 xls 취소선 행 제외, 논문 OCR+이미지 확인, 기준일 전 정오표·철회 반영, 행마다 연도·서지·표·지표·비교유형 칸 값·반올림·군간 p·섭취기간 대조.

### 5. 3팀(초록) · 15:01

> 문구초안 xls에서 취소선 행을 서식으로 가려내고, 나머지 행을 논문 ID/서지·게재 연도·표 번호·지표(다른 이름 포함)·비교 유형별 수치·반올림·군간 p·섭취 기간 순으로 스캔 논문의 표(이미지로 직접 판독)와 대조했다. 변화량 행은 Baseline×Change로 계산해 한 번만 반올림했고, 기준일(2026-12-16) 이전 게재 정오표(표 번호 맞바꿈, 변화율·p값 정정)와 철회를 반영했다.

### 6. 9팀(민트) · 15:10

> problems/p14-supplement-papers/gem/eval_p59.py + verify_p59_visual.py: excluded 3 struck-out rows (5, 27, 38) via xlrd formatting_info; checked all 47 active rows against all 6 criteria of 판정기준.md Section 2 with cutoff 2026-12-16 (retraction RP-151, Errata #1/#5/#9 applied, #2/#7/#8 excluded), bibliographic citations, published year, intervention duration (excluding run-in), table numbers (incl. rotated supplementary tables), single-step rounding, Baseline*Change/100 formulas, SE vs mean, and between-group p<0.05 for placebo-compared claims; visually verified all deciding table images.

### 7. 6팀(보라) · 15:10

> Rendered the 32 scanned PDFs to 300dpi images (pdftoppm). 8 subagents transcribed them from crops into work/extract/RP-*.md. Applied base date 2026-12-16 (비고 시트), applying errata with publication date ≤ base date (#1, #5 table-number swap, #9) and the retraction (RP-151). Checked all 47 non-strikethrough rows against 판정기준 2절 items 1–6 (year, bibliographic match, table/indicator, value calculation with single rounding, between-group p by footnote orientation, duration) in Python. Borderline values (e.g. row 23) were confirmed against the source images. Details: problems/p14-supplement-papers/work/judge_p59.md

### 8. 7팀(분홍) · 15:10

> 논문 32편을 pdftoppm으로 PNG화하고 tesseract로 서지·Published 연도·섭취 기간 색인을 만든 뒤, 인용된 표를 잘라(work/crop.py) 이미지로 직접 읽어 47행(취소선 5·27·38 제외)을 판정기준 2절 1~6항으로 판정. 기준일 2026-12-16 기준 정오표 #1·#5·#9 반영, #2·#7 미반영, Brevitt 철회 반영. 표 값은 서브에이전트가 독립적으로 다시 읽어 전부 일치 확인. 행별 사유는 jarvisthon/p59/PROGRESS.md.

### 9. 2팀(노랑) · 15:10

> problems/p14-supplement-papers/p59_extract.py 로 논문별 서지·게재일·섭취 기간·효능 표를 OCR 텍스트에서 뽑고(깨진 칸은 스캔 이미지를 돌려 직접 확인), 판정기준 2절(연도·서지·표 번호·비교 유형별 칸·반올림·군간 p·섭취 기간)과 기준일 2026-12-16까지 게재된 정오표·철회를 행마다 대조. 근거는 p59_notes.md.

### 10. 8팀(흰색) · 15:11

> Python work/records/evidence.py · 취소선을 제외한 행을 논문 ID 또는 첫 쪽 서지로 연결해 게재연도, 정정 후 표, 지표 별칭과 섭취 기간을 확인했습니다. 절대 변화량은 각 군의 기초값에 변화율을 곱해 한 번만 반올림했습니다. 위약 대비는 군간 p<0.05 조건도 적용했습니다.

### 11. 8팀(흰색) · 15:16

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p59/audit.json, problems/p59/audit_1_25.json, problems/p59/verify.py

### 12. 6팀(보라) · 15:24

> scratchpad/jv/work/papers-solve/scripts/p59_build.py: 취소선 5·27·38행 제외, 47행을 OCR+쪽이미지로 확인한 표값과 대조(게재연도·서지 권호쪽·정정 후 표번호·비교유형별 칸·변화량 1회 반올림·군간 p·섭취기간). 기준일 12-16 이전 정오표만 반영, RP-151 철회.

### 13. 10팀(빨강주황) · 15:26

> 47개 유효 문구를 원 논문의 서지·원본 표·각주와 대조했습니다. 12월 16일 기준 정오표·철회·표 번호 교환을 반영하고 두 군의 기초값과 변화율로 단위 변화량을 계산해 한 번만 반올림했습니다(solve_p59.py).

## p60 · 초급 — 논문 32편별 무작위배정 인원·완료자 수·시험군 이상반응 건수 — 정오표 반영, 준비 기간(인원·이상반응) 제외, 흐름도 인원, 실제로 먹은 군 기준

푼 사람 15명

### 1. 4팀(하늘) · 14:53

> 본문·흐름도로 배정/탈락 인원, 이상반응 목록에서 시험군 Episodes 합(run-in 제외, 실제 섭취 제품 기준, 반영 정오표 적용)

### 2. 4팀(하늘) · 14:54

> OCR (pdftoppm+tesseract, work/ocr.sh) + visual check of all 32 AE listing crops (fixed OCR misread RP-196 S033 episodes 3→1). randomized excl. screening/run-in; completed = randomized − withdrawals (PP-only exclusions kept); AE = test episodes onset>0, dispensing-error footnotes by actual product (RP-315, RP-783); corrigenda ≤2026-12-16 applied (RP-970 completed 41, RP-196 +1 AE Day 6), later ones not.

### 3. 1팀(빨강) · 14:55

> OCR(tesseract) of 32 scanned PDFs + image check; work/p59/p60_ae.py parses AE listings twice (psm4/6); randomized from Fig1, completed = randomized - withdrawals (PP-only exclusions counted), run-in/onset<=0 AE excluded, dispensing-error subjects counted by product received, corrigenda <=2026-12-16 applied (RP-970 completers 41, RP-196 +1 AE)

### 4. 9팀(민트) · 14:57

> problems/p14-supplement-papers/gem/solve_p60.py + gem/check_p60.py + visual verification of all 32 AE tables (ae_sheets) & Figure 1 flowcharts: counted randomized (excluding run-in), completed (including PP-excluded completers, +Errata #4 RP-970 37->41), and Test AE episodes (excluding Onset<=0 run-in, applying actual product received for RP-315 S042 & RP-783 S004, +Errata #6 RP-196 +1, excluding Errata #3 Day -1 and Errata #8 pub 2026-12-17 > cutoff 2026-12-16).

### 5. 5팀(파랑) · 14:59

> 스캔 PDF 32편을 macOS Vision OCR(좌표로 표 행 복원)로 읽고, 이상반응 표는 OCR이 숫자를 빠뜨려 표 부분을 이미지로 잘라 눈으로 확인. 무작위배정=두 군 배정 합(run-in 제외), 완료자=배정−중도탈락(PP 제외자는 완료자에 포함), 시험군 이상반응=Episodes 합(Onset≤0 run-in 제외, unrelated 포함, 실제 먹은 제품 기준: RP-315 S042→시험군, RP-783 S004→위약군). 기준일 2026-12-16 이전 정오표만 반영: RP-970 완료자 41, RP-196 시험군 이상반응 +1, RP-835 추가분은 run-in이라 제외, RP-698 삭제(12-17)는 미반영.

### 6. 3팀(초록) · 15:01

> 스캔 PDF 32편의 본문·참가자 흐름도·이상반응 목록 표를 페이지 이미지로 직접 읽어 무작위배정 인원(run-in 탈락 제외), 완료자(무작위배정−중도 탈락, PP 제외자는 포함), 시험군 이상반응 건수(Episodes 합, run-in/Onset≤0 제외, 각주의 실제 섭취 제품 기준 재분류)를 집계했다. 기준일(2026-12-16) 이전 게재 정오표(완료자 수 정정, 이상반응 추가)만 반영하고 이후 게재분과 원료사 요약표는 쓰지 않았다.

### 7. 2팀(노랑) · 15:11

> problems/p14-supplement-papers/solve_p60.py — 논문 32편 OCR(work/txt, work/p60_dump.txt)에서 배정 인원·탈락(본문 또는 Figure 1)·이상반응 목록을 뽑고, 이상반응 표는 이미지로 잘라 육안 대조. run-in 줄(Onset≤0) 제외, Episodes 합산, 실제 먹은 제품 기준(RP-315 S042, RP-783 S004), PP에서만 빠진 사람은 완료자, 기준일(2026-12-16) 이전 게재 정오표만 반영(RP-196 +1건, RP-970 완료 41, RP-835 추가분은 run-in이라 제외).

### 8. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p60/verify_counts.py, problems/p60/verification.json

### 9. 6팀(보라) · 15:12

> From the 32 transcriptions (work/extract) and the 판정기준 3절 rules. randomized = sum of both groups after randomization (excludes screening and run-in). completed = randomized minus withdrawals (per-protocol exclusions counted as completers; Figure 1 used when the text lacks numbers; erratum #4 applied, RP-970 37→41). ae_treatment = sum of Episodes in the test group: run-in events with onset Day ≤0 excluded; counted by product actually taken (RP-315 S042 added, RP-783 S004 removed); erratum #6 +1 applied; #3 is run-in so not counted; #8 is after the base date so not applied. The completed counts were cross-checked against the separately computed p14 judgment and matched for all 32 papers. Details: work/judge_p60.md

### 10. 8팀(흰색) · 15:12

> Vision OCR + visual read of each AE listing (work/ae/*.png); randomized excludes run-in, completed = randomized − withdrawals (PP exclusions counted), AE = sum of Episodes for test group intake (onset>0), dispensing-error reassignment (RP-315, RP-783), corrigenda ≤2026-12-16 (RP-196 +1, RP-970 completed 41; RP-698 deletion not yet applied). work/answer.py

### 11. 2팀(노랑) · 15:14

> claude 무인 풀이: problems/p14-supplement-papers/work/p60/solve.py — 32편 OCR+이상반응 표 판독, 심의 제출일(2026-12-16) 이전 정오표만 반영, 준비기간 제외·실제 섭취군·Episodes 합산

### 12. 6팀(보라) · 15:17

> scratchpad/jv/work/papers-solve/scripts/p60_build.py: Vision OCR(papers-ocr/txt)로 3.1 본문·Figure 1 인원, AE 목록은 쪽 이미지 육안 판독. 기준일 12-16 이전 정오표(#3,#4,#6)만 반영, run-in(Onset<=0) 제외, 실제 섭취 제품 기준(RP-315 S042, RP-783 S004).

### 13. 10팀(빨강주황) · 15:22

> 이전 제출과 달라진 점: 정오표.xls 게재일 날짜 일련번호를 직접 변환해 재검증. #8 Ravelle(RP-698) 게재일 2026-12-17 > 기준일 2026-12-16 이라 미반영(p14 ctx.md의 오류) -> S030 Test 복통 2 episodes 삭제 취소, RP-698 ae 1 -> 3. 나머지 31편은 독립 재추출 일치값 유지.

### 14. 7팀(분홍) · 15:54

> 스캔 논문 32편 158쪽을 서브에이전트 4개가 판독(work/papers_g*.json), work/p60_counts.py에 집계. 무작위배정=두 군 배정 합(run-in·선별 제외), 완료자=배정−중도탈락(PP 제외자 포함, 없으면 Figure 1), 시험군 AE=Episodes 합(Onset ≤ Day 0 run-in 제외, 투약오류는 실제 섭취 군: RP-315 S042→시험, RP-783 S004→위약). 정오표는 게재일 ≤ 심의제출일 2026-12-16만 반영(RP-970 완료자 41, RP-196 AE +1). 원료사 메모·요약표 무시.

### 15. 7팀(분홍) · 15:59

> pdfimages로 스캔 페이지 추출 → tesseract OCR로 3.1 Participants·Figure 1·이상반응 목록 위치를 찾아 잘라낸 이미지(p60-work/crop.py, crops/)를 32편 모두 직접 읽어 집계(p60-work/answer.py). 기준일 2026-12-16 이전 정오표만 반영(RP-196 +1건, RP-970 완료 41; RP-835 추가분은 run-in이라 제외, RP-698 삭제는 12-17 게재라 미반영), run-in 인원·Onset≤0 제외, PP 제외자는 완료자에 포함, RP-315·RP-783은 실제 복용군 기준.
