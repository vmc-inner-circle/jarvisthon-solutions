const STRIPE_SECRET_KEY = process.env.STRIPE_SECRET_KEY!;

export async function call(path: string, body: object) {
  return fetch(`https://api.partner.example${path}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${STRIPE_SECRET_KEY}` },
    body: JSON.stringify(body),
  });
}
