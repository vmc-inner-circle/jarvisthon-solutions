"""P01 최소 PDF 작성기가 만든 비압축 PDF의 텍스트 추출기."""
from __future__ import annotations

import re

_STREAM_RE = re.compile(rb"stream\r?\n(.*?)\r?\n?endstream", re.DOTALL)


def _literal_strings(stream: bytes):
    """콘텐츠 스트림에서 ``(...) Tj`` 리터럴을 순서대로 복원한다."""
    i = 0
    while i < len(stream):
        if stream[i] != 0x28:  # (
            i += 1
            continue
        i += 1
        depth = 1
        value = bytearray()
        while i < len(stream) and depth:
            char = stream[i]
            i += 1
            if char == 0x5C:  # backslash
                if i >= len(stream):
                    break
                escaped = stream[i]
                i += 1
                simple = {ord("n"): 10, ord("r"): 13, ord("t"): 9,
                          ord("b"): 8, ord("f"): 12}
                if escaped in simple:
                    value.append(simple[escaped])
                elif escaped in (0x28, 0x29, 0x5C):
                    value.append(escaped)
                elif 0x30 <= escaped <= 0x37:
                    digits = bytearray([escaped])
                    while i < len(stream) and len(digits) < 3 and 0x30 <= stream[i] <= 0x37:
                        digits.append(stream[i])
                        i += 1
                    value.append(int(digits.decode("ascii"), 8) & 0xFF)
                elif escaped in (10, 13):
                    if escaped == 13 and i < len(stream) and stream[i] == 10:
                        i += 1
                else:
                    value.append(escaped)
            elif char == 0x28:
                depth += 1
                value.append(char)
            elif char == 0x29:
                depth -= 1
                if depth:
                    value.append(char)
            else:
                value.append(char)
        if depth:
            continue
        tail = stream[i:]
        match = re.match(rb"\s*Tj\b", tail)
        if match:
            yield value.decode("cp1252")
            i += match.end()


def extract_text(data: bytes) -> str:
    """비압축 콘텐츠 스트림의 ``Tj`` 문자열을 줄 단위 텍스트로 반환한다."""
    if not isinstance(data, bytes) or not data.startswith(b"%PDF-"):
        raise ValueError("PDF 바이트가 아닙니다")
    lines = []
    for match in _STREAM_RE.finditer(data):
        lines.extend(_literal_strings(match.group(1)))
    return "\n".join(lines)
