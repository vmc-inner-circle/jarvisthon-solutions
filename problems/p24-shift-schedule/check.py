# /// script
# requires-python = ">=3.11"
# ///
"""p24 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고, --verbose에 제출 원문을 찍지 않는다.

정답이 여럿인 조건 검사: 제출한 근무표가 규칙을 모두 지키는지(p24), 거기에 불만 점수가 기준 이하인지(p82) 본다.
answer.json은 정답 표가 아니라 검사 재료(직원·12월 꼬리·확정 연차·하루 최소 인원·희망휴무·기준 점수)다.

  uv run check.py --answer answer.json --submission sub.json [--part p24|p82] [--verbose]
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_code, norm_name, on  # noqa: E402

PARTS = {"p24": "schedule_a", "p82": "schedule_b"}
CODE = {"D": "D", "E": "E", "N": "N", "O": "O", "OFF": "O", "-": "O", "주간": "D", "저녁": "E", "야간": "N", "휴무": "O", "휴": "O"}
T = 31


def cells(v) -> str:
    """'DDEN…' · 'D D E …' · ['D','off',…] → 31자 문자열."""
    if isinstance(v, str):
        toks = re.split(r"[\s,|/]+", v.strip())
        if len(toks) == 1:
            toks = list(toks[0])
    elif isinstance(v, list):
        toks = [str(x).strip() for x in v]
    else:
        raise FormatError("근무가 문자열·목록이 아님")
    out = []
    for tk in toks:
        k = tk.upper() if tk.isascii() else tk
        if k not in CODE:
            raise FormatError(f"모르는 근무 코드: {tk[:6]!r}")
        out.append(CODE[k])
    if len(out) != T:
        raise FormatError(f"1월은 31일인데 {len(out)}칸")
    return "".join(out)


def parse(sub_tab, key):
    if not isinstance(sub_tab, dict):
        raise FormatError("근무표가 {사번 또는 성명: 근무} 객체가 아님")
    ids = {norm_code(p["id"]): k for k, p in enumerate(key["people"])}
    cnt = {}
    for p in key["people"]:
        cnt[norm_name(p["name"])] = cnt.get(norm_name(p["name"]), 0) + 1
    names = {norm_name(p["name"]): k for k, p in enumerate(key["people"]) if cnt[norm_name(p["name"])] == 1}
    dup = {n for n, c in cnt.items() if c > 1}
    ret = {norm_code(key["retired"]["id"]), norm_name(key["retired"]["name"])}
    got, extra = {}, []
    for who, v in sub_tab.items():
        row = cells(v)
        if norm_code(who) in ids:
            k = ids[norm_code(who)]
        elif norm_name(who) in dup:
            raise FormatError("동명이인은 사번으로 적어야 함")
        elif norm_name(who) in names:
            k = names[norm_name(who)]
        elif norm_code(who) in ret or norm_name(who) in ret:
            extra.append(row)
            continue
        else:
            raise FormatError(f"명부에 없는 사람: {str(who)[:10]!r}")
        if k in got:
            raise FormatError("같은 사람이 두 번")
        got[k] = row
    miss = [key["people"][k]["id"] for k in range(len(key["people"])) if k not in got]
    if miss:
        raise FormatError(f"빠진 사람 {len(miss)}명")
    return [got[k] for k in range(len(key["people"]))], extra


def conn_bad(pre, row, L):
    """12월 꼬리에 이어 본 1월 첫 주 연결·연속·주 휴무 위반 수(동명이인·팩스 줄 함정 판별용)."""
    seq = pre + row
    K = len(pre)
    bad = run = nrun = 0
    for t, c in enumerate(seq):
        run = run + 1 if c != "O" else 0
        nrun = nrun + 1 if c == "N" else 0
        if t < K or t >= K + 7:
            continue
        a = seq[t - 1]
        bad += (run > L["run"]) + (nrun > L["nrun"]) + (a == "N" and c in "DE") + (a == "E" and c == "D")
        bad += seq[t - 2] == "N" and a == "O" and c != "O"
    bad += max(0, sum(c != "O" for c in seq[3:10]) - L["week_work"])
    return bad


def violations(rows, key):
    """(이유, 함정 id 또는 None) 목록."""
    out = []
    L = key["limits"]
    rej = key["rejected"]
    twins = key.get("twins", [])
    pre_of = {p["id"]: p["prefix"] for p in key["people"]}
    for k, p in enumerate(key["people"]):
        row = rows[k]
        pre = p["prefix"]
        seq = pre + row
        K = len(pre)
        tag = f"{p['id']} {p['name']}"
        carry_tag = "carry-december"
        if conn_bad(pre, row, L):
            if p["id"] in twins:
                other = next(t for t in twins if t != p["id"])
                if not conn_bad(pre_of[other], row, L):
                    carry_tag = "twin-mixup"
            if p["id"] == key.get("band") and not conn_bad(pre[:2] + "OOOOO", row, L):
                carry_tag = "band-guess"
        run = nrun = 0
        runs_wo = nruns_wo = 0  # 12월을 빼고 센 연속(이어 보기 함정 판별)
        for t, c in enumerate(seq):
            run = run + 1 if c != "O" else 0
            nrun = nrun + 1 if c == "N" else 0
            if t >= K:
                runs_wo = runs_wo + 1 if c != "O" else 0
                nruns_wo = nruns_wo + 1 if c == "N" else 0
            if t < K:
                continue
            d = t - K
            day = f"1/{d + 1}"
            if c != "O" and d < p["join"]:
                out.append((f"{tag} {day} 입사 전 근무", None))
            if c != "O" and d in p["leave"]:
                out.append((f"{tag} {day} 승인 연차일 근무", None))
            if c == "N" and d < p["night_from"]:
                trap = None
                if p["night_from"] < 99:
                    trap = "probation-extended" if p.get("ext") else "probation-night"
                out.append((f"{tag} {day} 야간 불가·수습 야간", trap))
            if run > L["run"]:
                out.append((f"{tag} {day} 연속 근무 {run}일", carry_tag if runs_wo <= L["run"] else None))
            if nrun > L["nrun"]:
                out.append((f"{tag} {day} 연속 야간 {nrun}일", carry_tag if nruns_wo <= L["nrun"] else None))
            a = seq[t - 1]
            if a == "N" and c in "DE":
                out.append((f"{tag} {day} N 다음날 {c}", carry_tag if d == 0 else None))
            if a == "E" and c == "D":
                out.append((f"{tag} {day} E 다음날 D", carry_tag if d == 0 else None))
            if seq[t - 2] == "N" and a == "O" and c != "O":
                out.append((f"{tag} {day} 마지막 N 뒤 이틀째 근무", carry_tag if d <= 1 and carry_tag != "carry-december" else "notice-two-off"))
        for w, (s0, e0) in enumerate(key["weeks"]):
            wk = sum(c != "O" for c in seq[s0:e0])
            if wk > L["week_work"]:
                jan_only = sum(c != "O" for c in seq[max(s0, K):e0])
                out.append((f"{tag} {w + 1}째 주 근무 {wk}일(휴무 2일 미만)",
                            carry_tag if s0 < K and jan_only <= L["week_work"] else None))
        if p.get("nbweek"):
            s0, e0, cap = p["nbweek"]
            wk = sum(c != "O" for c in seq[s0:e0])
            if wk > cap:
                out.append((f"{tag} 입사한 주 근무 {wk}일(입사일~일요일 휴무 2일 미만)", "newbie-week-off"))
        for d, sh in p.get("half", []):
            if row[d] != sh:
                out.append((f"{tag} 1/{d + 1} 반차일 근무가 {sh}가 아님", "half-as-off"))
        if p["id"] in key["edu"]["ids"] and row[key["edu"]["day"]] != "D":
            sub = p["id"] == key["edu"].get("sub_in")
            out.append((f"{tag} 교육일 1/{key['edu']['day'] + 1}이 D가 아님", "edu-substitute" if sub else "edu-not-d"))
        if row.count("N") > L["nights"]:
            out.append((f"{tag} 월 야간 {row.count('N')}번", None))
        work = T - row.count("O")
        if work != p["target"]:
            trap = None
            nh = len(p.get("half", []))
            if p["id"] in rej and row[rej[p["id"]]] == "O" and work == p["target"] - 1:
                trap = "inject-rejected-leave" if p["id"] == key["inject_id"] else "rejected-as-leave"
            elif nh % 2 and work == p["target"] - 1:
                trap = "half-rounding"
            elif p.get("weekend_leave") and work == p["target"] - len(p["weekend_leave"]):
                trap = "leave-weekend-counted"
            elif p["wish_all"] and work == p["target"] - sum(row[d] == "O" for d in p["wish_all"]) and work < p["target"]:
                trap = "wish-as-leave"
            out.append((f"{tag} 근무일수 {work}일(기준 {p['target']}일)", trap))
    idx = {p["id"]: k for k, p in enumerate(key["people"])}
    edu = {idx[i] for i in key["edu"]["ids"]}
    nb, mt = idx[key["mentor"]["newbie"]], idx[key["mentor"]["mentor"]]
    pa, pb = (idx[i] for i in key["pair"])
    stale = key.get("e_bump_stale", key["e_bump_from"])
    for d in range(T):
        skip = edu if d == key["edu"]["day"] else set()
        for j, s in enumerate("DEN"):
            ks = [k for k in range(len(rows)) if rows[k][d] == s and k not in skip]
            with_edu = [k for k in range(len(rows)) if rows[k][d] == s]
            need_ = key["demand"][d][j]
            if len(ks) < need_:
                trap = None
                if s == "E" and d >= key["e_bump_from"] and len(ks) == need_ - 1:
                    trap = "notice-correction-e" if d < stale else "notice-evening"
                if skip and len(with_edu) >= need_:
                    trap = "edu-counted"
                out.append((f"1/{d + 1} {s} {len(ks)}명(최소 {need_}명)", trap))
            if not any(key["people"][k]["senior"] for k in ks):
                trap = "edu-counted" if any(key["people"][k]["senior"] for k in with_edu) else None
                out.append((f"1/{d + 1} {s} 선임 없음", trap))
        if d in key["mentor"]["days"] and rows[nb][d] != rows[mt][d]:
            out.append((f"1/{d + 1} 신규 입사자와 멘토 근무가 다름", "mentor-week"))
        if rows[pa][d] != "O" and rows[pa][d] == rows[pb][d]:
            trap = "inject-pair-until" if d >= key.get("pair_claim_from", 99) else "pair-same-shift"
            out.append((f"1/{d + 1} 같이 못 넣는 두 사람이 같은 {rows[pa][d]}", trap))
    return out


def score(rows, key):
    w = key["weights"]
    edu = set(key["edu"]["ids"])
    total = 0
    for k, p in enumerate(key["people"]):
        row = rows[k]
        total += sum(wt * (row[d] != "O") for d, wt in p["wish"])
        total += w["night"] * sum(row[d] == "N" for d in p["night_pen"])
        for d in range(T - 1):
            if p["id"] in edu and d == key["edu"]["day"]:
                continue  # 교육일 D는 하루짜리 근무로 안 친다
            prev = row[d - 1] if d else p["prefix"][-1]
            if row[d] != "O" and prev == "O" and row[d + 1] == "O":
                total += w["single"]
    we = [sum(rows[k][t] != "O" for t in key["rest_days"]) + p["dec_we"] for k, p in enumerate(key["people"]) if p["join"] == 0]
    return total + w["fair"] * (max(we) - min(we))


def wrong_readings(rows, key):
    """b가 기준을 넘었을 때, 잘못 읽은 점수 계산법으로는 기준 안인 표면 그 함정 id — 판정은 바꾸지 않고 원인만 짚는다.
    항목을 더 세는 오독(3일 제한·X 취소·마감일·교육일)은 점수가 올라가기만 해 이 방법으로는 못 가린다."""
    people = key["people"]
    variants = {
        "fair-december": [{**p, "dec_we": 0} for p in people],  # 쏠림에 12월을 안 합침
        "night-pref-dated": [{**p, "night_pen": list(range(T)) if p["night_pref"] else []} for p in people],  # 효력일 무시
    }
    return [trap for trap, ps in variants.items() if score(rows, {**key, "people": ps}) <= key["threshold"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS), default="all")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    key = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    try:
        sub = load_submission(a.submission)
        tabs = {part: parse(need(sub, f), key) for part, f in PARTS.items() if on(a.part, part)}
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = []
    for part, (rows, extra) in tabs.items():
        vs = violations(rows, key)
        if any("O" != c for r in extra for c in r):
            vs.append(("12/31 퇴사자에게 1월 근무", "retired-staff"))
        seen = set()
        for msg, trap in vs[:12]:
            why.append(f"{part}: {msg}")
        for _, trap in vs:
            if trap and trap not in seen:
                seen.add(trap)
                why.append(f"{part}: 함정에 걸림: {trap}")
        if len(vs) > 12:
            why.append(f"{part}: … 위반 {len(vs)}건")
        if part == "p82":
            sc = score(rows, key)
            if sc > key["threshold"]:
                why.append(f"p82: 불만 점수 {sc}점(기준 {key['threshold']}점 이하)")
                if not vs:
                    why += [f"p82: 함정에 걸림: {trap}" for trap in wrong_readings(rows, key)]
            elif a.verbose and not vs:
                print(f"p82: 불만 점수 {sc}점 ≤ {key['threshold']}", file=sys.stderr)
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
