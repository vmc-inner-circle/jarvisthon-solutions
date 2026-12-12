# /// script
# requires-python = ">=3.11"
# ///
"""p30 채점 — 11칸을 모두 맞혀야 PASS. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT. 규약: docs/requirements.md §3.

  uv run check.py --answer answer.json --submission sub.json [--part p30] [--verbose]

요청메일만 공용 채점기 비교 방식으로 안 돼서(칸 안에 목록) 이 파일을 둔다.
  요청메일: 업체ID·수신주소·대상기간·요청자료(순서 없이)가 정답과 같고 본문이 비어 있지 않은 메일의 집합. 제목·본문 문구는 안 본다.
  정리 폴더: 실제 폴더는 보지 않고 `정리경로목록`·`정리파일수`로 판정한다(12/11 최수민 — 런타임 채점은 answer.json만 받는다).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_code  # noqa: E402
from jarvisthon.judge.judge import Spec  # noqa: E402

FIELDS = {
    "분류": "map<code, text>", "분류건수": "map<text, int>", "설명불일치": "set<code>",
    "미제출코드": "set<code>", "미제출건수": "int", "해당없음건수": "int", "미제출자료": "set<code>",
    "제출근거": "set<code>", "정리파일수": "int", "정리경로목록": "set<code>",
}


def mails(v, strict_body: bool) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("요청메일: 목록이 아님")
    out = set()
    for m in v:
        if not isinstance(m, dict):
            raise FormatError("요청메일: 객체가 아님")
        req = need(m, "요청자료")
        if not isinstance(req, list):
            raise FormatError("요청메일.요청자료: 목록이 아님")
        if strict_body and not str(need(m, "본문")).strip():
            out.add(("본문없음", norm_code(need(m, "업체ID"))))
            continue
        out.add((norm_code(need(m, "업체ID")), str(need(m, "수신주소")).strip().lower(),
                 norm_code(need(m, "대상기간")), frozenset(norm_code(x) for x in req)))
    return frozenset(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", default="p30")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    specs = {k: Spec(s) for k, s in FIELDS.items()}
    try:
        sub = load_submission(a.submission)
        got = {k: f.submitted(need(sub, k)) for k, f in specs.items()}
        got_mail = mails(need(sub, "요청메일"), True)
    except (FormatError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = []
    for k, f in specs.items():
        want = f.expected(ans[k])
        if not f.same(want, got[k]):
            why.append(f"{k}: {f.diff(want, got[k])}")
    want_mail = mails(ans["요청메일"], False)
    if want_mail != got_mail:
        why.append(f"요청메일: 빠짐 {sorted(map(str, want_mail - got_mail))[:3]} / 더 있음 {sorted(map(str, got_mail - want_mail))[:3]}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
