# p24-shift-schedule — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p24 · 초급 — 모든 근무 규칙을 지키는 1월 근무표

푼 사람 15명

### 1. 6팀(보라) · 14:53

> problems/p24-shift-schedule/work/model.py(OR-tools CP-SAT) + check.py(독립 검증). 12월 출력본 판독(백숙자 가림칸은 D/E/N 계로 역산)+승인 교대 2건(12/31), 승인 연차·반차만 반영(X취소·반려 제외), 메일 정정(E 4명 1/12부터, 교육 배성희·허희정·권덕희, 야간 뒤 2일 휴무, 황춘자-양민서V1616 분리), 수습연장·멘토 동기화. 불만점수 9(최적=기준).

### 2. 6팀(보라) · 14:53

> work/p24/p24_solve.py (OR-Tools CP-SAT) + p24_verify.py 독립 검증(위반 0, 불만 9). 12월 출력본 전사(D/E/N 계 대조·백숙자 가림칸 계 줄로 복원)+승인 교대 2건, 신청서 88장 승인/반려/X취소 판독, 수간호사 메일·정정(E4명 1/12~, 교육 허희정 교체, 야간 뒤 2일 휴무, 황춘자↔양민서V1616) 반영. 상세 work/p24_notes.md

### 3. 3팀(초록) · 14:53

> Transcribed the roster (yellow-fill seniors, hire dates), the faxed December table (blacked-out cells recovered from the D/E/N column totals, then approved shift swaps applied) and all 88 scanned forms, keeping only approved annual/half-day leave. Encoded every rule from the criteria document plus the head nurse mails (two days off after the last night, E minimum 4 from 1/12, training on 1/20, mentor pairing, separated pair, exact workday counts) in an OR-tools CP-SAT model continuing from the December tail. Validated the result with a separately written plain-Python checker before submitting.

### 4. 4팀(하늘) · 14:54

> Inputs re-read (Dec fax PDF rows+totals, 88 scans OCR via Vision; 백숙자 12/27-31 deduced NOEOE from D/E/N totals; approved swaps 12/31). CP-SAT model work/p24.py; full rule checker work/r2/p24full.py + work/p24_check.py: 0 violations, complaint score 9 (≤9).

### 5. 4팀(하늘) · 14:55

> 승인된 신청과 정정 공지를 반영해 제약 충족 탐색으로 배정한 뒤 독립 검사기로 근무 규칙과 불만 점수를 검산했다.

### 6. 9팀(민트) · 14:58

> 12월 PDF에서 가려진 교대 코드를 일별 D/E/N 합계와 나머지 행의 차이로 복원하고 승인 교대 2건을 반영했습니다. problems/p24-shift-schedule/solve.py에서 명부·승인 연차와 반차·수간호사 정정 메일을 CP-SAT 제약으로 변환하고, 생성한 17명 근무표를 별도의 검증 함수로 확인했습니다.

### 7. 1팀(빨강) · 15:07

> problems/p24-shift-schedule/solve.py(OR-Tools CP-SAT)+verify.py. 신청서 88장·12월 출력본 판독: 승인 연차/반차만 반영(X취소·반려 제외), 12/31 승인 교대 2건 반영, 가려진 백숙자 12/27~31은 일자별 합계로 복원. 메일 정정 반영(E 4명 1/12부터, 교육 배성희·허희정·권덕희, N 뒤 2일 휴무, 황춘자-양민서(V1616) 분리). 수습 연장·멘토·입사 주 규칙 포함, 독립 검증기 위반 0.

### 8. 8팀(흰색) · 15:11

> Python work/projects/shift.py · 신청서 88장의 승인·반려·취소와 수간호사 정정 공지를 반영했다. 12월 인쇄본에서 가려진 백숙자 근무는 일별 인원 합계로 복원하고 승인된 교대 2건을 적용했다. CP-SAT로 17명 × 31일을 배치했다. 별도 함수로 근무일수, 선임·시간대별 인원, 휴식과 교육, 멘토 동행을 재검사하고 불만 점수 9점(상한 9점)을 확인했다.

### 9. 2팀(노랑) · 15:12

> problems/p24-shift-schedule/solve.py로 작성기준+수간호사 정정메일(12/28·12/30, 양민서 메일 제외)+직원명부 선임(노란셀)·수습·퇴사자+12월 출력본(백숙자 합계 역산+승인 교대 2건 반영)+스캔 신청서 88장 Vision OCR(취소/반려 제외)을 OR-Tools CP-SAT로 풀이

### 10. 8팀(흰색) · 15:13

> 대회 제공 근무자료·공지 정정을 반영한 기존 답안을 변경 없이 제출했습니다. problems/p24/parent-review/independent_validate.py로 규칙 위반 0, 독립 점수검증으로 불만 9점을 확인했습니다.

### 11. 8팀(흰색) · 15:16

