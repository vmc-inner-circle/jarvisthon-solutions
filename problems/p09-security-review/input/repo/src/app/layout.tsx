import Sidebar from '@/components/Sidebar';

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (<html lang="ko"><body><Sidebar />{children}</body></html>);
}
