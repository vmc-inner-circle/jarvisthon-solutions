"""자비스톤 공개 풀이 레포를 만든다.

  python3 scripts/build.py <연습 묶음 폴더(jarvisthon/server/problems)> <practice.jsonl>

- problems/<폴더>/ ← 참가자가 받은 그대로(prompt.md · input/ · meta.json · check.py · server/) + answer.json(운영진 함정 답 `_traps` 제외)
- problems/<폴더>/solutions.md ← 행사 시간 안의 PASS 제출에서 참가자가 적은 풀이(method). 사람×문항당 첫 PASS 하나
- 풀이에서 이메일·휴대폰 번호·접속 토큰·내 컴퓨터 사용자 폴더 이름은 가린다
- README.md 문항 표 · judge.py + jarvisthon/(채점기)
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))
START = "2026-12-12T05:00:00Z"  # 14:00 KST — 풀이 시작
END = "2026-12-12T10:00:00Z"    # 19:00 KST — 대관 끝(마감 뒤 제출은 서버가 막는다)
TEAMS = ["빨강", "노랑", "초록", "하늘", "파랑", "보라", "분홍", "흰색", "민트", "빨강주황", "라임", "갈색"]
ORDER = ["왕초보", "초급", "중급", "고급", "초고급"]

REDACT = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<이메일>"),
    (re.compile(r"(?<!\d)01[016789][-. ]?\d{3,4}[-. ]?\d{4}(?!\d)"), "<휴대폰>"),
    (re.compile(r"(?<![0-9])\+?82[-. ]?10[-. ]?\d{3,4}[-. ]?\d{4}"), "<휴대폰>"),
    (re.compile(r"([?&](?:t|token|key|sig|signature)=)[^\s&)'\"]+", re.I), r"\1<가림>"),
    (re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})"), "<키>"),
    (re.compile(r"/Users/[^/\s]+"), "~"),
    (re.compile(r"/home/[^/\s]+"), "~"),
    (re.compile(r"[A-Za-z]:\\Users\\[^\\\s]+", re.I), "~"),
]


NAMES: list[str] = []  # 참가자 실명 — 풀이 본문에 나오면 가린다(12/12 최수민 "실명은 빼고")


def redact(s: str) -> str:
    for n in NAMES:
        s = s.replace(n, "<참가자>")
    for pat, rep in REDACT:
        s = pat.sub(rep, s)
    return s.strip()


def kst(at: str) -> str:
    return datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(KST).strftime("%H:%M")


def main() -> None:
    bundle, log = Path(sys.argv[1]), Path(sys.argv[2])
    out = Path(__file__).resolve().parents[1]
    index = json.loads((bundle / "index.json").read_text())
    parts = {x["id"]: x for x in index}

    rows = []
    for line in log.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if (r.get("source") == "mcp" and r.get("result") == "PASS" and r.get("team")
                and START <= r.get("at", "") < END and r.get("id") in parts):
            rows.append(r)
    rows.sort(key=lambda r: r["at"])
    NAMES[:] = sorted({r["user"] for r in rows if r.get("user") and len(r["user"]) >= 2}, key=len, reverse=True)

    sols: dict[str, list[dict]] = {}
    seen = set()
    for r in rows:
        k = (r["id"], r.get("uid") or r.get("user"))
        if k in seen:
            continue
        seen.add(k)
        sols.setdefault(r["id"], []).append(r)

    dst_root = out / "problems"
    if dst_root.exists():
        shutil.rmtree(dst_root)
    folders: dict[str, list[dict]] = {}
    for x in index:
        folders.setdefault(x["folder"], []).append(x)

    for folder, ps in folders.items():
        src, dst = bundle / folder, dst_root / folder
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "node_modules", ".DS_Store"))
        ans = dst / "answer.json"
        if ans.exists():
            a = json.loads(ans.read_text())
            if isinstance(a, dict) and "_traps" in a:
                a.pop("_traps")
                ans.write_text(json.dumps(a, ensure_ascii=False, indent=1) + "\n")
        md = [f"# {folder} — 참가자 풀이", "",
              "자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. "
              "사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.", ""]
        for p in ps:
            got = sols.get(p["id"], [])
            md += [f"## {p['id']} · {p['difficulty']} — {p['ask']}", "", f"푼 사람 {len(got)}명", ""]
            for i, r in enumerate(got, 1):
                team = r["team"]
                md += [f"### {i}. {team}팀({TEAMS[team - 1] if 0 < team <= len(TEAMS) else ''}) · {kst(r['at'])}", ""]
                body = redact(r.get("method") or "") or "(풀이 없음)"
                md += ["> " + l if l.strip() else ">" for l in body.splitlines()] + [""]
        (dst / "solutions.md").write_text("\n".join(md))

    for name in ("judge.py", "jarvisthon"):
        d = out / name
        if d.is_dir():
            shutil.rmtree(d)
        (shutil.copytree if (bundle / name).is_dir() else shutil.copy2)(bundle / name, d)
    for pyc in out.joinpath("jarvisthon").rglob("__pycache__"):
        shutil.rmtree(pyc)

    tbl = ["| 문항 | 난이도 | 제목 | 질문 | 푼 사람 | 첫 해결 |", "|---|---|---|---|---|---|"]
    for x in sorted(index, key=lambda x: (ORDER.index(x["difficulty"]) if x["difficulty"] in ORDER else 9, int(x["id"][1:]))):
        got = sols.get(x["id"], [])
        first = f"{got[0]['team']}팀 {kst(got[0]['at'])}" if got else "—"
        ask = x["ask"].replace("|", "\\|")
        tbl.append(f"| [{x['id']}](problems/{x['folder']}/solutions.md) | {x['difficulty']} | {x['title'].replace('|', '/')} | {ask} | {len(got)} | {first} |")
    total = sum(len(v) for v in sols.values())
    readme = (out / "scripts" / "README.head.md").read_text().replace("{{TOTAL}}", str(total)).replace("{{PEOPLE}}", str(len({r.get('uid') for r in rows}))).replace("{{SOLVED}}", str(len(sols))).replace("{{PARTS}}", str(len(index)))
    (out / "README.md").write_text(readme + "\n" + "\n".join(tbl) + "\n")
    print(f"문항 폴더 {len(folders)} · 질문 {len(index)} · 풀린 질문 {len(sols)} · 풀이 {total}")


if __name__ == "__main__":
    main()
