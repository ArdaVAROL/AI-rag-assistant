"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";

import {
  createThread,
  getDocument,
  getDocuments,
  getRetrievalLogs,
  getThread,
  getThreads,
  sendChatMessage,
} from "@/lib/api";
import type {
  ChatThread,
  DocumentChunk,
  DocumentDetail,
  RetrievalLog,
  RetrievalSnapshot,
} from "@/lib/types";

function parseSnapshot(snapshot: string | null): RetrievalSnapshot {
  if (!snapshot) {
    return {};
  }

  try {
    return JSON.parse(snapshot) as RetrievalSnapshot;
  } catch {
    return {};
  }
}

export default function ChatPage() {
  const [threads, setThreads] = useState<ChatThread[]>([]);
  const [selectedThreadId, setSelectedThreadId] = useState<number | null>(null);
  const [logs, setLogs] = useState<RetrievalLog[]>([]);
  const [documentMap, setDocumentMap] = useState<Record<number, DocumentDetail>>({});
  const [threadTitle, setThreadTitle] = useState("");
  const [question, setQuestion] = useState("");
  const [error, setError] = useState("");
  const [sending, setSending] = useState(false);
  const [creatingThread, setCreatingThread] = useState(false);

  const selectedThread = useMemo(
    () => threads.find((thread) => thread.id === selectedThreadId) ?? null,
    [selectedThreadId, threads],
  );

  const threadLogs = useMemo(
    () => logs.filter((log) => log.thread_id === selectedThreadId),
    [logs, selectedThreadId],
  );

  const citedChunks = useMemo(() => {
    const chunkMap = new Map<number, DocumentChunk>();

    threadLogs.forEach((log) => {
      const snapshot = parseSnapshot(log.results_snapshot);
      const ids = snapshot.chunk_ids ?? [];
      ids.forEach((chunkId) => {
        Object.values(documentMap).forEach((document) => {
          const chunk = document.chunks.find((item) => item.id === chunkId);
          if (chunk) {
            chunkMap.set(chunk.id, chunk);
          }
        });
      });
    });

    return Array.from(chunkMap.values()).sort((left, right) => left.id - right.id);
  }, [documentMap, threadLogs]);

  async function loadThreads() {
    const threadItems = await getThreads();
    setThreads(threadItems);
    if (!selectedThreadId && threadItems.length > 0) {
      setSelectedThreadId(threadItems[0].id);
    }
  }

  async function loadThread(threadId: number) {
    const thread = await getThread(threadId);
    setThreads((currentThreads) => {
      const nextThreads = currentThreads.filter((item) => item.id !== thread.id);
      return [thread, ...nextThreads].sort((left, right) => right.id - left.id);
    });
  }

  async function loadLogsAndChunks(threadId: number) {
    const [logItems, documents] = await Promise.all([getRetrievalLogs(), getDocuments()]);
    const relevantLogs = logItems.filter((log) => log.thread_id === threadId);
    setLogs(logItems);

    const documentIds = new Set<number>();
    relevantLogs.forEach((log) => {
      const snapshot = parseSnapshot(log.results_snapshot);
      (snapshot.document_ids ?? []).forEach((documentId) => documentIds.add(documentId));
    });

    if (documentIds.size === 0) {
      setDocumentMap({});
      return;
    }

    const availableDocumentIds = new Set(documents.map((document) => document.id));
    const detailEntries = await Promise.all(
      Array.from(documentIds)
        .filter((documentId) => availableDocumentIds.has(documentId))
        .map(async (documentId) => [documentId, await getDocument(documentId)] as const),
    );

    setDocumentMap(Object.fromEntries(detailEntries));
  }

  useEffect(() => {
    async function loadInitialData() {
      try {
        await loadThreads();
        const logItems = await getRetrievalLogs();
        setLogs(logItems);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Failed to load chat.");
      }
    }

    void loadInitialData();
  }, []);

  useEffect(() => {
    if (!selectedThreadId) {
      return;
    }

    async function loadSelectedThread() {
      try {
        await Promise.all([loadThread(selectedThreadId), loadLogsAndChunks(selectedThreadId)]);
        setError("");
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Failed to load selected thread.");
      }
    }

    void loadSelectedThread();
  }, [selectedThreadId]);

  async function handleCreateThread(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setCreatingThread(true);
    setError("");

    try {
      const thread = await createThread({ title: threadTitle || undefined });
      setThreadTitle("");
      await loadThreads();
      setSelectedThreadId(thread.id);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Failed to create thread.");
    } finally {
      setCreatingThread(false);
    }
  }

  async function handleSendQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedThreadId) {
      setError("Create or select a thread first.");
      return;
    }

    setSending(true);
    setError("");

    try {
      await sendChatMessage({ threadId: selectedThreadId, content: question });
      setQuestion("");
      await Promise.all([loadThread(selectedThreadId), loadLogsAndChunks(selectedThreadId)]);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Failed to send message.");
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="chat-grid">
      <section className="thread-list">
        <div className="section-header">
          <div>
            <h1>Chat</h1>
            <p>Threads and local question answering.</p>
          </div>
        </div>

        <form className="stack" onSubmit={handleCreateThread}>
          <div className="field">
            <label htmlFor="thread-title">New thread</label>
            <input
              id="thread-title"
              value={threadTitle}
              onChange={(event) => setThreadTitle(event.target.value)}
              placeholder="Research notes"
            />
          </div>
          <button className="button" type="submit" disabled={creatingThread}>
            {creatingThread ? "Creating..." : "Create thread"}
          </button>
        </form>

        <div className="list" style={{ marginTop: 18 }}>
          {threads.map((thread) => (
            <div
              className={thread.id === selectedThreadId ? "thread-item active" : "thread-item"}
              key={thread.id}
            >
              <button type="button" onClick={() => setSelectedThreadId(thread.id)}>
                <div className="section-header">
                  <div>
                    <h3>{thread.title || `Thread #${thread.id}`}</h3>
                    <p>{thread.messages.length} messages</p>
                  </div>
                </div>
              </button>
            </div>
          ))}
          {threads.length === 0 ? <div className="empty-state">No threads yet.</div> : null}
        </div>
      </section>

      <section className="chat-column">
        <div className="section-header">
          <div>
            <h2>{selectedThread?.title || "Conversation"}</h2>
            <p>Ask a question and the backend will retrieve chunks before calling Ollama.</p>
          </div>
        </div>

        <form className="stack" onSubmit={handleSendQuestion}>
          <div className="field">
            <label htmlFor="chat-question">Question</label>
            <textarea
              id="chat-question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="What does the uploaded document say about onboarding?"
              required
            />
          </div>
          {error ? <div className="alert">{error}</div> : null}
          <button className="button" type="submit" disabled={sending || !selectedThreadId}>
            {sending ? "Asking model..." : "Submit question"}
          </button>
        </form>

        <div className="stack" style={{ marginTop: 18 }}>
          {selectedThread ? (
            selectedThread.messages.length > 0 ? (
              selectedThread.messages.map((message) => (
                <div
                  className={message.role === "assistant" ? "message-card assistant" : "message-card user"}
                  key={message.id}
                >
                  <div className="message-meta">
                    <span>{message.role}</span>
                    <span>{new Date(message.created_at).toLocaleString()}</span>
                  </div>
                  <div>{message.content}</div>
                </div>
              ))
            ) : (
              <div className="empty-state">No messages yet in this thread.</div>
            )
          ) : (
            <div className="empty-state">Select a thread to start chatting.</div>
          )}
        </div>
      </section>

      <section className="chat-column">
        <div className="section-header">
          <div>
            <h2>Retrieval trace</h2>
            <p>Logs and cited chunks for the selected thread.</p>
          </div>
        </div>

        <div className="stack">
          {threadLogs.length === 0 ? (
            <div className="empty-state">No retrieval logs yet for this thread.</div>
          ) : (
            threadLogs.map((log) => (
              <div className="log-card" key={log.id}>
                <div className="log-meta">
                  <span>{log.strategy}</span>
                  <span>top_k {log.top_k}</span>
                </div>
                <p>
                  <strong>Query:</strong> {log.query_text}
                </p>
                <pre>{log.results_snapshot || "No retrieval snapshot stored."}</pre>
              </div>
            ))
          )}
        </div>

        <div className="stack" style={{ marginTop: 18 }}>
          <div className="section-header">
            <div>
              <h2>Cited chunks</h2>
              <p>Rendered from the retrieval log snapshot when available.</p>
            </div>
          </div>
          {citedChunks.length === 0 ? (
            <div className="empty-state">No cited chunks available yet.</div>
          ) : (
            citedChunks.map((chunk) => (
              <div className="chunk-card" key={chunk.id}>
                <div className="message-meta">
                  <span>Chunk ID {chunk.id}</span>
                  <span>Document {chunk.document_id}</span>
                </div>
                <pre>{chunk.content}</pre>
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  );
}
