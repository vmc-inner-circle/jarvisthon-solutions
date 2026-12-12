# /// script
# requires-python = ">=3.11"
# ///
"""p05 채점 — 질문 하나가 문항 하나다(Q1~Q3 = --part p05·p42·p43, REQUIREMENTS §3-8). 운영 TC(--part all)는 3문항 모두 정답이어야 PASS.
사람·제품은 어떤 별칭(한글/영문 이름, 제품명/SKU/코드명)으로 답해도 같은 실체면 정답. 표(Q1)는 사건 집합, 집계(Q2)는 사람별 개수 dict를 비교한다. 규약: docs/requirements.md §통과 조건."""
import re
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, on, load_submission, need  # noqa: E402
from jarvisthon.judge.common import norm_name  # noqa: E402

# questions.json의 질문 id → 문항 번호(meta.parts 키)
QNUM = {"Q1": "p05", "Q2": "p42", "Q3": "p43"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--part", default="all", help="질문 하나만 채점(meta.parts 키). all = 전부(운영 TC용)")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    try:
        sub = need(load_submission(a.submission), "answers")
        if not isinstance(sub, dict):
            raise FormatError("answers가 객체가 아님")
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")

    def n(s) -> str:
        return norm_name(s).lower()

    canon = {n(x): n(c) for c, als in ans["aliases"].items() for x in als}

    def to_c(v):
        return canon.get(n(v), n(v))

    def as_records(v):
        if not isinstance(v, list):
            return None
        out = set()
        for r in v:
            if not isinstance(r, dict) or not all(k in r for k in ("sku", "pm", "date")):
                return None
            dm = re.search(r"\d{4}-\d{2}-\d{2}", str(r["date"]))
            out.add((to_c(r["sku"]), to_c(r["pm"]), dm.group(0) if dm else str(r["date"]).strip()))
        return out

    def as_counts(v):
        if not isinstance(v, dict):
            return None
        out = {}
        for k, x in v.items():
            m = re.search(r"-?\d[\d,]*", str(x))
            if not m:
                return None
            out[to_c(k)] = int(m.group(0).replace(",", ""))
        return out

    why = []
    for qid, exp in ans["answers"].items():
        if not on(a.part, QNUM[qid]):
            continue
        got = sub.get(qid)
        if isinstance(exp, list):  # Q1: 사건 표 {sku, pm, date} 집합
            ok = as_records(got) is not None and as_records(got) == as_records(exp)
        elif isinstance(exp, dict):  # Q2: 사람별 개수
            ok = as_counts(got) is not None and as_counts(got) == as_counts(exp)
        else:  # Q3: 이름 하나
            if isinstance(got, list) and len(got) == 1:
                got = got[0]
            ok = got is not None and not isinstance(got, (list, dict)) and to_c(got) == to_c(exp)
        if not ok:
            why.append(f"{qid} 틀림(제출 {got!r})")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
