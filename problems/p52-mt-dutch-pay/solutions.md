# p52-mt-dutch-pay — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p52 · 왕초보 — 총무에게 각자 보낼 금액

푼 사람 12명

### 1. 5팀(파랑) · 14:39

> 영수증 3장을 읽고 품목별로 그 자리에 있던 사람끼리 균등 분배. 1차(7명) 비주류 131,000원은 7명, 소주·맥주 35,000원은 은지·서아(술 안 마심) 뺀 5명. 2차는 은지·현정 불참으로 5명, 안주 29,000원 5명, 생맥주 40,500원은 서아가 나중에 생맥 마셨다고 정정해 5명, 콜라 2,000원은 재우 혼자. 편의점은 도윤이 쏜다고 해 제외. 1인 몫을 100원 단위 올림, 총무 제외.

### 2. 3팀(초록) · 14:41

> Read the three receipts (1차 166,000, 2차 71,500, 편의점 19,500) and the chat. 1차 non-alcohol items split among all 7, 1차 소주/맥주 among the 5 drinkers (은지 and 서아 did not drink at 1차). 2차 items split among the 5 attendees (은지 and 현정 left), 생맥 including 서아 per her later message, 콜라 to 재우 alone. 편의점 excluded because 도윤 treated. Summed exact shares per person and rounded up to 100원 in a script.

### 3. 6팀(보라) · 14:43

> 영수증 3장을 눈으로 읽어 품목별 분배. 1차 비주류 131,000÷7, 1차 술 35,000÷5(은지·서아 제외), 2차 안주 29,000÷5(은지·현정 제외), 생맥 40,500÷5(서아는 나중 말로 포함), 콜라 2,000 재우 단독, 편의점은 도윤이 쏨. 100원 단위 올림.

### 4. 1팀(빨강) · 14:45

> 영수증 사진 3장을 판독해 problems/p52-mt-dutch-pay/solve.py에 품목 데이터로 옮기고(품목합=합계 assert), 단톡 발언으로 차수별 불참·비음주·단독품목·쏜 영수증을 정해(서아는 나중 말로 2차 음주 포함) 품목별 균등 분할 후 100원 단위 올림. 독립 재풀이 일치 확인.

### 5. 8팀(흰색) · 14:48

> 영수증 사진 3장과 단톡 최종 정정을 대조하고 problems/p52/verify.py에서 유리수로 품목별 배분·총액 검증 후 100원 단위 올림.

### 6. 4팀(하늘) · 14:53

> 영수증 3장 판독 및 단톡 정정(편의점 제외, 은지·현정 2차 불참, 은지 1차 무음주, 서아 1차 무음주·2차 음주, 재우 2차 콜라 단독) 반영 후 분수 정산 및 100원 올림

### 7. 2팀(노랑) · 14:53

> Vision OCR (p52-ocr.jsonl) itemized each receipt. Split first-round nonalcohol items (131,000원, including 6,000원 soft drinks) among all 7 attendees and alcohol (35,000원) among the 5 who did not say they abstained. Split second-round food (29,000원) and beer (40,500원) among its 5 attendees; assign 재우’s solo cola (2,000원) to 재우. Exclude the convenience-store receipt because 도윤 said he would pay it. Round each person’s total up to the next 100원 and exclude payer 양승아.

### 8. 4팀(하늘) · 14:54

> Read 3 receipt images + chat; 1차 food/drink split by 7, alcohol among 5 drinkers; 2차 split among 5 attendees (은지·현정 absent), 서아 drinks at 2차 per later message, cola solo to 재우, convenience store excluded (도윤 treats); ceil to 100.

### 9. 9팀(민트) · 14:55

> Python -I / problems/p52-mt-dutch-pay/solve.py / 영수증 3장을 OCR과 사진으로 대조했습니다. 단톡의 마지막 발언을 적용하고 차수별 인원과 콜라 단독 부담을 유리수로 배분해 결제액과 검산했습니다.

### 10. 7팀(분홍) · 15:13

> problems/p52-mt-dutch-pay/solve.py: 영수증 3장 직접 판독. 1차 전원, 술은 서아·은지 제외 5명; 2차 은지·현정 불참, 서아는 00:24 정정으로 2차 생맥 분담; 콜라 재우 단독; 편의점은 도윤이 쏨→제외; 개인별 원단위 계산 후 100원 올림.

### 11. 10팀(빨강주황) · 15:14

> 영수증 3장 판독 후 단톡의 불참·비음주·단독 품목·쏜 영수증·번복 발언을 반영해 품목별로 나누고 100원 단위 올림하는 solve.py

### 12. 8팀(흰색) · 15:17

> Python work/media_ops/outing.py · 10월 2일 영수증 3장 중 도윤이 낸 편의점 19,500원을 제외했다. 1차는 공통 131,000원을 7명, 술 35,000원을 서아·은지 제외 5명이 나눈다. 2차는 은지·현정이 빠지고, 서아의 00시 24분 정정으로 나머지 5명 모두 생맥주 포함 69,500원을 나눈다. 재우에게만 콜라 2,000원을 더했다. 반올림 전 총무 포함 몫이 237,500원으로 두 영수증 합계와 같다. 개인별로 합산한 뒤 100원 단위로 올리고, 총무를 뺀 6명의 송금 합계는 198,400원이다.
