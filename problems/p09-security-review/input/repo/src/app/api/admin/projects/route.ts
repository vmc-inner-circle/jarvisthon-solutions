import { query } from '@/lib/db';

export async function GET() {
  const rows = await query('select * from projects order by created_at desc limit 200');
  return Response.json(rows);
}
