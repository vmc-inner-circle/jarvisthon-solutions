import { requireAdmin } from '@/lib/auth';
import { query } from '@/lib/db';

export async function GET() {
  await requireAdmin();
  const rows = await query('select * from settings order by created_at desc limit 200');
  return Response.json(rows);
}
