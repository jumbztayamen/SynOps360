'use client';

import * as React from 'react';
import {
  AlertTriangle,
  GitBranch,
  Shield,
  Activity,
  TrendingUp,
  TrendingDown,
  Clock,
} from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useAuth } from '@/components/providers';
import { api } from '@/lib/api';
import { cn, formatRelativeTime, getSeverityColor, getStatusColor } from '@/lib/utils';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

// Dashboard data types
interface DashboardKPIs {
  open_incidents: number;
  open_incidents_change: number;
  pending_changes: number;
  pending_changes_change: number;
  control_effectiveness: number;
  control_effectiveness_change: number;
  mttr_hours: number;
  mttr_change: number;
}

interface RecentIncident {
  id: string;
  identifier: string;
  title: string;
  severity: string;
  status: string;
  created_at: string;
}

interface RecentChange {
  id: string;
  identifier: string;
  title: string;
  risk_level: string;
  status: string;
  scheduled_start: string;
}

interface DashboardData {
  kpis: DashboardKPIs;
  recent_incidents: RecentIncident[];
  recent_changes: RecentChange[];
  incidents_by_severity: Array<{ severity: string; count: number }>;
  changes_by_status: Array<{ status: string; count: number }>;
}

// KPI Card Component
function KPICard({
  title,
  value,
  change,
  icon: Icon,
  format = 'number',
}: {
  title: string;
  value: number;
  change: number;
  icon: React.ComponentType<{ className?: string }>;
  format?: 'number' | 'percentage' | 'hours';
}) {
  const isPositiveGood = title.includes('Effectiveness');
  const isChangePositive = change > 0;
  const isGood = isPositiveGood ? isChangePositive : !isChangePositive;

  const formatValue = () => {
    switch (format) {
      case 'percentage':
        return `${value.toFixed(1)}%`;
      case 'hours':
        return `${value.toFixed(1)}h`;
      default:
        return value.toString();
    }
  };

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold">{formatValue()}</div>
        <p className={cn('text-xs', isGood ? 'text-green-600' : 'text-red-600')}>
          <span className="inline-flex items-center">
            {isChangePositive ? (
              <TrendingUp className="mr-1 h-3 w-3" />
            ) : (
              <TrendingDown className="mr-1 h-3 w-3" />
            )}
            {change > 0 ? '+' : ''}
            {change.toFixed(1)}% from last period
          </span>
        </p>
      </CardContent>
    </Card>
  );
}

// Chart colors
const SEVERITY_COLORS: Record<string, string> = {
  CRITICAL: '#dc2626',
  HIGH: '#f97316',
  MEDIUM: '#eab308',
  LOW: '#22c55e',
};

const STATUS_COLORS: Record<string, string> = {
  DRAFT: '#6b7280',
  SUBMITTED: '#3b82f6',
  APPROVED: '#22c55e',
  SCHEDULED: '#a855f7',
  IN_PROGRESS: '#f97316',
  COMPLETED: '#22c55e',
  REJECTED: '#dc2626',
};

