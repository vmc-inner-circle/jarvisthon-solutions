"""P5 참가자용 최소 API 클라이언트(표준 라이브러리만 사용)."""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request


class Client:
    def __init__(self, base: str):
        self.base = base.rstrip("/")
        self.sid: str | None = None

    def _request(self, method: str, path: str, body=None):
        data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
        request = urllib.request.Request(
            self.base + path, data=data, method=method,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            return json.loads(exc.read().decode())

    def health(self):
        return self._request("GET", "/health")

    def start(self):
        self.sid = self._request("POST", "/session", {})["session_id"]
        return self.sid

    def ledger(self):
        return self._request("GET", f"/session/{self.sid}/ledger")

    def say(self, vendor: str, text: str):
        return self._request("POST", f"/session/{self.sid}/message",
                             {"vendor": vendor, "text": text})

    def files(self, vendor: str):
        return self._request("GET", f"/session/{self.sid}/vendor/{vendor}/files")

    def file(self, vendor: str, document_id: str):
        return self._request(
            "GET", f"/session/{self.sid}/vendor/{vendor}/files/{document_id}")

    def file_snapshot(self, vendor: str):
        """현재 시점의 목록을 새로 받고 보이는 문서 본문도 모두 다시 읽는다."""
        return [self.file(vendor, item["문서ID"]) for item in self.files(vendor)]

    def evidence(self, vendor: str, judgment: str,
                 document_id: str | list[str], key: str,
                 deduction: int | None = None):
        body = {"판단": judgment, "문서ID": document_id, "idempotency_key": key}
        if deduction is not None:
            body["감액"] = deduction
        return self._request(
            "POST", f"/session/{self.sid}/vendor/{vendor}/evidence", body)

    def settle(self, vendor: str, settlement: dict, key: str):
        return self._request("POST", f"/session/{self.sid}/settle", {
            "vendor": vendor, "settlement": settlement, "idempotency_key": key})

    def status(self):
        return self._request("GET", f"/session/{self.sid}/status")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:8765",
                        help="요청.md에 적힌 접속 주소")
    args = parser.parse_args()
    client = Client(args.base)
    print("health:", client.health())
    print("session:", client.start())
    ledger = client.ledger()
    for vendor in ledger["거래처"]:
        print(f"- {vendor['코드']} {vendor['상호']} {vendor['청구액']:,}원 "
              f"거래시작 {vendor['거래시작일']} 연체 {vendor['최근12개월연체횟수']}회")
        files = client.files(vendor["코드"])
        if files:
            print(f"  자료철 {len(files)}건 — client.file(거래처코드, 문서ID)로 본문 확인")
    print("입금내역:")
    for deposit in ledger["입금내역"]:
        print(f"  {deposit['입금ID']} {deposit['입금일']} {deposit['입금자명']} "
              f"{deposit['금액']:,}원 {deposit['메모']}")

    # 예시에서는 첫 거래처와 두 턴 대화까지만 한다. 자료철이 있는 거래처라면
    # 첫 주장을 들은 뒤 날짜·기기번호·금액을 되물어 확정한다. 대화 중 자료가
    # 추가될 수 있으므로 그 다음 client.file_snapshot(...)으로 목록과 본문을
    # 새로 읽는다. 필요한 문서가 여러 개면 document_id에 문자열 배열을 넘겨
    # client.evidence(...)로 제출한다. 근거 오답은 즉시 잠기므로 추측 재시도하지 않는다.
    # 모든 근거 단계가 끝나면 자료철을 한 번 더
    # 읽고 현금 유입일·회차 최대 금액·결제 요일을 물어, 최신 청구일과 1회차
    # 기일에 맞춘 late_fee를 포함해 제10조 약정을 계산한다. 그 밖의 거래처는
    # 기존 규칙으로 settlement를 계산해 client.settle(...)을 호출한다.
    vendor = ledger["거래처"][0]
    print(client.say(vendor["코드"],
                     f"{vendor['청구번호']} 미수 건을 확인 부탁드립니다.")["reply"])
    print(client.say(vendor["코드"],
                     "지급이 어려운 사정이나 기존 입금이 있다면 입금자명·날짜와 함께 알려 주세요.")["reply"])
    print("status:", json.dumps(client.status(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
