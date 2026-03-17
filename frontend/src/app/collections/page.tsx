"use client";

import { FormEvent, useEffect, useState } from "react";

import { createCollection, getCollections } from "@/lib/api";
import type { Collection } from "@/lib/types";

export default function CollectionsPage() {
  const [collections, setCollections] = useState<Collection[]>([]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function loadCollections() {
    try {
      setCollections(await getCollections());
      setError("");
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Failed to load collections.");
    }
  }

  useEffect(() => {
    void loadCollections();
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError("");

    try {
      await createCollection({
        name,
        description: description || undefined,
      });
      setName("");
      setDescription("");
      await loadCollections();
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "Failed to create collection.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="content-grid">
      <section className="card">
        <div className="section-header">
          <div>
            <h1>Collections</h1>
            <p>Create named buckets for document groups.</p>
          </div>
        </div>
        <form className="stack" onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="collection-name">Collection name</label>
            <input
              id="collection-name"
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="Customer support docs"
              required
            />
          </div>
          <div className="field">
            <label htmlFor="collection-description">Description</label>
            <textarea
              id="collection-description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder="Short context for this collection"
            />
          </div>
          {error ? <div className="alert">{error}</div> : null}
          <button className="button" type="submit" disabled={saving}>
            {saving ? "Creating..." : "Create collection"}
          </button>
        </form>
      </section>

      <section className="detail-panel">
        <div className="section-header">
          <div>
            <h2>Existing collections</h2>
            <p>{collections.length} total</p>
          </div>
        </div>
        {collections.length === 0 ? (
          <div className="empty-state">No collections yet. Create one to start organizing documents.</div>
        ) : (
          <div className="list">
            {collections.map((collection) => (
              <div className="list-item" key={collection.id}>
                <h3>{collection.name}</h3>
                <p>{collection.description || "No description yet."}</p>
                <div className="message-meta">
                  <span>ID {collection.id}</span>
                  <span>{new Date(collection.created_at).toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
