import type {
  ChatThread,
  Collection,
  DocumentDetail,
  DocumentSummary,
  RetrievalLog,
} from "@/lib/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    cache: "no-store",
  });

  if (!response.ok) {
    let message = "Request failed.";
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload.detail) {
        message = payload.detail;
      }
    } catch {
      message = response.statusText || message;
    }
    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getCollections(): Promise<Collection[]> {
  return request("/collections/");
}

export function createCollection(payload: {
  name: string;
  description?: string;
}): Promise<Collection> {
  return request("/collections/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function getDocuments(): Promise<DocumentSummary[]> {
  return request("/documents/");
}

export function getDocument(documentId: number): Promise<DocumentDetail> {
  return request(`/documents/${documentId}`);
}

export async function uploadDocument(payload: {
  collectionId: number;
  title: string;
  sourceUri?: string;
  file: File;
}): Promise<DocumentDetail> {
  const formData = new FormData();
  formData.append("collection_id", String(payload.collectionId));
  formData.append("title", payload.title);
  if (payload.sourceUri) {
    formData.append("source_uri", payload.sourceUri);
  }
  formData.append("file", payload.file);

  return request("/documents/upload", {
    method: "POST",
    body: formData,
  });
}

export function getThreads(): Promise<ChatThread[]> {
  return request("/chat/threads");
}

export function createThread(payload: { title?: string }): Promise<ChatThread> {
  return request("/chat/threads", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function getThread(threadId: number): Promise<ChatThread> {
  return request(`/chat/threads/${threadId}`);
}

export function sendChatMessage(payload: {
  threadId: number;
  content: string;
}): Promise<{ id: number; thread_id: number; role: string; content: string; created_at: string }> {
  return request(`/chat/threads/${payload.threadId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      role: "user",
      content: payload.content,
    }),
  });
}

export function getRetrievalLogs(): Promise<RetrievalLog[]> {
  return request("/retrieval-logs/");
}
