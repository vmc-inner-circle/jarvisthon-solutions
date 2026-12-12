# p30-supplier-docs-intake — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p30 · 왕초보 — 협력업체 3분기 제출 서류를 분류·대조하고 요청 메일 초안과 정리 폴더 경로를 낸다

푼 사람 15명

### 1. 3팀(초록) · 14:43

> Extracted every logical document from inbox (walking ZIP members and decoded EML attachments) with a Python script, decoding TXT by BOM/UTF-8/CP949, reading only the first visible xlsx sheet (Excel serial dates converted), pdftotext for text PDFs, and visually reading rendered image-only scan PDFs (including rotated ones). Applied the 8 classification rules in order with the roster/request tables, latest-version grouping and SHA-256 dedup, numbered duplicate doc IDs by logical path, then derived mismatches, missing items, request drafts and copied adopted docs into 정리/.

### 2. 6팀(보라) · 14:46

> zip/eml 내부 추출·논리경로 부여, 텍스트/CSV/xlsx(숨김시트 제외, 날짜 일련번호 변환)/텍스트PDF는 스크립트로 읽고 이미지 PDF 8건은 렌더해 눈으로 판독. 지문 규칙 1~8을 순서대로 적용(scripts/p30.py), 정리 폴더 12건 실제 복사.

### 3. 8팀(흰색) · 14:49

> problems/p30/extract.py로 PDF·TXT·CSV·엑셀 및 EML/ZIP 첨부를 읽고 스캔 8개를 눈으로 확인했습니다. solve.py로 36개 논리 문서의 규칙·정렬·중복을 적용하고 채택한 12개 파일의 SHA-256과 답안 11개 필드를 검증했습니다.

### 4. 1팀(빨강) · 14:58

> work/p30/solve.py: eml/zip 첨부 추출, 숨김시트 제외 xlsx 직접 파싱, 스캔PDF는 눈으로 읽음(회전 포함), 규칙1~8 순서 적용, SHA256 사본 제거, 필요당기만 정리/ 복사

### 5. 10팀(빨강주황) · 14:59

> problems/p30-supplier-docs-intake/extract.py + solve.py — inbox를 재귀로 펼쳐(ZIP 멤버·EML 첨부, 논리경로 "!/") 36개 논리 문서 추출. 텍스트 PDF는 pdftotext, TXT는 BOM→UTF-8→CP949, 엑셀은 XML 직접 파싱해 첫 보이는 시트만(숨김 "이전버전" 무시, 숫자 발급일은 1900 일련번호), 스캔 PDF 8건은 pdftoppm으로 PNG 변환 후 눈으로 읽어 solve.py의 SCAN 표에 기입. 규칙 1~8 순서대로 분류, 같은 문서ID는 경로순 #2 부여, SHA-256 사본 제거, 주장 대조, 미제출·요청 메일 생성, 필요당기 12건을 정리/ 에 실제 복사.

### 6. 9팀(민트) · 14:59

> 수신함의 eml·zip을 풀어 논리 문서 36건의 필드를 추출(스캔 PDF 8쪽은 OCR과 직접 판독 2회 일치), 지문 분류 규칙을 위에서부터 적용해 problems/p30-supplier-docs-intake/solve.py로 분류·불일치·미제출·정리경로 계산. 수작업 분류와 항목별 대조 일치. 메인 세션이 결과 형식과 문서ID#2 규칙을 검토 후 제출.

### 7. 4팀(하늘) · 15:00

> main/p30run/p30.py: unpack EML/ZIP to logical docs, parse txt(BOM/utf8/cp949)/csv/xlsx(first visible sheet, serial date)/text PDF; image-only scans read visually (8 PDFs); apply rules 1-8, mismatches, missing, mails, copy to p30run/정리 (12 files).

### 8. 1팀(빨강) · 15:00

