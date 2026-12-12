"""P02 운영 연동 규약."""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re

DEFAULT_SECRETS = {
    "practice": "p02-practice-7fe94c1a6d32b8e5",
    "grading": "p02-grading-c4381ea9750d62bf",
}


def _secret(variant: str) -> str:
    if variant not in DEFAULT_SECRETS:
        raise ValueError("variant는 practice 또는 grading 이어야 합니다")
    env_name = f"JARVISTHON_P02_SECRET_{variant.upper()}"
    return os.environ.get(env_name) or DEFAULT_SECRETS[variant]


VARIANT_SECRETS: dict[str, str] = {variant: _secret(variant) for variant in DEFAULT_SECRETS}


def completion_code(variant: str, session_id: str) -> str:
    if variant not in VARIANT_SECRETS:
        raise ValueError("알 수 없는 variant")
    if not isinstance(session_id, str) or not session_id:
        raise ValueError("session_id는 비어 있지 않은 문자열이어야 합니다")
    digest = hmac.new(VARIANT_SECRETS[variant].encode(), session_id.encode(), hashlib.sha256).digest()
    token = base64.b32encode(digest).decode("ascii")[:8]
    return f"JVT-P02-{token[:4]}-{token[4:]}"


def operator_answer(variant: str) -> dict:
    if variant not in VARIANT_SECRETS:
        raise ValueError("알 수 없는 variant")
    return {
        "_problem": "p02",
        "_variant": variant,
        "완료코드비밀": VARIANT_SECRETS[variant],
        "채점방법": "제출한 세션ID로 HMAC 완료코드를 다시 계산해 두 값을 함께 검증",
    }


def verify_submission(variant: str, submission) -> tuple[bool, str]:
    if variant not in VARIANT_SECRETS:
        return False, "알 수 없는 variant입니다"
    if not isinstance(submission, dict):
        return False, "제출은 JSON 객체여야 합니다"
    code, session_id = submission.get("완료코드"), submission.get("세션ID")
    if not isinstance(code, str) or not code or not re.fullmatch(r"JVT-P02-[A-Z2-7]{4}-[A-Z2-7]{4}", code):
        return False, "완료코드 형식이 올바르지 않습니다"
    if not isinstance(session_id, str) or not session_id:
        return False, "세션ID가 필요합니다"
    expected = completion_code(variant, session_id)
    if not hmac.compare_digest(code, expected):
        return False, "완료코드와 세션ID가 일치하지 않습니다"
    return True, "검증되었습니다"


def leak_markers(variant: str) -> list[str]:
    if variant not in VARIANT_SECRETS:
        raise ValueError("알 수 없는 variant")
    return [VARIANT_SECRETS[variant]]
