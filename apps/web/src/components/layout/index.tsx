'use client';

import { Sidebar } from './sidebar';
import { Header } from './header';

interface DashboardLayoutProps {
  children: React.ReactNode;
}

export function DashboardLayout({ children }: DashboardLayoutProps) {
  return (
    <div className="min-h-screen bg-background">
      <Sidebar />
      <Header />
      <main className="ml-64 mt-16 min-h-[calc(100vh-4rem)] p-6">{children}</main>
    </div>
  );
}

export { Sidebar } from './sidebar';
export { Header } from './header';
