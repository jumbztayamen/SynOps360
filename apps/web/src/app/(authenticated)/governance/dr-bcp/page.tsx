'use client';

import * as React from 'react';
import Link from 'next/link';
import { useQuery } from '@tanstack/react-query';
import {
  Server,
  Plus,
  Search,
  Filter,
  MoreHorizontal,
  Eye,
  Edit,
  CheckCircle,
  XCircle,
  Clock,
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
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useAuth } from '@/components/providers';
import { api, buildQueryParams } from '@/lib/api';
import { hasPermission } from '@/lib/rbac';
import { formatDate, getStatusColor, truncate, cn } from '@/lib/utils';

interface DRTest {
  id: string;
  identifier: string;
  name: string;
  description: string;
  test_type: string;
  scope: string;
  status: string;
  scheduled_date: string;
  executed_date: string | null;
  rto_target_hours: number;
  rto_actual_hours: number | null;
  rpo_target_hours: number;
  rpo_actual_hours: number | null;
  lead_id: string;
  lead_name: string;
  created_at: string;
}

interface PaginatedResponse {
  items: DRTest[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

const STATUS_OPTIONS = ['ALL', 'PLANNED', 'IN_PROGRESS', 'PASSED', 'FAILED_WITH_ISSUES', 'CANCELLED'];
const TYPE_OPTIONS = ['ALL', 'TABLETOP', 'FUNCTIONAL', 'FULL_SCALE'];

export default function DRBCPPage() {
  const { user } = useAuth();
  const [search, setSearch] = React.useState('');
  const [status, setStatus] = React.useState('ALL');
  const [testType, setTestType] = React.useState('ALL');
  const [page, setPage] = React.useState(1);

  const canCreate = hasPermission(user, 'dr_tests:create');
  const canEdit = hasPermission(user, 'dr_tests:edit');

  const { data, isLoading } = useQuery<PaginatedResponse>({
    queryKey: ['dr-tests', { search, status, testType, page }],
    queryFn: () =>
      api.get(
        `/governance/dr-tests${buildQueryParams({
          search: search || undefined,
          status: status !== 'ALL' ? status : undefined,
          test_type: testType !== 'ALL' ? testType : undefined,
          page,
          size: 10,
        })}`
      ),
  });

  const getStatusIcon = (testStatus: string) => {
    switch (testStatus) {
      case 'PASSED':
        return <CheckCircle className="h-4 w-4 text-green-600" />;
      case 'FAILED_WITH_ISSUES':
        return <XCircle className="h-4 w-4 text-red-600" />;
      case 'PLANNED':
      case 'IN_PROGRESS':
        return <Clock className="h-4 w-4 text-blue-600" />;
      default:
        return null;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-3xl font-bold tracking-tight">
            <Server className="h-8 w-8" />
            DR/BCP Tests
          </h1>
          <p className="text-muted-foreground">
            Disaster Recovery and Business Continuity testing records
          </p>
        </div>
        {canCreate && (
          <Button asChild>
            <Link href="/governance/dr-bcp/new">
              <Plus className="mr-2 h-4 w-4" />
              Schedule Test
            </Link>
          </Button>
        )}
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <CheckCircle className="h-5 w-5 text-green-600" />
              <div className="text-2xl font-bold text-green-600">
                {data?.items.filter((t) => t.status === 'PASSED').length || 0}
              </div>
            </div>
            <p className="text-sm text-muted-foreground">Tests Passed</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <XCircle className="h-5 w-5 text-red-600" />
              <div className="text-2xl font-bold text-red-600">
                {data?.items.filter((t) => t.status === 'FAILED_WITH_ISSUES').length || 0}
              </div>
            </div>
            <p className="text-sm text-muted-foreground">Failed with Issues</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2">
              <Clock className="h-5 w-5 text-blue-600" />
              <div className="text-2xl font-bold text-blue-600">
                {data?.items.filter((t) => t.status === 'PLANNED').length || 0}
              </div>
            </div>
            <p className="text-sm text-muted-foreground">Planned</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="text-2xl font-bold">{data?.total || 0}</div>
            <p className="text-sm text-muted-foreground">Total Tests</p>
          </CardContent>
        </Card>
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
                  placeholder="Search tests..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <Select value={testType} onValueChange={setTestType}>
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="Type" />
              </SelectTrigger>
              <SelectContent>
                {TYPE_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Types' : opt.replace('_', ' ')}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={status} onValueChange={setStatus}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="Status" />
              </SelectTrigger>
              <SelectContent>
                {STATUS_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Statuses' : opt.replace('_', ' ')}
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
                <TableHead className="w-[120px]">ID</TableHead>
                <TableHead>Name</TableHead>
                <TableHead className="w-[120px]">Type</TableHead>
                <TableHead className="w-[140px]">Status</TableHead>
                <TableHead className="w-[100px]">RTO</TableHead>
                <TableHead className="w-[100px]">RPO</TableHead>
                <TableHead className="w-[120px]">Scheduled</TableHead>
                <TableHead className="w-[60px]"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                [...Array(5)].map((_, i) => (
                  <TableRow key={i}>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-full animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-6 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-6 w-24 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-12 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-12 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell></TableCell>
                  </TableRow>
                ))
              ) : data?.items.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={8} className="h-24 text-center">
                    No DR/BCP tests found.
                  </TableCell>
                </TableRow>
              ) : (
                data?.items.map((test) => (
                  <TableRow key={test.id}>
                    <TableCell className="font-mono text-sm">
                      {test.identifier}
                    </TableCell>
                    <TableCell>
                      <div>
                        <p className="font-medium">{truncate(test.name, 40)}</p>
                        <p className="text-sm text-muted-foreground">
                          Lead: {test.lead_name}
                        </p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">{test.test_type.replace('_', ' ')}</Badge>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-2">
                        {getStatusIcon(test.status)}
                        <Badge className={getStatusColor(test.status)}>
                          {test.status.replace('_', ' ')}
                        </Badge>
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="text-sm">
                        <span className="font-medium">{test.rto_target_hours}h</span>
                        {test.rto_actual_hours !== null && (
                          <span
                            className={cn(
                              'ml-1',
                              test.rto_actual_hours <= test.rto_target_hours
                                ? 'text-green-600'
                                : 'text-red-600'
                            )}
                          >
                            ({test.rto_actual_hours}h)
                          </span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell>
                      <div className="text-sm">
                        <span className="font-medium">{test.rpo_target_hours}h</span>
                        {test.rpo_actual_hours !== null && (
                          <span
                            className={cn(
                              'ml-1',
                              test.rpo_actual_hours <= test.rpo_target_hours
                                ? 'text-green-600'
                                : 'text-red-600'
                            )}
                          >
                            ({test.rpo_actual_hours}h)
                          </span>
                        )}
                      </div>
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatDate(test.scheduled_date)}
                    </TableCell>
                    <TableCell>
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon">
                            <MoreHorizontal className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem asChild>
                            <Link href={`/governance/dr-bcp/${test.id}`}>
                              <Eye className="mr-2 h-4 w-4" />
                              View Report
                            </Link>
                          </DropdownMenuItem>
                          {canEdit && test.status === 'PLANNED' && (
                            <DropdownMenuItem asChild>
                              <Link href={`/governance/dr-bcp/${test.id}/edit`}>
                                <Edit className="mr-2 h-4 w-4" />
                                Edit
                              </Link>
                            </DropdownMenuItem>
                          )}
                        </DropdownMenuContent>
                      </DropdownMenu>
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
            Showing {(page - 1) * 10 + 1} to {Math.min(page * 10, data.total)} of{' '}
            {data.total} results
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
            <span className="text-sm">Page {page} of {data.pages}</span>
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
