// 배포 환경 변수 확인용 — 나중에 지울 것
export async function GET() {
  return Response.json({ time: Date.now(), env: { ...process.env } });
}