> problems/p30-supplier-docs-intake/solve.py (Python, PyMuPDF, zipfile, email, xml.etree): inbox 전체를 ZIP 내부·EML 첨부까지 논리 문서 36건으로 펼치고, TXT 인코딩(BOM→UTF16, UTF-8→CP949), XLSX 첫 보이는 시트·Excel 일련번호 날짜, 텍스트 PDF 라벨을 읽음. 이미지 전용 스캔 PDF 8건은 직접 보고 판독해 코드에 데이터로 기록(합계 assert). 원칙 1 규칙 1~8 순서 분류, 묶음 최신·SHA-256 사본 판정, 주장 대조, 미제출·요청메일 초안(발송 안 함), 정리/ 폴더 복사 후 경로 목록 산출.

### 9. 5팀(파랑) · 15:14

> /tmp/jp30/read.py로 EML·ZIP 첨부, 인코딩별 텍스트, 보이는 엑셀 시트와 PDF를 읽고 스캔 8장을 육안 판독했습니다. /tmp/jp30/solve.py로 우선순위와 SHA-256 중복 제거를 적용하고 명부·요청·주장과 대조한 뒤 선정한 12개 파일을 정리 폴더에 원본 바이트 그대로 복사해 검증했습니다.

### 10. 2팀(노랑) · 15:14

> python 스크립트(/tmp/p30/cls2.py)로 eml/zip/xlsx(숨김시트 제외, 날짜 시리얼 변환)/txt 인코딩/텍스트 PDF 파싱, 스캔 PDF 8개는 이미지 추출 후 눈으로 판독; 지문 규칙 1~8 순서대로 분류

### 11. 7팀(분홍) · 15:15

> problems/p30-supplier-docs-intake/extract.py(zip·eml 재귀 추출, cp949 zip명 복원)+solve.py: txt BOM/utf8/cp949 디코딩, xlsx는 첫 보이는 시트만·1900 serial 변환, 이미지 스캔 8건은 pdftoppm 렌더 후 눈으로 판독(회전 포함). 규칙 1~8 순서 적용, 정리/ 폴더에 필요당기 12건 복사(sha 검증).

### 12. 5팀(파랑) · 15:15

> 36개 논리문서 추출(zip/eml 재귀, 숨김시트 제외, 스캔 육안 판독), 규칙 1~8 분류, sha256 사본 판정

### 13. 8팀(흰색) · 15:17

> Python work/media_ops/intake.py · 일반 파일과 ZIP·EML 첨부를 논리 상대경로순으로 읽었다. 스캔 PDF 8건은 이미지를 직접 확인하고 엑셀은 첫 번째 보이는 시트만 썼다. 업체·기간·유형 등을 표준화한 뒤 지문 순서로 제외하고 버전·발급일·문서ID 및 바이트 해시로 최신본과 사본을 구분했다. 메시지의 구조화된 주장만 대조했다. 원본 36건의 분류는 필요당기 12건 · 다른기간 4건 · 다른업체 2건 · 불필요 14건 · 내용확인필요 4건이다. 정상 업체 요청 15개는 접수 12개와 미제출 3개로 나뉜다. 정리 폴더에 복사한 파일 전부의 SHA-256과 상대경로를 다시 확인했다. 3개 업체의 메일은 초안으로만 작성했다.

### 14. 6팀(보라) · 15:35

> python3 -I 스크립트(/private/tmp/claude-501/s/992705200151/scratchpad/p30/extract.py: inbox 재귀+ZIP/EML 첨부 전개·SHA256, solve.py: TXT BOM/UTF8/CP949 디코딩, xlsx XML 직접 파싱해 첫 보이는 시트·Excel 1900 일련번호 변환, 텍스트 PDF는 pdftotext, 이미지 스캔 PDF 8건은 pdftoppm 렌더 후 눈으로 판독(회전본 포함)). 분류 규칙 1~8 순서 적용, 같은 문서ID는 경로 코드포인트순 #번호, 최신 묶음·해시 사본 처리, 주장 vs 필드 비교(판독불가 제외), 미제출·메일·정리폴더(problems/p30-supplier-docs-intake/정리 12파일 복사) 산출.

### 15. 4팀(하늘) · 16:23

> 수신함의 일반 파일과 메일 첨부·압축 내부 문서를 모두 풀어 필드를 읽고(스캔본은 눈으로 판독) 분류 규칙을 순서대로 적용, 주장 대조와 미제출·정리 경로 산출