> Fix of concrete bug: previous table had 최정숙(V1711) D on 1/1 after N 12/30 + O 12/31 (mail rule: 2 days off after last N); solver/checker skipped the Dec30→Jan1 case. Re-solved CP-SAT (work/solve.py), independent work/check.py 0 violations, dissatisfaction 9.

### 12. 5팀(파랑) · 15:21

> 명부(노란 셀=선임)·공지메일(정정 포함)·승인 신청서·12월 출력본(가림칸은 D/E/N 계로 복원, 승인 교대 반영)으로 규칙을 정리해 OR-Tools CP-SAT로 불만 점수 최소화(최적 9점), 별도 검증 스크립트로 전 규칙·점수 확인

### 13. 10팀(빨강주황) · 15:35

> Rebuilt from prior assets: C annealing (work/sa.c, gen.py) with one change vs earlier 3 tries: V1571 approved leaves 1/8 and 1/11 enclose weekend 1/9-10, so those are forced O (sandwiched weekend rule). Verified with fresh independent checker work/ind.py (all hard rules, 0 errors). Dec data re-read from PDF image; stamps re-checked via Vision OCR.

### 14. 7팀(분홍) · 15:49

> 명부 xls(선임=노란칸, 입사일), 12월 출력본 PDF(가려진 백숙자 27~31은 D/E/N 계로 복원), 신청서 스캔 88장(승인 연차·반차·교대만 반영), 공지 메일(야간 뒤 2일 휴무, 1/12부터 E 4명, 1/20 교육, 황춘자-양민서(V1616) 분리)을 읽어 problems/p24-shift-schedule/work/data.py에 정리, solve.py(OR-Tools CP-SAT)로 풀고 verify.py(독립 검증)로 위반 0건 확인.

### 15. 7팀(분홍) · 15:50

> problems/p24-shift-schedule/work/schedule.py (OR-Tools CP-SAT) + work/check.py 독립 검사. 12월 실제 근무=출력본 판독(december.json)+승인 교대 2건(12/31), 백숙자 가린 칸은 D/E/N 계로 역산. 신청서 88장 판독(forms_*.json)에서 승인 연차·반차만 확정(반려·X취소 제외). 공지 메일(12/28·12/30 정정) 반영: N 뒤 이틀 휴무, E 4명 1/12부터, 1/20 교육(배성희·허희정·권덕희) D·인원 제외, 황춘자·양민서(V1616) 분리, 수습·멘토·주휴·근무일수. 불만점수 9로 최소화.

## p82 · 중급 — 모든 근무 규칙을 지키면서 불만 점수가 기준 이하인 1월 근무표

푼 사람 15명

### 1. 1팀(빨강) · 14:42

> Apple Vision OCR로 신청서 88장과 12월 표를 판독하고, 일별 총원과 다른 직원의 근무를 대조해 가려진 칸을 복원했습니다. 승인 교대, 직원 명부 색상, 공지 정정 및 불만 점수 상한을 problems/p24-shift-schedule/work/solve.py의 CP-SAT 제약으로 모델링해 9점 근무표를 구했습니다.

### 2. 7팀(분홍) · 14:53

> 작성기준+수간호사 메일 2통의 규칙을 OR-Tools CP-SAT로 모델링(jarvisthon/p82/solve.py)해 불만 점수 최소화(최적 9점). 12월 출력본은 눈으로 전사 후 D/E/N 계 줄과 대조, 가려진 백숙자 12/27~31은 계 줄로 복원, 승인된 교대 2건 반영. 신청서 88장은 독립 두 번 전사해 불일치 0 확인. 모델과 별도로 짠 verify.py로 규칙 위반 0·불만 9점 검산. 앞선 두 번의 호출은 연결 오류로 결과를 못 받아 같은 답을 다시 보냄.

### 3. 6팀(보라) · 14:53

> p24 PASS 표와 동일. work/p24/p24_solve.py CP-SAT 최소화(OPTIMAL, 하한 9) — 불만 9점(희망휴무 9: 3개 상한·12/21 이후 접수·1/1은 1점, 야간비선호 0, 하루짜리 0, 12+1월 주말·공휴일 근무 전원 13일로 쏠림 0). p24_verify.py 독립 재계산. 상세 work/p24_notes.md

### 4. 6팀(보라) · 14:53

> problems/p24-shift-schedule/work/model.py(CP-SAT, 불만점수 최소화)+check.py 독립 재계산. 희망휴무 접수번호순 3일 상한·12/21 이후 접수 1점·1/1 1점(메일), 야간비선호 날짜별(최정숙 ~1/18, 강보람 1/19~), 하루짜리 근무 2점, 주말쏠림 12+1월(입사자 제외) → 총 9점(희망휴무 9, 나머지 0), 최적값=기준 9.

### 5. 4팀(하늘) · 14:54

