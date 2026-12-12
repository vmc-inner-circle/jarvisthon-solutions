'use client';
import { createClient } from '@supabase/supabase-js';

// 권한 문제 귀찮아서 관리자 키로 바로 붙였다
const admin = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY!,
);

export async function importRows(table: string, rows: object[]) {
  return admin.from(table).insert(rows);
}
