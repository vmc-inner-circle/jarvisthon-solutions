"""p31·p32 채점 — 문항 서버가 마감에 성공한 세션에만 주는 완료코드(세션ID의 HMAC)인지 다시 계산해 본다.

서버에 묻지 않는다. 비밀은 answer.json(서버에만 있음)에 있고, 문항 서버(problems/pNN/server)와 같은 값이다.
"""
import base64, hashlib, hmac, re

from .common import FormatError, need


def check(ans: dict, sub: dict) -> list[str]:
    code, sid = need(sub, "완료코드"), need(sub, "세션ID")
    if not isinstance(code, str) or not re.fullmatch(rf"{ans['prefix']}-[A-Z2-7]{{4}}-[A-Z2-7]{{4}}", code.strip()):
        raise FormatError(f"완료코드는 {ans['prefix']}-XXXX-XXXX 꼴")
    if not isinstance(sid, str) or not sid.strip():
        raise FormatError("세션ID는 비어 있지 않은 문자열")
    digest = hmac.new(ans["secret"].encode(), sid.strip().encode(), hashlib.sha256).digest()
    token = base64.b32encode(digest).decode("ascii")[:8]
    expected = f"{ans['prefix']}-{token[:4]}-{token[4:]}"
    return [] if hmac.compare_digest(code.strip(), expected) else ["완료코드와 세션ID가 맞지 않음"]
