---
id: m2-vector-store
lang: en
title: "Build a vector store and semantic search"
minutes: 150
outcomes:
  - "Chunk documents sensibly."
  - "Store and query embeddings in a vector database."
  - "Return ranked, relevant results."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Index the KFL help centre

Build semantic search over KFL's help-centre documents: chunk them, embed them, store them in a vector database (Chroma), and query by meaning. This is the retrieval half of RAG.

## Concept

A **vector store** (Chroma, FAISS, pgvector, etc.) holds embeddings and finds the nearest ones to a query fast. The pipeline: **chunk** documents into passages (too big = noisy matches and wasted context; too small = lost meaning — a few hundred tokens with slight overlap is a sane default), **embed** each chunk, **store** with metadata (source, title), then at query time embed the question and retrieve the top-k nearest chunks. Chunking quality decides retrieval quality more than anything else — garbage chunks, garbage answers.

## Watch it done

Fatima splits the help centre into ~300-token overlapping chunks keyed by article, embeds them into a local Chroma collection, and queries 'parcel stuck at customs'. The top hits are the customs-delay article passages, each with its source. She shows how chunking too coarsely returned a whole irrelevant article. 'Chunking is where RAG is won or lost,' she says.

## Lab

1. Collect/mock a set of KFL help-centre documents.
2. Chunk them (sensible size with slight overlap), embed, and store in Chroma with source metadata.
3. Query by meaning and return the top-k chunks with their sources.
4. Try two chunk sizes and note the effect on relevance; commit the indexer and query tool.

## Your variation

Add a tiny relevance check: write 5 queries with the chunk you expect, and measure how often it's in the top-3 (your first retrieval metric).

## Workplace note

A well-built, well-chunked vector index is the foundation a trustworthy RAG assistant stands on. Most RAG failures trace back to bad chunking and retrieval, not the model.
