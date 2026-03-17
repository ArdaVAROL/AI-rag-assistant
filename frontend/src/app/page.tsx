"use client";

import { useEffect, useState } from "react";

import { getCollections, getDocuments, getRetrievalLogs, getThreads } from "@/lib/api";

type DashboardStats = {
  collections: number;
  documents: number;
  threads: number;
  retrievalLogs: number;
};

export default function HomePage() {
  const [stats, setStats] = useState<DashboardStats>({
    collections: 0,
    documents: 0,
    threads: 0,
    retrievalLogs: 0,
  });
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [collections, documents, threads, retrievalLogs] = await Promise.all([
          getCollections(),
          getDocuments(),
          getThreads(),
          getRetrievalLogs(),
        ]);
        setStats({
          collections: collections.length,
          documents: documents.length,
          threads: threads.length,
          retrievalLogs: retrievalLogs.length,
        });
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Failed to load dashboard.");
      }
    }

    void loadDashboard();
  }, []);

  return (
    <div className="page-shell">
      <section className="hero">
        <div className="hero-grid">
          <div className="stack">
            <span className="eyebrow">Dashboard</span>
            <div className="section-header">
              <div>
                <h1>Minimal workspace for local RAG experiments</h1>
                <p>
                  Create collections, upload text documents, and chat against local context with
                  Ollama-backed answers.
                </p>
              </div>
            </div>
            <div className="row">
              <a className="button" href="/collections">
                Manage collections
              </a>
              <a className="button-secondary" href="/documents">
                Upload documents
              </a>
              <a className="button-secondary" href="/chat">
                Open chat
              </a>
            </div>
            {error ? <div className="alert">{error}</div> : null}
          </div>
          <div className="stack">
            <div className="card">
              <h3>Workflow</h3>
              <p>1. Create a collection.</p>
              <p>2. Upload a UTF-8 text document.</p>
              <p>3. Open a thread and ask a question.</p>
              <p>4. Inspect retrieval logs and cited chunks.</p>
            </div>
          </div>
        </div>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <span>Collections</span>
          <strong>{stats.collections}</strong>
        </div>
        <div className="stat-card">
          <span>Documents</span>
          <strong>{stats.documents}</strong>
        </div>
        <div className="stat-card">
          <span>Threads / Logs</span>
          <strong>
            {stats.threads} / {stats.retrievalLogs}
          </strong>
        </div>
      </section>
    </div>
  );
}
