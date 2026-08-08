"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles, TrendingUp, Eye, Wand2, XCircle, PlusCircle } from "lucide-react";
import { api, Topic } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Badge, statusTone } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function TopicsPage() {
  const [topics, setTopics] = useState<Topic[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const router = useRouter();

  async function load() {
    try {
      const data = await api.topics();
      setTopics(data.filter((t) => t.status !== "IGNORED"));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load topics");
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function discover() {
    setLoading(true);
    setError(null);
    try {
      await api.discoverTopics();
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Discovery failed");
    } finally {
      setLoading(false);
    }
  }

  async function queue(id: string) {
    setBusyId(id);
    try {
      await api.queueTopic(id);
      await load();
    } finally {
      setBusyId(null);
    }
  }

  async function ignore(id: string) {
    setBusyId(id);
    try {
      await api.ignoreTopic(id);
      await load();
    } finally {
      setBusyId(null);
    }
  }

  async function generateNow(id: string) {
    setBusyId(id);
    try {
      const video = await api.createVideoFromTopic(id);
      router.push(`/videos/${video.id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to create video");
      setBusyId(null);
    }
  }

  const top10 = [...topics]
    .sort((a, b) => b.trend_score - a.trend_score)
    .slice(0, 10);

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold">Trending Topics</h1>
          <p className="text-sm text-muted-foreground">
            AI-suggested technology topics for your next 60-second Short
          </p>
        </div>
        <Button onClick={discover} disabled={loading}>
          <Sparkles className="h-4 w-4" />
          {loading ? "Discovering..." : "Discover Trending Topics"}
        </Button>
      </div>

      {error && (
        <p className="rounded-md bg-red-500/10 px-3 py-2 text-sm text-red-500">{error}</p>
      )}

      {top10.length === 0 && !loading && (
        <Card>
          <CardContent className="py-10 text-center text-sm text-muted-foreground">
            No topics yet. Click "Discover Trending Topics" to get started.
          </CardContent>
        </Card>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        {top10.map((t) => (
          <Card key={t.id} className="flex flex-col">
            <CardHeader>
              <div className="flex items-start justify-between gap-2">
                <CardTitle className="leading-snug">{t.title}</CardTitle>
                <Badge tone={statusTone(t.status)}>{t.status}</Badge>
              </div>
            </CardHeader>
            <CardContent className="flex-1 space-y-3">
              <p className="text-sm text-muted-foreground">{t.why_trending}</p>
              <div className="grid grid-cols-3 gap-2 text-center text-xs">
                <div className="rounded-md bg-muted p-2">
                  <div className="flex items-center justify-center gap-1 text-muted-foreground">
                    <TrendingUp className="h-3 w-3" /> Trend
                  </div>
                  <div className="font-semibold">{Math.round(t.trend_score)}</div>
                </div>
                <div className="rounded-md bg-muted p-2">
                  <div className="flex items-center justify-center gap-1 text-muted-foreground">
                    <Eye className="h-3 w-3" /> Visual
                  </div>
                  <div className="font-semibold">{Math.round(t.visual_potential)}</div>
                </div>
                <div className="rounded-md bg-muted p-2">
                  <div className="flex items-center justify-center gap-1 text-muted-foreground">
                    <Wand2 className="h-3 w-3" /> Shorts
                  </div>
                  <div className="font-semibold">{Math.round(t.shorts_potential)}</div>
                </div>
              </div>
              <p className="text-xs text-muted-foreground">Source: {t.source}</p>
            </CardContent>
            <CardFooter className="flex-wrap">
              <Button size="sm" onClick={() => generateNow(t.id)} disabled={busyId === t.id}>
                <PlusCircle className="h-4 w-4" /> Generate
              </Button>
              <Button size="sm" variant="outline" onClick={() => queue(t.id)} disabled={busyId === t.id}>
                Queue
              </Button>
              <Button size="sm" variant="ghost" onClick={() => ignore(t.id)} disabled={busyId === t.id}>
                <XCircle className="h-4 w-4" /> Ignore
              </Button>
            </CardFooter>
          </Card>
        ))}
      </div>
    </div>
  );
}
