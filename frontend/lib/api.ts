// Simple typed fetch wrapper around the FastAPI backend.
// Backend URL is read from NEXT_PUBLIC_API_URL (see frontend/.env.local.example).

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("access_token");
}

export function setToken(token: string) {
  localStorage.setItem("access_token", token);
}

export function clearToken() {
  localStorage.removeItem("access_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string> | undefined),
  };
  if (!(options.body instanceof URLSearchParams)) {
    headers["Content-Type"] = "application/json";
  }
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });

  if (res.status === 401) {
    clearToken();
    if (typeof window !== "undefined") window.location.href = "/login";
    throw new Error("Unauthorized");
  }

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = await res.json();
      detail = data.detail || JSON.stringify(data);
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }

  if (res.status === 204) return undefined as unknown as T;
  return res.json();
}

export const api = {
  login: (username: string, password: string) => {
    const body = new URLSearchParams({ username, password });
    return request<{ access_token: string; token_type: string }>("/api/auth/login", {
      method: "POST",
      body,
    });
  },
  stats: () => request<Stats>("/api/stats"),

  topics: () => request<Topic[]>("/api/topics"),
  discoverTopics: () => request<Topic[]>("/api/topics/discover", { method: "POST" }),
  queueTopic: (id: string) => request<Topic>(`/api/topics/${id}/queue`, { method: "POST" }),
  ignoreTopic: (id: string) => request<Topic>(`/api/topics/${id}/ignore`, { method: "POST" }),
  deleteTopic: (id: string) => request<void>(`/api/topics/${id}`, { method: "DELETE" }),

  createVideoFromTopic: (topicId: string) =>
    request<Video>(`/api/videos/from-topic/${topicId}`, { method: "POST" }),
  videos: () => request<Video[]>("/api/videos"),
  video: (id: string) => request<VideoDetail>(`/api/videos/${id}`),
  generateScript: (id: string) => request<Video>(`/api/videos/${id}/generate`, { method: "POST" }),
  generateMedia: (id: string) => request<Video>(`/api/videos/${id}/media`, { method: "POST" }),
  renderVideo: (id: string) => request<Video>(`/api/videos/${id}/render`, { method: "POST" }),
  uploadVideo: (id: string) => request<Video>(`/api/videos/${id}/upload`, { method: "POST" }),
  deleteVideo: (id: string) => request<void>(`/api/videos/${id}`, { method: "DELETE" }),

  youtubeStatus: () => request<{ authenticated: boolean }>("/api/youtube/status"),
  youtubeAuthorize: () => request<{ authorization_url: string }>("/api/youtube/authorize"),

  previewUrl: (id: string) => {
    const token = getToken();
    return `${API_URL}/api/videos/${id}/preview${token ? `?token=${token}` : ""}`;
  },
};

// ---- Types ----
export interface Stats {
  total_topics: number;
  pending_videos: number;
  generated_videos: number;
  published_videos: number;
  failed_jobs: number;
}

export interface Topic {
  id: string;
  title: string;
  why_trending: string;
  trend_score: number;
  visual_potential: number;
  shorts_potential: number;
  source: string;
  status: string;
}

export interface Video {
  id: string;
  topic_id: string | null;
  title: string;
  script: string;
  description: string;
  tags: string;
  status: string;
  stage_status_json: string;
  failure_reason: string;
  video_path: string;
  youtube_url: string;
  created_at: string;
}

export interface Scene {
  id: string;
  order_index: number;
  start_sec: number;
  end_sec: number;
  narration: string;
  visual_query: string;
  caption: string;
  image_path: string;
}

export interface VideoDetail extends Video {
  scenes: Scene[];
  sources_json: string;
}
