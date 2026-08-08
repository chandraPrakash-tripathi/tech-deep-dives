"use client";
import { useEffect, useState, useCallback } from "react";
import { useParams } from "next/navigation";
import {
  CheckCircle2,
  Circle,
  Loader2,
  XCircle,
  FileText,
  Image as ImageIcon,
  Film,
  Upload,
  ExternalLink,
} from "lucide-react";
import { api, VideoDetail } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge, statusTone } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

type StageInfo = { status: string; detail?: string };
type StageMap = Record<string, StageInfo>;

const STAGES: { key: string; label: string; icon: typeof FileText }[] = [
  { key: "script", label: "Script Generation", icon: FileText },
  { key: "media", label: "Image + Voice Generation", icon: ImageIcon },
  { key: "render", label: "Rendering", icon: Film },
  { key: "upload", label: "YouTube Upload", icon: Upload },
];

function StageIcon({ status }: { status?: string }) {
  if (status === "DONE") return <CheckCircle2 className="h-5 w-5 text-green-500" />;
  if (status === "FAILED") return <XCircle className="h-5 w-5 text-red-500" />;
  if (status === "RUNNING") return <Loader2 className="h-5 w-5 animate-spin text-yellow-500" />;
  return <Circle className="h-5 w-5 text-muted-foreground" />;
}

