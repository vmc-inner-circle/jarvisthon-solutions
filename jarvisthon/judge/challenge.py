"""p61~p64 채점 — 관문 서버가 통과한 사람에게 서명해 준 토큰인지 서버 /c/redeem에 묻는다. 생성 쪽은 gen/challenge.py.

다른 제출자가 같은 토큰을 내면 돌려쓰기로 막는다.
환경 변수: JARVISTHON_URL(기본 운영 서버) · JARVISTHON_CHALLENGE_ADMIN(redeem 키, 운영진만) · JARVISTHON_SUBMITTER(제출자 — 채점 엔진이 넣는다)
"""
import json, os, re, urllib.request

from .common import FormatError, need

BASE = os.environ.get("JARVISTHON_URL", "https://jarvisthon.vibemafiaclub.com").rstrip("/")  # gen/challenge.py와 같은 값


def token_of(sub: dict) -> str:
    t = need(sub, "token")
    if not isinstance(t, str) or not re.fullmatch(r"p6[1-4]\.[a-z0-9]{6,24}\.\d{10,14}\.[0-9a-f]{12}\.[A-Za-z0-9_-]{20,64}", t.strip()):
        raise FormatError("token은 통과 화면에 뜬 토큰 문자열 그대로")
    return t.strip()


def redeem(ans: dict, token: str) -> list[str]:
    key = os.environ.get("JARVISTHON_CHALLENGE_ADMIN")
    if not key:
        return ["채점 키(JARVISTHON_CHALLENGE_ADMIN) 없음 — 운영진 확인 필요"]
    body = json.dumps({"token": token, "problem": ans["problem"], "rid": ans["rid"],
                       "submitter": os.environ.get("JARVISTHON_SUBMITTER", "")}).encode()
    req = urllib.request.Request(f"{BASE}/c/redeem", data=body, method="POST",
                                 headers={"content-type": "application/json", "x-admin-key": key})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=15).read())
    except Exception as e:  # 서버 장애는 참가자 탓이 아니다
        return [f"관문 서버 조회 실패(재채점 필요): {type(e).__name__}"]
    return [] if r.get("ok") else [f"토큰 거절: {r.get('why', '?')}"]


def redeem_code(ans: dict, code: str) -> tuple[list[str], dict]:
    """p65 — 변경번호로 묻는다. (오류 목록, 서버 응답 — ok면 slot{day, part})"""
    key = os.environ.get("JARVISTHON_CHALLENGE_ADMIN")
    if not key:
        return ["채점 키(JARVISTHON_CHALLENGE_ADMIN) 없음 — 운영진 확인 필요"], {}
    body = json.dumps({"code": code, "problem": ans["problem"], "rid": ans["rid"],
                       "submitter": os.environ.get("JARVISTHON_SUBMITTER", "")}).encode()
    req = urllib.request.Request(f"{BASE}/c/redeem", data=body, method="POST",
                                 headers={"content-type": "application/json", "x-admin-key": key})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=15).read())
    except Exception as e:  # 서버 장애는 참가자 탓이 아니다
        return [f"관문 서버 조회 실패(재채점 필요): {type(e).__name__}"], {}
    return ([] if r.get("ok") else [f"변경번호 거절: {r.get('why', '?')}"]), r
