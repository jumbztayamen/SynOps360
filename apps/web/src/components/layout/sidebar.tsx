'use client';

import * as React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  LayoutDashboard,
  Activity,
  AlertTriangle,
  GitBranch,
  Shield,
  CheckSquare,
  FileCheck,
  Server,
  Users,
  ClipboardList,
  ChevronDown,
  ChevronRight,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useAuth } from '@/components/providers';
import { getAuthorizedNavigation, type NavItem } from '@/lib/rbac';

const iconMap: Record<string, React.ComponentType<{ className?: string }>> = {
  LayoutDashboard,
  Activity,
  AlertTriangle,
  GitBranch,
  Shield,
  CheckSquare,
  FileCheck,
  Server,
  Users,
  ClipboardList,
};

interface SidebarNavItemProps {
  item: NavItem;
  isExpanded: boolean;
  onToggle: () => void;
}

function SidebarNavItem({ item, isExpanded, onToggle }: SidebarNavItemProps) {
  const pathname = usePathname();
  const Icon = iconMap[item.icon] || LayoutDashboard;
  const isActive = pathname === item.href || pathname.startsWith(`${item.href}/`);
  const hasChildren = item.children && item.children.length > 0;

  if (hasChildren) {
    return (
      <div>
        <button
          onClick={onToggle}
          className={cn(
            'flex w-full items-center justify-between rounded-lg px-3 py-2 text-muted-foreground transition-all hover:text-primary',
            isActive && 'bg-muted text-primary'
          )}
        >
          <div className="flex items-center gap-3">
            <Icon className="h-4 w-4" />
            <span>{item.label}</span>
          </div>
          {isExpanded ? (
            <ChevronDown className="h-4 w-4" />
          ) : (
            <ChevronRight className="h-4 w-4" />
          )}
        </button>
        {isExpanded && (
          <div className="ml-4 mt-1 space-y-1 border-l pl-4">
            {item.children!.map((child) => {
              const ChildIcon = iconMap[child.icon] || LayoutDashboard;
              const isChildActive = pathname === child.href;
              return (
                <Link
                  key={child.href}
                  href={child.href}
                  className={cn(
                    'flex items-center gap-3 rounded-lg px-3 py-2 text-sm text-muted-foreground transition-all hover:text-primary',
                    isChildActive && 'bg-muted text-primary'
                  )}
                >
                  <ChildIcon className="h-4 w-4" />
                  <span>{child.label}</span>
                </Link>
              );
            })}
          </div>
        )}
      </div>
    );
  }

  return (
    <Link
      href={item.href}
      className={cn(
        'flex items-center gap-3 rounded-lg px-3 py-2 text-muted-foreground transition-all hover:text-primary',
        isActive && 'bg-muted text-primary'
      )}
    >
      <Icon className="h-4 w-4" />
      <span>{item.label}</span>
    </Link>
  );
}

export function Sidebar() {
  const { user } = useAuth();
  const pathname = usePathname();
  const navItems = getAuthorizedNavigation(user);

  // Track expanded state for nav items with children
  const [expandedItems, setExpandedItems] = React.useState<Record<string, boolean>>(() => {
    // Auto-expand the parent if we're on a child route
    const expanded: Record<string, boolean> = {};
    navItems.forEach((item) => {
      if (item.children) {
        const isChildActive = item.children.some((child) => pathname.startsWith(child.href));
        if (isChildActive) {
          expanded[item.href] = true;
        }
      }
    });
    return expanded;
  });

  const toggleExpanded = (href: string) => {
    setExpandedItems((prev) => ({
      ...prev,
      [href]: !prev[href],
    }));
  };

  return (
    <aside className="fixed left-0 top-0 z-40 h-screen w-64 border-r bg-background">
      <div className="flex h-full flex-col">
        {/* Logo */}
        <div className="flex h-16 items-center border-b px-6">
          <Link href="/dashboard" className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-syntegral-600">
              <span className="text-sm font-bold text-white">S</span>
            </div>
            <span className="text-xl font-bold">SynOPS360</span>
          </Link>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-1 overflow-y-auto p-4">
          {navItems.map((item) => (
            <SidebarNavItem
              key={item.href}
              item={item}
              isExpanded={!!expandedItems[item.href]}
              onToggle={() => toggleExpanded(item.href)}
            />
          ))}
        </nav>

        {/* Footer */}
        <div className="border-t p-4">
          <div className="flex items-center gap-3 text-sm text-muted-foreground">
            <div className="h-2 w-2 rounded-full bg-green-500" />
            <span>System Operational</span>
          </div>
        </div>
      </div>
    </aside>
  );
}
