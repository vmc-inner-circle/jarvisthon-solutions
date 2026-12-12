"""자비스톤 공용 채점기 — meta.json에 선언한 비교 방식으로 answer.json과 제출을 비교한다.
문항 폴더에 check.py가 없으면 이것이 채점기다(규약: docs/requirements.md §2 · §3).

  uv run src/jarvisthon/judge/judge.py --problem pNN-slug --answer answer.json --submission sub.json [--part pNN] [--verbose]

--part = meta.parts 키 = 그 질문의 문항 번호(pNN). 없으면 all(전부).

비교 방식(meta.parts.<키>.answer의 값)
  int · float±0.05 · name · branch · code · article · text · path      값 하나
  one_of<name>                정답 파일에 적힌 별칭 목록 중 하나면 정답
  set<code>                   순서 없는 목록 — 빠지거나 더 있으면 틀림
  records{line: int, code: code}   객체 목록을 순서 없이 비교(칸마다 비교 방식)
  map<name, int>              키별 값 — 키가 빠지거나 더 있으면 틀림
  bool                        참/거짓(true·false)
  {qty: int, sku: code}       객체 하나(칸마다 비교 방식)
  [code, code]                정해진 칸 수의 목록(짝)
  겹쳐 쓰기: set·map 값·records 칸·{…}·[…] 안에 위 표기를 다시 쓴다 — 예 map<code, set<text>> · set<[code, code]>
  (one_of은 맨 바깥에만, map 키와 one_of 안은 값 하나만. set·records 원소 안 float은 허용오차 없이 비교)
함정(선택): answer.json의 "_traps": [{"id": "...", "answer": {함정에 걸렸을 때 나오는 답}}]
  — 제출이 함정 답과 같으면 FAIL 이유에 「함정에 걸림: id」(운영진만 본다).
  규칙은 jarvisthon.judge.common.trap_hits 한 곳 — check.py를 직접 짠 문항도 trap_reasons로 같은 줄을 찍는다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2])]  # 서버: out/judge.py 옆 jarvisthon/ · 레포: src/
from jarvisthon.judge.common import (  # noqa: E402
    FormatError, finish, load_submission, need, norm_branch, norm_code, norm_name, norm_path, to_article, to_float, to_int,
    trap_hits,
)



def _text(v) -> str:
    if isinstance(v, (dict, list)):
        raise FormatError(f"글자가 아님: {v!r}")
    return str(v).strip()


SCALARS = {
    "int": to_int, "name": norm_name, "branch": norm_branch, "code": norm_code,
    "article": to_article, "text": _text, "path": norm_path,
}


def _split(s: str) -> list[str]:
    """맨 바깥 쉼표로만 나눈다(<…>·{…}·[…] 안 쉼표는 그대로)."""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "<{[":
            depth += 1
        elif ch in ">}]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if depth != 0:
        raise ValueError(f"괄호 짝이 안 맞음: {s}")
    return [x.strip() for x in out + [cur] if x.strip()]


def _fields(body: str, s: str) -> dict:
    fields = {}
    for part in _split(body):
        k, _, t = part.partition(":")
        if not k.strip() or not t.strip():
            raise ValueError(f"칸 형식이 틀림: {s}")
        fields[k.strip()] = Spec(t, top=False)
    return fields


def _h(v):
    """집합 원소로 쓰도록 얼린다(객체 → 정렬한 짝 묶음, 목록 → 튜플)."""
    if isinstance(v, dict):
        return tuple(sorted((k, _h(x)) for k, x in v.items()))
    if isinstance(v, (list, tuple)):
        return tuple(_h(x) for x in v)
    return v


def _bool(v) -> bool:
    if isinstance(v, bool):
        return v
    if isinstance(v, str) and v.strip().lower() in ("true", "false"):
        return v.strip().lower() == "true"
    raise FormatError(f"참/거짓이 아님: {v!r}")


class Spec:
    """비교 방식 하나를 읽어 정규화·비교 함수로 만든다. set·map·records·{…}·[…] 안에 다시 겹쳐 쓸 수 있다."""

    def __init__(self, s: str, top: bool = True):
        self.raw = s = s.strip()
        self.tol = None
        if m := re.fullmatch(r"float(?:±([\d.]+))?", s):
            self.kind, self.tol = "float", float(m.group(1) or 0)
        elif s in SCALARS:
            self.kind = "scalar"
        elif s == "bool":
            self.kind = "bool"
        elif m := re.fullmatch(r"one_of<(\w+)>", s):
            if not top:
                raise ValueError(f"{s}: one_of은 맨 바깥에만 쓴다")
            self.kind, self.inner = "one_of", Spec(m.group(1), top=False)
            if self.inner.kind != "scalar":
                raise ValueError(f"{s}: one_of 안은 값 하나(name·code…)만 된다")
        elif s.startswith("set<") and s.endswith(">"):
            self.kind, self.inner = "set", Spec(s[4:-1], top=False)
        elif s.startswith("map<") and s.endswith(">"):
            kv = _split(s[4:-1])
            if len(kv) != 2:
                raise ValueError(f"map은 키·값 둘: {s}")
            self.kind, self.key, self.val = "map", Spec(kv[0], top=False), Spec(kv[1], top=False)
            if self.key.kind != "scalar":
                raise ValueError(f"{s}: map 키는 값 하나(name·code…)만 된다")
        elif s.startswith("records{") and s.endswith("}"):
            self.kind, self.fields = "records", _fields(s[8:-1], s)
        elif s.startswith("{") and s.endswith("}"):
            self.kind, self.fields = "object", _fields(s[1:-1], s)
        elif s.startswith("[") and s.endswith("]"):
            self.kind, self.items = "tuple", [Spec(x, top=False) for x in _split(s[1:-1])]
            if not self.items:
                raise ValueError(f"빈 짝: {s}")
        else:
            raise ValueError(f"모르는 비교 방식: {s}")

    # 값 하나를 비교 가능한 모양으로
    def norm(self, v):
        if self.kind == "scalar":
            return SCALARS[self.raw](v)
        if self.kind == "float":
            return to_float(v)
        if self.kind == "bool":
            return _bool(v)
        if self.kind == "set":
            if not isinstance(v, list):
                raise FormatError(f"목록이 아님: {v!r}")
            return frozenset(_h(self.inner.norm(x)) for x in v)
        if self.kind == "map":
            if not isinstance(v, dict):
                raise FormatError(f"객체가 아님: {v!r}")
            return {self.key.norm(k): self.val.norm(x) for k, x in v.items()}
        if self.kind == "object":
            if not isinstance(v, dict):
                raise FormatError(f"객체가 아님: {v!r}")
            return {k: f.norm(need(v, k)) for k, f in self.fields.items()}
        if self.kind == "tuple":
            if not isinstance(v, list) or len(v) != len(self.items):
                raise FormatError(f"{len(self.items)}칸 목록이 아님: {v!r}")
            return tuple(f.norm(x) for f, x in zip(self.items, v))
        if self.kind == "records":
            if not isinstance(v, list):
                raise FormatError(f"목록이 아님: {v!r}")
            out = []
            for r in v:
                if not isinstance(r, dict):
                    raise FormatError(f"객체가 아님: {r!r}")
                out.append(tuple(_h(f.norm(need(r, k))) for k, f in self.fields.items()))
            return frozenset(out)
        raise AssertionError(self.kind)

    def expected(self, v):
        if self.kind == "one_of":
            return {self.inner.norm(x) for x in (v if isinstance(v, list) else [v])}
        return self.norm(v)

    def submitted(self, v):
        return self.inner.norm(v) if self.kind == "one_of" else self.norm(v)

    def same(self, want, got) -> bool:
        """set·records 원소는 그대로 같아야 하고, float 허용오차는 map·{…}·[…] 안까지 따라간다."""
        if self.kind == "one_of":
            return got in want
        if self.kind == "float":
            return abs(want - got) <= self.tol + 1e-9
        if self.kind == "map":
            return want.keys() == got.keys() and all(self.val.same(want[k], got[k]) for k in want)
        if self.kind == "object":
            return all(f.same(want[k], got[k]) for k, f in self.fields.items())
        if self.kind == "tuple":
            return all(f.same(w, g) for f, w, g in zip(self.items, want, got))
        return want == got

    def diff(self, want, got) -> str:
        if self.kind in ("set", "records"):
            return f"빠짐 {sorted(map(str, want - got))[:5]} / 더 있음 {sorted(map(str, got - want))[:5]}"
        if self.kind == "map":
            miss, extra = sorted(map(str, want.keys() - got.keys())), sorted(map(str, got.keys() - want.keys()))
            wrong = [f"{k}: {got[k]} != {want[k]}" for k in want.keys() & got.keys() if not self.val.same(want[k], got[k])]
            return f"키 빠짐 {miss[:5]} / 키 더 있음 {extra[:5]} / 값 다름 {wrong[:5]}"
        if self.kind == "object":
            return " / ".join(f"{k}: {got[k]!r} != {want[k]!r}" for k, f in self.fields.items() if not f.same(want[k], got[k]))
        return f"{got!r} != {want!r}"


def fields_of(meta: dict, part: str) -> dict[str, Spec]:
    parts = meta["parts"]
    keys = list(parts) if part == "all" else [part]
    out = {}
    for k in keys:
        if k not in parts:
            raise SystemExit(f"meta.parts에 없는 질문: {k}")
        for name, spec in parts[k].get("answer", {}).items():
            out[name] = Spec(spec)
    return out


def judge(meta: dict, answer: dict, sub_path: str, part: str = "all") -> tuple[int, list[str], str | None]:
    """(결과, 이유, 형식 오류) — 결과는 finish가 정한다."""
    fields = fields_of(meta, part)
    try:
        sub = load_submission(sub_path)
        got = {k: f.submitted(need(sub, k)) for k, f in fields.items()}
    except (FormatError, TypeError, AttributeError) as e:
        return 2, [], f"제출 형식 오류: {e}"
    why = []
    for k, f in fields.items():
        want = f.expected(answer[k])
        if not f.same(want, got[k]):
            why.append(f"{k}: {f.diff(want, got[k]) if f.kind != 'one_of' else f'{got[k]!r} 는 {sorted(map(str, want))} 중 하나가 아님'}")
    # 함정 규칙은 jarvisthon.judge.common.trap_hits 한 곳(check.py와 공유) — 비교는 이 칸의 비교 방식으로
    for tid in trap_hits(answer, got, part, keys=list(fields),
                         same=lambda k, want, g: fields[k].same(fields[k].expected(want), g)):
        why.insert(0, f"함정에 걸림: {tid}")
    return (1 if why else 0), why, None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--problem", required=True, help="문항 폴더")
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", default="all")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    meta = json.loads((Path(a.problem) / "meta.json").read_text(encoding="utf-8"))
    answer = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    _, why, fmt = judge(meta, answer, a.submission, a.part)
    return finish(why, a.verbose, fmt=fmt)


if __name__ == "__main__":
    sys.exit(main())
