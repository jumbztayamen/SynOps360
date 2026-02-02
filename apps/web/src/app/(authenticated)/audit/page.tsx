'use client';

import * as React from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  ClipboardList,
  Search,
  Filter,
  Download,
  User,
  Settings,
  FileText,
  AlertTriangle,
  GitBranch,
  Shield,
  LogIn,
  LogOut,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { useAuth } from '@/components/providers';
import { api, buildQueryParams } from '@/lib/api';
import { hasPermission } from '@/lib/rbac';
import { formatDateTime, cn } from '@/lib/utils';

interface AuditLogEntry {
  id: string;
  action: string;
  entity_type: string;
  entity_id: string | null;
  entity_name: string | null;
  details: Record<string, unknown> | null;
  ip_address: string | null;
  user_agent: string | null;
  user_id: string;
  user_name: string;
  created_at: string;
}

interface PaginatedResponse {
  items: AuditLogEntry[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

const ACTION_OPTIONS = [
  'ALL',
  'CREATE',
  'UPDATE',
  'DELETE',
  'VIEW',
  'LOGIN',
  'LOGOUT',
  'EXPORT',
  'APPROVE',
  'REJECT',
];

const ENTITY_OPTIONS = [
  'ALL',
  'incident',
  'change',
  'control',
  'evidence',
  'dr_test',
  'user',
  'organization',
  'session',
];

const getActionIcon = (action: string) => {
  const icons: Record<string, React.ComponentType<{ className?: string }>> = {
    LOGIN: LogIn,
    LOGOUT: LogOut,
    CREATE: FileText,
    UPDATE: Settings,
    DELETE: AlertTriangle,
    VIEW: User,
  };
  const Icon = icons[action] || ClipboardList;
  return <Icon className="h-4 w-4" />;
};

const getEntityIcon = (entityType: string) => {
  const icons: Record<string, React.ComponentType<{ className?: string }>> = {
    incident: AlertTriangle,
    change: GitBranch,
    control: Shield,
    user: User,
  };
  const Icon = icons[entityType] || FileText;
  return <Icon className="h-4 w-4" />;
};

const getActionColor = (action: string) => {
  const colors: Record<string, string> = {
    CREATE: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
    UPDATE: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
    DELETE: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
    VIEW: 'bg-gray-100 text-gray-800 dark:bg-gray-900 dark:text-gray-200',
    LOGIN: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200',
    LOGOUT: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200',
    APPROVE: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
    REJECT: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
    EXPORT: 'bg-cyan-100 text-cyan-800 dark:bg-cyan-900 dark:text-cyan-200',
  };
  return colors[action] || 'bg-gray-100 text-gray-800';
};

export default function AuditPage() {
  const { user } = useAuth();
  const [search, setSearch] = React.useState('');
  const [action, setAction] = React.useState('ALL');
  const [entityType, setEntityType] = React.useState('ALL');
  const [page, setPage] = React.useState(1);

  const canExport = hasPermission(user, 'audit:export');

  const { data, isLoading } = useQuery<PaginatedResponse>({
    queryKey: ['audit-logs', { search, action, entityType, page }],
    queryFn: () =>
      api.get(
        `/audit/${buildQueryParams({
          search: search || undefined,
          action: action !== 'ALL' ? action : undefined,
          entity_type: entityType !== 'ALL' ? entityType : undefined,
          page,
          size: 20,
        })}`
      ),
  });

  const handleExport = async () => {
    // In a real implementation, this would call an export endpoint
    alert('Export functionality would download audit logs as CSV');
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-3xl font-bold tracking-tight">
            <ClipboardList className="h-8 w-8" />
            Audit Log
          </h1>
          <p className="text-muted-foreground">
            Track all system activities and changes
          </p>
        </div>
        {canExport && (
          <Button variant="outline" onClick={handleExport}>
            <Download className="mr-2 h-4 w-4" />
            Export
          </Button>
        )}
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
                  placeholder="Search by user or entity..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <Select value={action} onValueChange={setAction}>
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="Action" />
              </SelectTrigger>
              <SelectContent>
                {ACTION_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Actions' : opt}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={entityType} onValueChange={setEntityType}>
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="Entity" />
              </SelectTrigger>
              <SelectContent>
                {ENTITY_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Entities' : opt.charAt(0).toUpperCase() + opt.slice(1)}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Table */}
      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[180px]">Timestamp</TableHead>
                <TableHead className="w-[150px]">User</TableHead>
                <TableHead className="w-[100px]">Action</TableHead>
                <TableHead className="w-[120px]">Entity Type</TableHead>
                <TableHead>Details</TableHead>
                <TableHead className="w-[120px]">IP Address</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                [...Array(10)].map((_, i) => (
                  <TableRow key={i}>
                    <TableCell><div className="h-4 w-32 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-24 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-6 w-16 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-full animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-24 animate-pulse rounded bg-muted" /></TableCell>
                  </TableRow>
                ))
              ) : data?.items.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="h-24 text-center">
                    No audit logs found.
                  </TableCell>
                </TableRow>
              ) : (
                data?.items.map((entry) => (
                  <TableRow key={entry.id}>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatDateTime(entry.created_at)}
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        <User className="h-4 w-4 text-muted-foreground" />
                        <span className="text-sm">{entry.user_name}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge className={cn('gap-1', getActionColor(entry.action))}>
                        {getActionIcon(entry.action)}
                        {entry.action}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2 text-sm">
                        {getEntityIcon(entry.entity_type)}
                        <span className="capitalize">{entry.entity_type.replace('_', ' ')}</span>
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="text-sm">
                        {entry.entity_name && (
                          <span className="font-medium">{entry.entity_name}</span>
                        )}
                        {entry.entity_id && !entry.entity_name && (
                          <span className="font-mono text-muted-foreground">
                            {entry.entity_id.slice(0, 8)}...
                          </span>
                        )}
                        {entry.details && Object.keys(entry.details).length > 0 && (
                          <span className="ml-2 text-muted-foreground">
                            ({Object.keys(entry.details).length} fields changed)
                          </span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell className="font-mono text-sm text-muted-foreground">
                      {entry.ip_address || '-'}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      {/* Pagination */}
      {data && data.pages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            Showing {(page - 1) * 20 + 1} to {Math.min(page * 20, data.total)} of{' '}
            {data.total} entries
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
