import { cookies } from 'next/headers';
import { query } from './db';

export async function getSession() {
  const sid = (await cookies()).get('sid')?.value;
  if (!sid) return null;
  const [s] = await query<{ userId: string; role: string }>(
    'select user_id as "userId", role from sessions where id = $1', [sid]);
  return s ?? null;
}

export async function requireAdmin() {
  const s = await getSession();
  if (!s || s.role !== 'admin') throw new Response('forbidden', { status: 403 });
  return s;
}