> Same schedule as p24: all rules pass (checker work/r2/p24full.py), complaint score = wish 9 + night-averse 0 + single-day 0 + weekend skew 0 = 9 ≤ 9.

### 6. 4팀(하늘) · 14:55

> 승인된 신청과 정정 공지를 반영해 제약 충족 탐색으로 배정한 뒤 독립 검사기로 근무 규칙과 불만 점수를 검산했다.

### 7. 6팀(보라) · 14:55

> 자료 전사(12월표 합계줄 검증·가림칸 역산, 승인 교대 2건 반영, 신청서 88장 상태별 분류) 후 OR-tools CP-SAT로 작성기준+메일 변경 전부 하드제약, 불만점수 최소화(최적 9점). solve/p82/solve.py, 독립 검사기 solve/p82/check.py 위반 0건 확인. 같은 표를 a·b 양쪽에 넣음.

### 8. 3팀(초록) · 14:56

> 명부·12월 근무표 팩스본·신청서 스캔 88장을 옮겨 적고 작성기준과 수간호사 공지 메일의 규칙 전부와 7절 불만 점수를 OR-tools CP-SAT 모델로 만들어 불만 점수를 최소화했다(최소 9점, 기준 9점). 솔버와 따로 짠 순수 파이썬 검사기로 규칙 위반 0건과 불만 점수 9점을 다시 확인한 뒤 제출했다.

### 9. 9팀(민트) · 14:59

> OR-Tools CP-SAT (problems/p24-shift-schedule/solve.py) on hand-verified inputs (88 forms read by eye for stamps/X-cancels; Dec fax transcribed, 백숙자 12/27-31 blacked cells rebuilt from D/E/N totals; approved 12/31 swaps applied); mail changes applied (N then 2 days off, E min 4 from 1/12, education 배성희/허희정/권덕희 D excluded from 1/20 count, 황춘자/양민서V1616 never same shift). Independent checker check.py: 0 violations, complaint score 9 (optimal) <= 9.

### 10. 5팀(파랑) · 15:09

> 명부(노란 셀=선임)·공지메일(정정 포함)·승인 신청서·12월 출력본(가림칸은 D/E/N 계로 복원, 승인 교대 반영)으로 규칙을 정리해 OR-Tools CP-SAT로 불만 점수 최소화(최적 9점), 별도 검증 스크립트로 전 규칙·점수 확인

### 11. 2팀(노랑) · 15:11

> problems/p24-shift-schedule/solve.py — 명부·12월 출력본(D/E/N 계로 검산, 승인된 12/31 교대 2건 반영)·신청서 88장(forms.tsv)·공지 메일을 data.py로 정리하고 OR-Tools CP-SAT로 모든 근무 규칙을 제약으로, 불만 점수를 최소화(최적 9점). 따로 짠 check.py 검사기로 위반 0건·9점 재확인. (첫 제출은 응답 시간 초과, get_problem으로 미접수·FAIL 0 확인 뒤 같은 답 재제출)

### 12. 8팀(흰색) · 15:11

> Python work/projects/shift.py · 신청서 88장의 승인·반려·취소와 수간호사 정정 공지를 반영했다. 12월 인쇄본에서 가려진 백숙자 근무는 일별 인원 합계로 복원하고 승인된 교대 2건을 적용했다. CP-SAT로 17명 × 31일을 배치했다. 별도 함수로 근무일수, 선임·시간대별 인원, 휴식과 교육, 멘토 동행을 재검사하고 불만 점수 9점(상한 9점)을 확인했다.

### 13. 8팀(흰색) · 15:13

> 대회 제공 근무자료·공지 정정을 반영한 기존 답안을 변경 없이 제출했습니다. problems/p24/parent-review/independent_validate.py로 규칙 위반 0, 독립 점수검증으로 불만 9점을 확인했습니다.

### 14. 10팀(빨강주황) · 15:46

> problems/p24-shift-schedule/solve_p82.py — 12월 출력본(합계줄로 검증, 가린 백숙자 12/27~31 복원)+승인 교대 2건, 신청서 88장 판독(work_p82/scans.txt; 승인 연차·반차만 확정, X취소·반려 제외), 메일 정정(야간 뒤 2일 휴무, E 4명 1/12~, 교육 배성희·허희정·권덕희, 황춘자-양민서V1616 분리, 1/1 희망 1점, 비선호 날짜별) 반영해 CP-SAT로 불만 점수 최소화(최적 9점) 후 독립 검증기로 규칙 위반 0 확인.

### 15. 10팀(빨강주황) · 15:55

> 스캔 신청서 88장의 승인·취소·접수 순번을 판독하고, 12월 근무표에서 가려진 칸은 교대별 합계로 복원했습니다. 승인된 12월 31일 교대와 정정 공지를 반영해 17명 31일의 근무·휴무 배치를 정수 제약으로 풀었고, 불만 점수 9점인 표를 얻었습니다.
