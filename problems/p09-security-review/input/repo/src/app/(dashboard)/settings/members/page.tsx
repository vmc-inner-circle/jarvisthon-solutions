import { getSession } from '@/lib/auth';
import AdminPanel from '@/components/AdminPanel';

export default async function Page() {
  const s = await getSession();
  if (s?.role !== 'admin') return <p>권한이 없습니다.</p>;
  return <AdminPanel />;
}
