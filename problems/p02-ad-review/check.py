# /// script
# requires-python = ">=3.11"
# ///
"""p02 채점 — 위반 줄 번호 집합이 정답과 같고, 줄마다 조항이 맞아야 PASS. 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need  # noqa: E402
from jarvisthon.judge.common import to_article, to_int  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=["all", "p02"], default="all")  # 질문 하나 — 문항 번호 p02
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    want = {int(k): v for k, v in ans["violations"].items()}
    try:
        sub = load_submission(a.submission)
        got, dup = {}, []
        for v in need(sub, "violations"):
            line = to_int(need(v, "line"))
            if line in got:
                dup.append(line)
            got[line] = to_article(need(v, "article"))  # "제6조" · "6조" · 6
    except (FormatError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = [f"{l}번 줄 중복 제출" for l in dup]
    missed, extra = sorted(set(want) - set(got)), sorted(set(got) - set(want))
    wrong = sorted(l for l in set(want) & set(got) if want[l] != got[l])
    if missed:
        why.append(f"놓친 위반 줄: {missed}")
    if extra:
        why.append(f"위반 아닌데 지적한 줄: {extra}")
    if wrong:
        why.append("조항 틀림: " + ", ".join(f"{l}번(정답 제{want[l]}조, 제출 {got[l]})" for l in wrong))
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
