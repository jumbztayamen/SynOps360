'use client';

import * as React from 'react';
import Link from 'next/link';
import { useQuery } from '@tanstack/react-query';
import {
  CheckSquare,
  Plus,
  Search,
  Filter,
  MoreHorizontal,
  Eye,
  Edit,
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
import { formatDate, getStatusColor, truncate } from '@/lib/utils';

interface Control {
  id: string;
  identifier: string;
  name: string;
  description: string;
  framework: string;
  category: string;
  effectiveness: string;
  owner_id: string;
  owner_name: string;
  last_assessed: string | null;
  next_review: string | null;
  created_at: string;
}

interface PaginatedResponse {
  items: Control[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

const FRAMEWORK_OPTIONS = ['ALL', 'SOC2', 'ISO27001', 'NIST', 'PCI-DSS', 'HIPAA', 'GDPR'];
const EFFECTIVENESS_OPTIONS = ['ALL', 'EFFECTIVE', 'PARTIALLY_EFFECTIVE', 'INEFFECTIVE', 'NOT_ASSESSED'];

export default function ControlsPage() {
  const { user } = useAuth();
  const [search, setSearch] = React.useState('');
  const [framework, setFramework] = React.useState('ALL');
  const [effectiveness, setEffectiveness] = React.useState('ALL');
  const [page, setPage] = React.useState(1);

  const canCreate = hasPermission(user, 'controls:create');
  const canEdit = hasPermission(user, 'controls:edit');

  const { data, isLoading } = useQuery<PaginatedResponse>({
    queryKey: ['controls', { search, framework, effectiveness, page }],
    queryFn: () =>
      api.get(
        `/governance/controls${buildQueryParams({
          search: search || undefined,
          framework: framework !== 'ALL' ? framework : undefined,
          effectiveness: effectiveness !== 'ALL' ? effectiveness : undefined,
          page,
          size: 10,
        })}`
      ),
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="flex items-center gap-2 text-3xl font-bold tracking-tight">
            <CheckSquare className="h-8 w-8" />
            Controls Register
          </h1>
          <p className="text-muted-foreground">
            Manage compliance controls and their effectiveness
          </p>
        </div>
        {canCreate && (
          <Button asChild>
            <Link href="/governance/controls/new">
              <Plus className="mr-2 h-4 w-4" />
              New Control
            </Link>
          </Button>
        )}
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardContent className="pt-6">
            <div className="text-2xl font-bold text-green-600">
              {data?.items.filter((c) => c.effectiveness === 'EFFECTIVE').length || 0}
            </div>
            <p className="text-sm text-muted-foreground">Effective</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="text-2xl font-bold text-yellow-600">
              {data?.items.filter((c) => c.effectiveness === 'PARTIALLY_EFFECTIVE').length || 0}
            </div>
            <p className="text-sm text-muted-foreground">Partially Effective</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="text-2xl font-bold text-red-600">
              {data?.items.filter((c) => c.effectiveness === 'INEFFECTIVE').length || 0}
            </div>
            <p className="text-sm text-muted-foreground">Ineffective</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="text-2xl font-bold text-gray-600">
              {data?.items.filter((c) => c.effectiveness === 'NOT_ASSESSED').length || 0}
            </div>
            <p className="text-sm text-muted-foreground">Not Assessed</p>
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
                  placeholder="Search controls..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <Select value={framework} onValueChange={setFramework}>
              <SelectTrigger className="w-[150px]">
                <SelectValue placeholder="Framework" />
              </SelectTrigger>
              <SelectContent>
                {FRAMEWORK_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Frameworks' : opt}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={effectiveness} onValueChange={setEffectiveness}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="Effectiveness" />
              </SelectTrigger>
              <SelectContent>
                {EFFECTIVENESS_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Effectiveness' : opt.replace('_', ' ')}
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
                <TableHead className="w-[100px]">Framework</TableHead>
                <TableHead className="w-[150px]">Effectiveness</TableHead>
                <TableHead className="w-[150px]">Owner</TableHead>
                <TableHead className="w-[120px]">Next Review</TableHead>
                <TableHead className="w-[60px]"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                [...Array(5)].map((_, i) => (
                  <TableRow key={i}>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-full animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-6 w-16 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-6 w-24 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-24 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell></TableCell>
                  </TableRow>
                ))
              ) : data?.items.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="h-24 text-center">
                    No controls found.
                  </TableCell>
                </TableRow>
              ) : (
                data?.items.map((control) => (
                  <TableRow key={control.id}>
                    <TableCell className="font-mono text-sm">
                      {control.identifier}
                    </TableCell>
                    <TableCell>
                      <div>
                        <p className="font-medium">{truncate(control.name, 40)}</p>
                        <p className="text-sm text-muted-foreground">
                          {control.category}
                        </p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">{control.framework}</Badge>
                    </TableCell>
                    <TableCell>
                      <Badge className={getStatusColor(control.effectiveness)}>
                        {control.effectiveness.replace('_', ' ')}
                      </Badge>
                    </TableCell>
                    <TableCell>{control.owner_name}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {control.next_review ? formatDate(control.next_review) : 'Not set'}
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
                            <Link href={`/governance/controls/${control.id}`}>
                              <Eye className="mr-2 h-4 w-4" />
                              View
                            </Link>
                          </DropdownMenuItem>
                          {canEdit && (
                            <DropdownMenuItem asChild>
                              <Link href={`/governance/controls/${control.id}/edit`}>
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
