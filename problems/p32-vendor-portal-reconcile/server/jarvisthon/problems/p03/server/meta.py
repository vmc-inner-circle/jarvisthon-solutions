"""Build, grading, and leak-check integration contract for P03."""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
from typing import Any

_DEFAULT_SECRETS = {
    "practice": "p03-practice-local-secret-7b1f4e9a2c6d",
    "grading": "p03-grading-local-secret-91d5a8c3e7f2",
}

VARIANT_SECRETS: dict[str, str] = {
    variant: os.environ.get(f"JARVISTHON_P03_SECRET_{variant.upper()}", default)
    for variant, default in _DEFAULT_SECRETS.items()
}


def completion_code(variant: str, session_id: str) -> str:
    if variant not in VARIANT_SECRETS:
        raise ValueError("unknown variant")
    if not isinstance(session_id, str) or not session_id:
        raise ValueError("session_id must be a non-empty string")
    digest = hmac.new(VARIANT_SECRETS[variant].encode("utf-8"),
                      session_id.encode("utf-8"), hashlib.sha256).digest()
    compact = base64.b32encode(digest).decode("ascii").rstrip("=")[:8]
    return f"JVT-P03-{compact[:4]}-{compact[4:]}"


def operator_answer(variant: str) -> dict[str, str]:
    if variant not in VARIANT_SECRETS:
        raise ValueError("unknown variant")
    return {
        "_problem": "p03",
        "_variant": variant,
        "완료코드비밀": VARIANT_SECRETS[variant],
        "채점방법": "제출한 세션ID를 variant 비밀키로 HMAC-SHA256 후 base32 앞 8자와 비교",
    }


def verify_submission(variant: str, submission: Any) -> tuple[bool, str]:
    if variant not in VARIANT_SECRETS:
        return False, "알 수 없는 variant입니다."
    if not isinstance(submission, dict):
        return False, "제출물은 JSON 객체여야 합니다."
    code = submission.get("완료코드")
    session_id = submission.get("세션ID")
    if (not isinstance(code, str) or isinstance(code, bool) or not code or
            not isinstance(session_id, str) or isinstance(session_id, bool) or not session_id):
        return False, "완료코드와 세션ID를 문자열로 모두 제출하세요."
    expected = completion_code(variant, session_id)
    if not hmac.compare_digest(code, expected):
        return False, "완료코드가 세션ID 또는 variant와 맞지 않습니다."
    return True, "완료코드가 확인되었습니다."


def leak_markers(variant: str) -> list[str]:
    if variant not in VARIANT_SECRETS:
        raise ValueError("unknown variant")
    # Include both built-in values as well as an environment override.  This
    # catches an accidental package leak regardless of the build environment.
    return sorted(set(_DEFAULT_SECRETS.values()) | {VARIANT_SECRETS[variant]})


__all__ = [
    "VARIANT_SECRETS", "completion_code", "leak_markers",
    "operator_answer", "verify_submission",
]

