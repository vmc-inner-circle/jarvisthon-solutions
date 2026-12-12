const SLACK_BOT_TOKEN = process.env.SLACK_BOT_TOKEN!;

export async function call(path: string, body: object) {
  return fetch(`https://api.partner.example${path}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${SLACK_BOT_TOKEN}` },
    body: JSON.stringify(body),
  });
}
