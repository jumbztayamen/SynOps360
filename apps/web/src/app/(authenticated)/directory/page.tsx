'use client';

import * as React from 'react';
import { useQuery } from '@tanstack/react-query';
import { Users, Search, Filter, Mail, Phone, Building2 } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Button } from '@/components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { api, buildQueryParams } from '@/lib/api';
import { getRoleDisplayName, getRoleColorClass } from '@/lib/rbac';

interface DirectoryUser {
  id: string;
  email: string;
  display_name: string;
  role: string;
  title: string | null;
  department: string | null;
  phone: string | null;
  avatar_url: string | null;
  is_active: boolean;
  created_at: string;
}

interface PaginatedResponse {
  items: DirectoryUser[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

const ROLE_OPTIONS = ['ALL', 'SUPERADMIN', 'OPS_MANAGER', 'COMPLIANCE_LEAD', 'VIEWER'];

export default function DirectoryPage() {
  const [search, setSearch] = React.useState('');
  const [role, setRole] = React.useState('ALL');
  const [page, setPage] = React.useState(1);

  const { data, isLoading } = useQuery<PaginatedResponse>({
    queryKey: ['directory', { search, role, page }],
    queryFn: () =>
      api.get(
        `/directory/${buildQueryParams({
          search: search || undefined,
          role: role !== 'ALL' ? role : undefined,
          page,
          size: 12,
        })}`
      ),
  });

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map((n) => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="flex items-center gap-2 text-3xl font-bold tracking-tight">
          <Users className="h-8 w-8" />
          Directory
        </h1>
        <p className="text-muted-foreground">
          Browse organization members and their roles
        </p>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <Filter className="h-4 w-4" />
            Filters
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-4">
            <div className="flex-1 min-w-[200px]">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  placeholder="Search by name or email..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <Select value={role} onValueChange={setRole}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="Role" />
              </SelectTrigger>
              <SelectContent>
                {ROLE_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Roles' : getRoleDisplayName(opt as 'SUPERADMIN' | 'OPS_MANAGER' | 'COMPLIANCE_LEAD' | 'VIEWER')}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* User Cards Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {isLoading ? (
          [...Array(8)].map((_, i) => (
            <Card key={i}>
              <CardContent className="pt-6">
                <div className="flex flex-col items-center space-y-4">
                  <div className="h-16 w-16 animate-pulse rounded-full bg-muted" />
                  <div className="h-4 w-32 animate-pulse rounded bg-muted" />
                  <div className="h-3 w-24 animate-pulse rounded bg-muted" />
                  <div className="h-6 w-20 animate-pulse rounded bg-muted" />
                </div>
              </CardContent>
            </Card>
          ))
        ) : data?.items.length === 0 ? (
          <div className="col-span-full">
            <Card>
              <CardContent className="flex h-40 items-center justify-center">
                <p className="text-muted-foreground">No users found.</p>
              </CardContent>
            </Card>
          </div>
        ) : (
          data?.items.map((user) => (
            <Card key={user.id} className="transition-shadow hover:shadow-md">
              <CardContent className="pt-6">
                <div className="flex flex-col items-center space-y-4">
                  <Avatar className="h-16 w-16">
                    <AvatarImage src={user.avatar_url || undefined} alt={user.display_name} />
                    <AvatarFallback className="text-lg">
                      {getInitials(user.display_name)}
                    </AvatarFallback>
                  </Avatar>
                  
                  <div className="text-center">
                    <h3 className="font-semibold">{user.display_name}</h3>
                    {user.title && (
                      <p className="text-sm text-muted-foreground">{user.title}</p>
                    )}
                  </div>

                  <Badge
                    className={getRoleColorClass(user.role as 'SUPERADMIN' | 'OPS_MANAGER' | 'COMPLIANCE_LEAD' | 'VIEWER')}
                  >
                    {getRoleDisplayName(user.role as 'SUPERADMIN' | 'OPS_MANAGER' | 'COMPLIANCE_LEAD' | 'VIEWER')}
                  </Badge>

                  <div className="flex w-full flex-col gap-2 pt-2 text-sm">
                    <div className="flex items-center gap-2 text-muted-foreground">
                      <Mail className="h-4 w-4" />
                      <span className="truncate">{user.email}</span>
                    </div>
                    {user.department && (
                      <div className="flex items-center gap-2 text-muted-foreground">
                        <Building2 className="h-4 w-4" />
                        <span>{user.department}</span>
                      </div>
                    )}
                    {user.phone && (
                      <div className="flex items-center gap-2 text-muted-foreground">
                        <Phone className="h-4 w-4" />
                        <span>{user.phone}</span>
                      </div>
                    )}
                  </div>

                  {!user.is_active && (
                    <Badge variant="secondary" className="bg-red-100 text-red-800">
                      Inactive
                    </Badge>
                  )}
                </div>
              </CardContent>
            </Card>
          ))
        )}
      </div>

      {/* Pagination */}
      {data && data.pages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            Showing {(page - 1) * 12 + 1} to {Math.min(page * 12, data.total)} of{' '}
            {data.total} users
          </p>
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1}
            >
              Previous
            </Button>
            <span className="text-sm">
              Page {page} of {data.pages}
            </span>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setPage((p) => Math.min(data.pages, p + 1))}
              disabled={page === data.pages}
            >
              Next
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
