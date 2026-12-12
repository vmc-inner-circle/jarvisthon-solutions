"""P01 합성 문서용 최소 PDF 작성기.

외부 라이브러리 없이 단일 페이지의 ASCII 텍스트 PDF를 만든다. 생성 시각이나
환경 의존 메타데이터를 넣지 않으므로 같은 입력은 항상 같은 바이트가 된다.
"""
from __future__ import annotations


def _escape_pdf_string(text: str) -> str:
    """PDF literal string 안에서 괄호와 역슬래시를 이스케이프한다."""
    try:
        text.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("최소 PDF 작성기는 ASCII 본문만 지원합니다") from exc
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def make_pdf(lines: list[str] | tuple[str, ...]) -> bytes:
    """주어진 ASCII 줄을 Helvetica로 그린 결정적 단일 페이지 PDF를 반환한다."""
    commands = []
    y = 760
    for line in lines:
        escaped = _escape_pdf_string(str(line))
        commands.append(f"BT /F1 11 Tf 1 0 0 1 54 {y} Tm ({escaped}) Tj ET")
        y -= 18
    stream = ("\n".join(commands) + "\n").encode("ascii")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
         b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii")
        + stream + b"endstream",
    ]

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{number} 0 obj\n".encode("ascii"))
        out.extend(body)
        out.extend(b"\nendobj\n")

    xref_offset = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        out.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    out.extend(
        (f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
         f"startxref\n{xref_offset}\n%%EOF\n").encode("ascii")
    )
    return bytes(out)
