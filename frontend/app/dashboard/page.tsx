"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Flame, Clock, CheckCircle2, Upload, AlertTriangle } from "lucide-react";
import { api, Stats } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

const CARDS: {
  key: keyof Stats;
  label: string;
  icon: typeof Flame;
  tone: string;
}[] = [
  { key: "total_topics", label: "Total Topics", icon: Flame, tone: "text-orange-500" },
  { key: "pending_videos", label: "Pending Videos", icon: Clock, tone: "text-yellow-500" },
  { key: "generated_videos", label: "Generated Videos", icon: CheckCircle2, tone: "text-blue-500" },
  { key: "published_videos", label: "Published Videos", icon: Upload, tone: "text-green-500" },
  { key: "failed_jobs", label: "Failed Jobs", icon: AlertTriangle, tone: "text-red-500" },
];

export default function DashboardPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.stats().then(setStats).catch((e) => setError(e.message));
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-sm text-muted-foreground">
            Overview of your 60-Second Tech Deep-Dives pipeline
          </p>
        </div>
        <div className="flex gap-2">
          <Link href="/topics">
            <Button>Discover Topics</Button>
          </Link>
        </div>
      </div>

      {error && (
        <p className="rounded-md bg-red-500/10 px-3 py-2 text-sm text-red-500">{error}</p>
      )}

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        {CARDS.map((c) => {
          const Icon = c.icon;
          return (
            <Card key={c.key}>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  {c.label}
                </CardTitle>
                <Icon className={`h-4 w-4 ${c.tone}`} />
              </CardHeader>
              <CardContent>
                <div className="text-3xl font-bold">
                  {stats ? stats[c.key] : "—"}
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Quick start</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-muted-foreground">
          <p>1. Go to <Link className="text-primary underline" href="/topics">Topics</Link> and click "Discover Trending Topics".</p>
          <p>2. Queue a topic, then generate its script, media, and render the video.</p>
          <p>3. Preview it in <Link className="text-primary underline" href="/videos">Videos</Link> and upload to YouTube as unlisted.</p>
        </CardContent>
      </Card>
    </div>
  );
}
