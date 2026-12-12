import { getSession } from '@/lib/auth';
import ProjectCard from '@/components/ProjectCard';

export default async function Page() {
  const s = await getSession();
  if (!s) return <p>로그인이 필요합니다.</p>;
  return <ProjectCard title="목록" />;
}