export default function VideoDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [video, setVideo] = useState<VideoDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const v = await api.video(id);
      setVideo(v);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load video");
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  const stages: StageMap = video ? JSON.parse(video.stage_status_json || "{}") : {};
  const sources: { source_title: string; source_url: string }[] = video
    ? JSON.parse(video.sources_json || "[]")
    : [];

  async function run(stage: string, fn: () => Promise<unknown>) {
    setRunning(stage);
    setError(null);
    try {
      await fn();
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : `${stage} failed`);
      await load();
    } finally {
      setRunning(null);
    }
  }

  if (!video) {
    return (
      <div className="space-y-4">
        {error ? (
          <p className="rounded-md bg-red-500/10 px-3 py-2 text-sm text-red-500">{error}</p>
        ) : (
          <p className="text-sm text-muted-foreground">Loading...</p>
        )}
      </div>
    );
  }

  const canGenerateScript = true;
  const canGenerateMedia = !!video.script;
  const canRender = stages.media?.status === "DONE";
  const canUpload = stages.render?.status === "DONE" && !!video.video_path;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-start">
        <div>
          <h1 className="text-2xl font-bold">{video.title || "Untitled video"}</h1>
          <div className="mt-1 flex items-center gap-2">
            <Badge tone={statusTone(video.status)}>{video.status}</Badge>
            {video.youtube_url && (
              <a
                href={video.youtube_url}
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1 text-sm text-primary underline"
              >
                View on YouTube <ExternalLink className="h-3 w-3" />
              </a>
            )}
          </div>
        </div>
      </div>

      {error && (
        <p className="rounded-md bg-red-500/10 px-3 py-2 text-sm text-red-500">{error}</p>
      )}
      {video.failure_reason && (
        <p className="rounded-md bg-red-500/10 px-3 py-2 text-sm text-red-500">
          {video.failure_reason}
        </p>
      )}

      {/* Pipeline stage tracker */}
      <Card>
        <CardHeader>
          <CardTitle>Pipeline</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {STAGES.map((s) => {
            const info = stages[s.key];
            const Icon = s.icon;
            return (
              <div key={s.key} className="flex items-center justify-between gap-3 border-b border-border pb-3 last:border-0 last:pb-0">
                <div className="flex items-center gap-3">
                  <StageIcon status={info?.status} />
                  <div>
                    <div className="flex items-center gap-2 text-sm font-medium">
                      <Icon className="h-4 w-4 text-muted-foreground" />
                      {s.label}
                    </div>
                    {info?.detail && (
                      <div className="text-xs text-muted-foreground">{info.detail}</div>
                    )}
                  </div>
                </div>
                <StageAction
                  stageKey={s.key}
                  running={running}
                  canGenerateScript={canGenerateScript}
                  canGenerateMedia={canGenerateMedia}
                  canRender={canRender}
                  canUpload={canUpload}
                  onRun={run}
                  videoId={video.id}
                />
              </div>
            );
          })}
        </CardContent>
      </Card>

      {/* Preview */}
      {video.video_path && (
        <Card>
          <CardHeader>
            <CardTitle>Preview</CardTitle>
          </CardHeader>
          <CardContent>
            <video
              controls
              className="mx-auto aspect-[9/16] max-h-[70vh] rounded-md bg-black"
              src={api.previewUrl(video.id)}
            />
          </CardContent>
        </Card>
      )}

      {/* Script */}
      {video.script && (
        <Card>
          <CardHeader>
            <CardTitle>Script</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="whitespace-pre-wrap text-sm leading-relaxed">{video.script}</p>
          </CardContent>
        </Card>
      )}

      {/* Scenes */}
      {video.scenes?.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Scene Plan ({video.scenes.length} scenes)</CardTitle>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4">
            {video.scenes
              .sort((a, b) => a.order_index - b.order_index)
              .map((sc) => (
                <div key={sc.id} className="rounded-md border border-border p-2 text-xs">
                  <div className="mb-1 font-mono text-muted-foreground">
                    {sc.start_sec.toFixed(0)}s–{sc.end_sec.toFixed(0)}s
                  </div>
                  <div className="font-medium">{sc.caption}</div>
                  <div className="mt-1 text-muted-foreground">🔍 {sc.visual_query}</div>
                </div>
              ))}
          </CardContent>
        </Card>
      )}

      {/* Sources */}
      {sources.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Sources</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {sources.map((s, i) => (
              <div key={i} className="text-sm">
                <a href={s.source_url} target="_blank" rel="noreferrer" className="text-primary underline">
                  {s.source_title}
                </a>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Metadata */}
      {video.description && (
        <Card>
          <CardHeader>
            <CardTitle>YouTube Metadata</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm">
            <p>{video.description}</p>
            <p className="text-muted-foreground">Tags: {video.tags}</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

function StageAction({
  stageKey,
  running,
  canGenerateScript,
  canGenerateMedia,
  canRender,
  canUpload,
  onRun,
  videoId,
}: {
  stageKey: string;
  running: string | null;
  canGenerateScript: boolean;
  canGenerateMedia: boolean;
  canRender: boolean;
  canUpload: boolean;
  onRun: (stage: string, fn: () => Promise<unknown>) => Promise<void>;
  videoId: string;
}) {
  const isRunning = running === stageKey;

  if (stageKey === "script") {
    return (
      <Button
        size="sm"
        disabled={!canGenerateScript || isRunning}
        onClick={() => onRun("script", () => api.generateScript(videoId))}
      >
        {isRunning ? "Generating..." : "Generate Script"}
      </Button>
    );
  }
  if (stageKey === "media") {
    return (
      <Button
        size="sm"
        disabled={!canGenerateMedia || isRunning}
        onClick={() => onRun("media", () => api.generateMedia(videoId))}
      >
        {isRunning ? "Generating..." : "Generate Media"}
      </Button>
    );
  }
  if (stageKey === "render") {
    return (
      <Button
        size="sm"
        disabled={!canRender || isRunning}
        onClick={() => onRun("render", () => api.renderVideo(videoId))}
      >
        {isRunning ? "Rendering..." : "Render Video"}
      </Button>
    );
  }
  if (stageKey === "upload") {
    return (
      <Button
        size="sm"
        disabled={!canUpload || isRunning}
        onClick={() => onRun("upload", () => api.uploadVideo(videoId))}
      >
        {isRunning ? "Uploading..." : "Upload (Unlisted)"}
      </Button>
    );
  }
  return null;
}
