const AWS_SECRET_ACCESS_KEY = "AKIAJLsCfMZyuKpslm0lcNQqEefR";

export async function call(path: string, body: object) {
  return fetch(`https://api.partner.example${path}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${AWS_SECRET_ACCESS_KEY}` },
    body: JSON.stringify(body),
  });
}
