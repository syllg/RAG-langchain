"use client";

import { useEffect, useState } from "react";
import { api, HealthResponse } from "@/lib/api";
import AppShell from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Activity, Database, Server, FileText, Layers, AlertTriangle, Scissors, MessageSquare } from "lucide-react";

interface IngestionStatus {
  total: number;
  by_status: Record<string, number>;
}

interface DocList {
  documents: { chunk_count: number }[];
}

export default function DashboardPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [ingestion, setIngestion] = useState<IngestionStatus | null>(null);
  const [totalChunks, setTotalChunks] = useState(0);

  useEffect(() => {
    api.get("/monitoring/health").then((r) => setHealth(r.data));
    api.get("/monitoring/ingestion-status").then((r) => {
      setIngestion(r.data);
    });
    api.get("/documents").then((r: { data: DocList }) => {
      const chunks = r.data.documents?.reduce((s, d) => s + (d.chunk_count || 0), 0) || 0;
      setTotalChunks(chunks);
    });
  }, []);

  const stats = [
    {
      label: "Total Documents",
      value: ingestion?.total ?? 0,
      icon: FileText,
      color: "text-blue-500",
      bg: "bg-blue-500/10",
    },
    {
      label: "Indexed",
      value: ingestion?.by_status?.indexed ?? 0,
      icon: Layers,
      color: "text-emerald-500",
      bg: "bg-emerald-500/10",
    },
    {
      label: "Failed",
      value: ingestion?.by_status?.failed ?? 0,
      icon: AlertTriangle,
      color: "text-red-500",
      bg: "bg-red-500/10",
    },
    {
      label: "Total Chunks",
      value: totalChunks,
      icon: Database,
      color: "text-violet-500",
      bg: "bg-violet-500/10",
    },
  ];

  const deps = health?.dependencies ?? {};

  return (
    <AppShell>
      <div className="space-y-6 max-w-6xl mx-auto">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {stats.map((stat) => {
            const Icon = stat.icon;
            return (
              <Card key={stat.label}>
                <CardContent className="p-5">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-muted-foreground">{stat.label}</p>
                      <p className="text-3xl font-bold mt-1">{stat.value}</p>
                    </div>
                    <div className={`w-10 h-10 rounded-lg ${stat.bg} flex items-center justify-center`}>
                      <Icon className={`w-5 h-5 ${stat.color}`} />
                    </div>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {/* Health */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="w-5 h-5 text-primary" />
              System Health
            </CardTitle>
            <CardDescription>Dependency status</CardDescription>
          </CardHeader>
          <CardContent>
            {health ? (
              <div className="flex flex-wrap gap-3">
                <Badge variant={health.status === "ok" ? "default" : "destructive"}>
                  {health.status === "ok" ? "Healthy" : "Degraded"}
                </Badge>
                {Object.entries(deps).map(([name, status]) => (
                  <Badge
                    key={name}
                    variant="outline"
                    className={
                      status === "ok"
                        ? "border-emerald-500/30 text-emerald-600 bg-emerald-500/10"
                        : "border-red-500/30 text-red-600 bg-red-500/10"
                    }
                  >
                    <Server className="w-3 h-3 mr-1" />
                    {name}: {status}
                  </Badge>
                ))}
              </div>
            ) : (
              <div className="h-8 bg-muted rounded animate-pulse w-48" />
            )}
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
            <CardDescription>Common tasks</CardDescription>
          </CardHeader>
          <CardContent className="flex flex-wrap gap-3">
            <a href="/documents" className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:bg-primary/90 transition-colors">
              <FileText className="w-4 h-4" /> Upload Document
            </a>
            <a href="/chunk-preview" className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-muted transition-colors">
              <Scissors className="w-4 h-4" /> Preview Chunking
            </a>
            <a href="/chat" className="inline-flex items-center gap-2 px-4 py-2 rounded-lg border border-border text-sm font-medium hover:bg-muted transition-colors">
              <Activity className="w-4 h-4" /> Test Chat
            </a>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
