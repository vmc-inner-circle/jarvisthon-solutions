# 자비스톤 문제와 참가자 풀이

2026-12-12 바이브마피아클럽 이너서클 해커톤 **자비스톤**에서 낸 문제 전부와, 참가자가 AI 에이전트(자비스)로 푼 방법을 모은 레포입니다.

- 참가자 {{PEOPLE}}명이 질문 {{PARTS}}개 중 {{SOLVED}}개를 풀었고, 모인 풀이는 {{TOTAL}}건입니다.
- 풀이는 에이전트가 채점 서버에 답을 낼 때 필수로 적은 「어떻게 풀었는지」 한두 줄입니다. 사람이 나중에 쓴 글이 아니라 제출 당시 기록입니다.

## 폴더

```
problems/<pNN-이름>/
  prompt.md      지문 — 참가자가 받은 그대로
  input/         입력 파일
  meta.json      질문 목록 · 난이도 · 답 형식
  answer.json    정답
  check.py       이 문항 전용 채점기(없으면 공용 judge.py)
  server/        서버형 문항(p31·p32·p34·p97·p98)의 행사용 서버 코드
  solutions.md   참가자 풀이 — 질문(pNN)마다 푼 순서대로
judge.py, jarvisthon/   공용 채점기
```

- 한 폴더에 질문이 여럿인 문항이 있습니다. 예: `p16-meal-allergy`는 질문 p16(알레르기)과 p68(나트륨)을 같은 입력으로 풉니다. 아래 표의 문항 번호가 질문 번호입니다.
- 서버형 문항과 인증 문항(p61~p65)은 행사 서버가 있어야 그대로 다시 풀 수 있습니다. 행사 서버는 내렸습니다.

## 내 답 채점하기

```bash
python3 judge.py --problem problems/p01-overdue-ledger --answer problems/p01-overdue-ledger/answer.json --submission my.json --part p01
```

`check.py`가 있는 문항은 그 폴더에서 돌립니다.

```bash
cd problems/p16-meal-allergy && uv run check.py --answer answer.json --submission my.json --part p68
```

## 문항

