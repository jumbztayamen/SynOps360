'use client';

import * as React from 'react';
import Link from 'next/link';
import { useQuery } from '@tanstack/react-query';
import {
  FileCheck,
  Plus,
  Search,
  Filter,
  MoreHorizontal,
  Eye,
  Download,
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
import { formatDate, truncate } from '@/lib/utils';

interface Evidence {
  id: string;
  identifier: string;
  title: string;
  description: string;
  evidence_type: string;
  file_path: string | null;
  external_url: string | null;
  control_id: string;
  control_name: string;
  collected_by_id: string;
  collected_by_name: string;
  collected_at: string;
  valid_from: string;
  valid_until: string | null;
  created_at: string;
}

interface PaginatedResponse {
  items: Evidence[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

const TYPE_OPTIONS = ['ALL', 'SCREENSHOT', 'DOCUMENT', 'LOG', 'REPORT', 'CONFIGURATION', 'OTHER'];

export default function EvidencePage() {
  const { user } = useAuth();
  const [search, setSearch] = React.useState('');
  const [evidenceType, setEvidenceType] = React.useState('ALL');
  const [page, setPage] = React.useState(1);

  const canCreate = hasPermission(user, 'evidence:create');

  const { data, isLoading } = useQuery<PaginatedResponse>({
    queryKey: ['evidence', { search, evidenceType, page }],
    queryFn: () =>
      api.get(
        `/governance/evidence${buildQueryParams({
          search: search || undefined,
          evidence_type: evidenceType !== 'ALL' ? evidenceType : undefined,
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
            <FileCheck className="h-8 w-8" />
            Evidence Log
          </h1>
          <p className="text-muted-foreground">
            Manage compliance evidence and artifacts
          </p>
        </div>
        {canCreate && (
          <Button asChild>
            <Link href="/governance/evidence/new">
              <Plus className="mr-2 h-4 w-4" />
              Upload Evidence
            </Link>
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
                  placeholder="Search evidence..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <Select value={evidenceType} onValueChange={setEvidenceType}>
              <SelectTrigger className="w-[180px]">
                <SelectValue placeholder="Type" />
              </SelectTrigger>
              <SelectContent>
                {TYPE_OPTIONS.map((opt) => (
                  <SelectItem key={opt} value={opt}>
                    {opt === 'ALL' ? 'All Types' : opt}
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
                <TableHead>Title</TableHead>
                <TableHead className="w-[120px]">Type</TableHead>
                <TableHead className="w-[150px]">Control</TableHead>
                <TableHead className="w-[120px]">Collected</TableHead>
                <TableHead className="w-[120px]">Valid Until</TableHead>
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
                    <TableCell><div className="h-4 w-24 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell><div className="h-4 w-20 animate-pulse rounded bg-muted" /></TableCell>
                    <TableCell></TableCell>
                  </TableRow>
                ))
              ) : data?.items.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="h-24 text-center">
                    No evidence found.
                  </TableCell>
                </TableRow>
              ) : (
                data?.items.map((evidence) => (
                  <TableRow key={evidence.id}>
                    <TableCell className="font-mono text-sm">
                      {evidence.identifier}
                    </TableCell>
                    <TableCell>
                      <div>
                        <p className="font-medium">{truncate(evidence.title, 40)}</p>
                        <p className="text-sm text-muted-foreground">
                          by {evidence.collected_by_name}
                        </p>
                      </div>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline">{evidence.evidence_type}</Badge>
                    </TableCell>
                    <TableCell className="text-sm">
                      {truncate(evidence.control_name, 20)}
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatDate(evidence.collected_at)}
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {evidence.valid_until ? formatDate(evidence.valid_until) : 'No expiry'}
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
                            <Link href={`/governance/evidence/${evidence.id}`}>
                              <Eye className="mr-2 h-4 w-4" />
                              View
                            </Link>
                          </DropdownMenuItem>
                          {(evidence.file_path || evidence.external_url) && (
                            <DropdownMenuItem>
                              <Download className="mr-2 h-4 w-4" />
                              Download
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
