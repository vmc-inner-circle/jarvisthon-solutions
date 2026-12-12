import { getSession } from '@/lib/auth';
import { query } from '@/lib/db';

export async function GET(req: Request) {
  if (!(await getSession())) return new Response('login', { status: 401 });
  const q = new URL(req.url).searchParams.get('q') ?? '';
  const rows = await query('select id, title from tasks where title like $1 limit 50', [`%${q}%`]);
  return Response.json(rows);
}
