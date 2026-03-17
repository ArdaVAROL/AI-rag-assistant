"use client";

import { ChangeEvent, FormEvent, useEffect, useState } from "react";

import { getCollections, getDocument, getDocuments, uploadDocument } from "@/lib/api";
import type { Collection, DocumentDetail, DocumentSummary } from "@/lib/types";

export default function DocumentsPage() {
  const [collections, setCollections] = useState<Collection[]>([]);
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [selectedDocument, setSelectedDocument] = useState<DocumentDetail | null>(null);
  const [collectionId, setCollectionId] = useState("");
  const [title, setTitle] = useState("");
  const [sourceUri, setSourceUri] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function loadBaseData() {
    try {
      const [collectionItems, documentItems] = await Promise.all([getCollections(), getDocuments()]);
      setCollections(collectionItems);
      setDocuments(documentItems);
      if (!collectionId && collectionItems.length > 0) {
        setCollectionId(String(collectionItems[0].id));
      }
      setError("");
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Failed to load documents.");
    }
  }

  async function handleDocumentSelect(documentId: number) {
    try {
      setSelectedDocument(await getDocument(documentId));
      setError("");
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Failed to load document detail.");
    }
  }

  useEffect(() => {
    void loadBaseData();
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || !collectionId) {
      setError("Choose a collection and a text file first.");
      return;
    }

    setSaving(true);
    setError("");

    try {
      const createdDocument = await uploadDocument({
        collectionId: Number(collectionId),
        title,
        sourceUri: sourceUri || undefined,
        file,
      });
      setTitle("");
      setSourceUri("");
      setFile(null);
      await loadBaseData();
      setSelectedDocument(createdDocument);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Failed to upload document.");
    } finally {
      setSaving(false);
    }
  }

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const nextFile = event.target.files?.[0] ?? null;
    setFile(nextFile);
    if (nextFile && !title) {
      setTitle(nextFile.name.replace(/\.[^.]+$/, ""));
    }
  }

  return (
    <div className="content-grid">
      <section className="card">
        <div className="section-header">
          <div>
            <h1>Documents</h1>
            <p>Upload UTF-8 text content and store retrieval-ready chunks.</p>
          </div>
        </div>
        <form className="stack" onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="document-collection">Collection</label>
            <select
              id="document-collection"
              value={collectionId}
              onChange={(event) => setCollectionId(event.target.value)}
              required
            >
              <option value="">Select a collection</option>
              {collections.map((collection) => (
                <option key={collection.id} value={collection.id}>
                  {collection.name}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="document-title">Title</label>
            <input
              id="document-title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Quarterly summary"
              required
            />
          </div>
          <div className="field">
            <label htmlFor="document-source">Source URI</label>
            <input
              id="document-source"
              value={sourceUri}
              onChange={(event) => setSourceUri(event.target.value)}
              placeholder="Optional reference URL"
            />
          </div>
          <div className="field">
            <label htmlFor="document-file">Text file</label>
            <input
              id="document-file"
              type="file"
              accept=".txt,.md,.csv,.json,.html,.xml,text/plain"
              onChange={handleFileChange}
              required
            />
            <span className="field-hint">
              Text-focused MVP: `.txt`, `.md`, `.csv`, `.json`, `.html`, `.xml`.
            </span>
          </div>
          {error ? <div className="alert">{error}</div> : null}
          <button className="button" type="submit" disabled={saving}>
            {saving ? "Uploading..." : "Upload document"}
          </button>
        </form>
      </section>

      <section className="detail-panel">
        <div className="section-header">
          <div>
            <h2>Stored documents</h2>
            <p>{documents.length} total</p>
          </div>
        </div>
        <div className="list">
          {documents.map((document) => (
            <div
              className={
                selectedDocument?.id === document.id ? "list-item active" : "list-item"
              }
              key={document.id}
            >
              <button type="button" onClick={() => void handleDocumentSelect(document.id)}>
                <div className="section-header">
                  <div>
                    <h3>{document.title}</h3>
                    <p>{document.file_name || "Uploaded text file"}</p>
                  </div>
                  <span className="status-pill">{document.status}</span>
                </div>
                <div className="message-meta">
                  <span>{document.chunk_count} chunks</span>
                  <span>Collection {document.collection_id}</span>
                </div>
              </button>
            </div>
          ))}
          {documents.length === 0 ? (
            <div className="empty-state">No documents uploaded yet.</div>
          ) : null}
        </div>

        <div className="stack" style={{ marginTop: 20 }}>
          <div className="section-header">
            <div>
              <h2>Document detail</h2>
              <p>Select a document to inspect stored chunks.</p>
            </div>
          </div>
          {selectedDocument ? (
            <div className="stack">
              <div className="card">
                <h3>{selectedDocument.title}</h3>
                <p>{selectedDocument.source_uri || "No source URI."}</p>
                <div className="message-meta">
                  <span>{selectedDocument.chunk_count} chunks</span>
                  <span>{new Date(selectedDocument.created_at).toLocaleString()}</span>
                </div>
              </div>
              <div className="list">
                {selectedDocument.chunks.map((chunk) => (
                  <div className="chunk-card" key={chunk.id}>
                    <div className="message-meta">
                      <span>Chunk #{chunk.chunk_index}</span>
                      <span>{chunk.token_count ?? 0} words</span>
                    </div>
                    <pre>{chunk.content}</pre>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="empty-state">Choose a document to view its stored chunks.</div>
          )}
        </div>
      </section>
    </div>
  );
}