export default function DashboardPage() {
  const { user } = useAuth();

  const { data, isLoading } = useQuery<DashboardData>({
    queryKey: ['dashboard'],
    queryFn: () => api.get('/dashboard/'),
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground">
            Welcome back, {user?.display_name}
          </p>
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <Card key={i}>
              <CardHeader className="space-y-0 pb-2">
                <div className="h-4 w-24 animate-pulse rounded bg-muted" />
              </CardHeader>
              <CardContent>
                <div className="h-8 w-16 animate-pulse rounded bg-muted" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  const kpis = data?.kpis || {
    open_incidents: 0,
    open_incidents_change: 0,
    pending_changes: 0,
    pending_changes_change: 0,
    control_effectiveness: 0,
    control_effectiveness_change: 0,
    mttr_hours: 0,
    mttr_change: 0,
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground">
          Welcome back, {user?.display_name}. Here&apos;s your operations overview.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <KPICard
          title="Open Incidents"
          value={kpis.open_incidents}
          change={kpis.open_incidents_change}
          icon={AlertTriangle}
        />
        <KPICard
          title="Pending Changes"
          value={kpis.pending_changes}
          change={kpis.pending_changes_change}
          icon={GitBranch}
        />
        <KPICard
          title="Control Effectiveness"
          value={kpis.control_effectiveness}
          change={kpis.control_effectiveness_change}
          icon={Shield}
          format="percentage"
        />
        <KPICard
          title="Mean Time to Resolve"
          value={kpis.mttr_hours}
          change={kpis.mttr_change}
          icon={Clock}
          format="hours"
        />
      </div>

      {/* Charts Row */}
      <div className="grid gap-4 md:grid-cols-2">
        {/* Incidents by Severity */}
        <Card>
          <CardHeader>
            <CardTitle>Incidents by Severity</CardTitle>
            <CardDescription>Distribution of open incidents</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data?.incidents_by_severity || []}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={2}
                    dataKey="count"
                    nameKey="severity"
                    label={({ severity, count }) => `${severity}: ${count}`}
                  >
                    {(data?.incidents_by_severity || []).map((entry, index) => (
                      <Cell
                        key={`cell-${index}`}
                        fill={SEVERITY_COLORS[entry.severity] || '#6b7280'}
                      />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        {/* Changes by Status */}
        <Card>
          <CardHeader>
            <CardTitle>Changes by Status</CardTitle>
            <CardDescription>Current change request pipeline</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data?.changes_by_status || []}>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis dataKey="status" className="text-xs" />
                  <YAxis className="text-xs" />
                  <Tooltip />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                    {(data?.changes_by_status || []).map((entry, index) => (
                      <Cell
                        key={`cell-${index}`}
                        fill={STATUS_COLORS[entry.status] || '#6b7280'}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Items Row */}
      <div className="grid gap-4 md:grid-cols-2">
        {/* Recent Incidents */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5" />
              Recent Incidents
            </CardTitle>
            <CardDescription>Latest incident activity</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {(data?.recent_incidents || []).slice(0, 5).map((incident) => (
                <div
                  key={incident.id}
                  className="flex items-center justify-between rounded-lg border p-3"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-sm text-muted-foreground">
                        {incident.identifier}
                      </span>
                      <Badge className={getSeverityColor(incident.severity)}>
                        {incident.severity}
                      </Badge>
                    </div>
                    <p className="text-sm font-medium">{incident.title}</p>
                  </div>
                  <div className="text-right">
                    <Badge variant="outline" className={getStatusColor(incident.status)}>
                      {incident.status}
                    </Badge>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {formatRelativeTime(incident.created_at)}
                    </p>
                  </div>
                </div>
              ))}
              {(!data?.recent_incidents || data.recent_incidents.length === 0) && (
                <p className="text-center text-sm text-muted-foreground">
                  No recent incidents
                </p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Recent Changes */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <GitBranch className="h-5 w-5" />
              Recent Changes
            </CardTitle>
            <CardDescription>Latest change requests</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {(data?.recent_changes || []).slice(0, 5).map((change) => (
                <div
                  key={change.id}
                  className="flex items-center justify-between rounded-lg border p-3"
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-sm text-muted-foreground">
                        {change.identifier}
                      </span>
                      <Badge className={getSeverityColor(change.risk_level)}>
                        {change.risk_level}
                      </Badge>
                    </div>
                    <p className="text-sm font-medium">{change.title}</p>
                  </div>
                  <div className="text-right">
                    <Badge variant="outline" className={getStatusColor(change.status)}>
                      {change.status}
                    </Badge>
                    {change.scheduled_start && (
                      <p className="mt-1 text-xs text-muted-foreground">
                        Scheduled: {formatRelativeTime(change.scheduled_start)}
                      </p>
                    )}
                  </div>
                </div>
              ))}
              {(!data?.recent_changes || data.recent_changes.length === 0) && (
                <p className="text-center text-sm text-muted-foreground">
                  No recent changes
                </p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* System Health */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Activity className="h-5 w-5" />
            System Health
          </CardTitle>
          <CardDescription>Current platform status</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-4">
            {[
              { name: 'API Gateway', status: 'operational' },
              { name: 'Database', status: 'operational' },
              { name: 'Authentication', status: 'operational' },
              { name: 'Background Jobs', status: 'operational' },
            ].map((service) => (
              <div
                key={service.name}
                className="flex items-center gap-3 rounded-lg border p-3"
              >
                <div
                  className={cn(
                    'h-3 w-3 rounded-full',
                    service.status === 'operational' ? 'bg-green-500' : 'bg-red-500'
                  )}
                />
                <div>
                  <p className="text-sm font-medium">{service.name}</p>
                  <p className="text-xs capitalize text-muted-foreground">
                    {service.status}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
