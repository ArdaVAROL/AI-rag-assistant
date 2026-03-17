export type Collection = {
  id: number;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
};

export type DocumentChunk = {
  id: number;
  document_id: number;
  chunk_index: number;
  content: string;
  token_count: number | null;
  embedding_status: string;
  created_at: string;
};

export type DocumentSummary = {
  id: number;
  collection_id: number;
  title: string;
  source_uri: string | null;
  file_name: string | null;
  mime_type: string | null;
  status: string;
  raw_text: string | null;
  chunk_count: number;
  created_at: string;
  updated_at: string;
};

export type DocumentDetail = DocumentSummary & {
  chunks: DocumentChunk[];
};

export type Message = {
  id: number;
  thread_id: number;
  role: string;
  content: string;
  created_at: string;
};

export type ChatThread = {
  id: number;
  title: string | null;
  created_at: string;
  updated_at: string;
  messages: Message[];
};

export type RetrievalLog = {
  id: number;
  thread_id: number;
  message_id: number | null;
  query_text: string;
  strategy: string;
  top_k: number;
  results_snapshot: string | null;
  created_at: string;
};

export type RetrievalSnapshot = {
  chunk_ids?: number[];
  document_ids?: number[];
};
