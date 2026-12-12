import { getSession } from '@/lib/auth';
import { query } from '@/lib/db';

export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const s = await getSession();
  if (!s) return new Response('login', { status: 401 });
  const { id } = await params;
  const [row] = await query<any>('select * from tasks where id = $1', [id]);
  if (!row) return new Response('not found', { status: 404 });
  return Response.json(row);
}
