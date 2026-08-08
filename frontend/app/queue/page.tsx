"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { PlayCircle, Trash2 } from "lucide-react";
import { api, Topic } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function QueuePage() {
  const [topics, setTopics] = useState<Topic[]>([]);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();

  async function load() {
    try {
      const data = await api.topics();
      setTopics(data.filter((t) => t.status === "QUEUED"));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load queue");
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function remove(id: string) {
    setBusyId(id);
    try {
      await api.deleteTopic(id);
      await load();
    } finally {
      setBusyId(null);
    }
  }

  async function generate(id: string) {
    setBusyId(id);
    try {
      const video = await api.createVideoFromTopic(id);
      router.push(`/videos/${video.id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to create video");
      setBusyId(null);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Queue</h1>
        <p className="text-sm text-muted-foreground">Topics queued up for video generation</p>
      </div>

      {error && (
        <p className="rounded-md bg-red-500/10 px-3 py-2 text-sm text-red-500">{error}</p>
      )}

      {topics.length === 0 && (
        <Card>
          <CardContent className="py-10 text-center text-sm text-muted-foreground">
            Nothing queued yet. Queue a topic from the Topics page.
          </CardContent>
        </Card>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        {topics.map((t) => (
          <Card key={t.id}>
            <CardHeader>
              <CardTitle>{t.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">{t.why_trending}</p>
            </CardContent>
            <CardFooter>
              <Button size="sm" onClick={() => generate(t.id)} disabled={busyId === t.id}>
                <PlayCircle className="h-4 w-4" /> Generate
              </Button>
              <Button size="sm" variant="ghost" onClick={() => remove(t.id)} disabled={busyId === t.id}>
                <Trash2 className="h-4 w-4" /> Remove
              </Button>
            </CardFooter>
          </Card>
        ))}
      </div>
    </div>
  );
}
