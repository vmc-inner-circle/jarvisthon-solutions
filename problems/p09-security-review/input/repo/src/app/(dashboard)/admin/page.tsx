'use client';
import { useEffect, useState } from 'react';
import AdminPanel from '@/components/AdminPanel';

export default function Page() {
  const [isAdmin, setIsAdmin] = useState(false);
  useEffect(() => setIsAdmin(localStorage.getItem('role') === 'admin'), []);
  if (!isAdmin) return <p>권한이 없습니다.</p>;
  return <AdminPanel />;
}
