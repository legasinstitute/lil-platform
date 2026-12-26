---
id: m1-embeddings
lang: en
title: "Embeddings: turning meaning into vectors"
minutes: 120
outcomes:
  - "Explain what an embedding is."
  - "Generate embeddings and compute similarity."
  - "Reason about what semantic search can and can't do."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Represent meaning as numbers

Semantic search is the engine of RAG. Learn embeddings by doing: embed a set of KFL support questions, compute similarity, and show that questions with the same meaning but different words come out close together.

## Concept

An **embedding** is a vector (a list of numbers) that represents the *meaning* of a piece of text, so that texts with similar meaning have vectors that are close (high cosine similarity). This lets you search by meaning, not keywords: 'where is my parcel?' matches a doc about 'tracking a shipment' even with no shared words. You generate embeddings with an embedding model (a local one via Ollama, or sentence-transformers). Limits worth knowing: embeddings capture similarity, not truth; they can miss negation and exact IDs; and quality depends on the model and on how you chunk text.

## Watch it done

Fatima embeds ten support questions with a local embedding model, computes cosine similarity, and shows 'parcel is late' and 'my delivery is delayed' scoring high while 'how do I change my password' scores low. Then she shows a failure: 'not delivered' and 'delivered' look similar — negation is a known weak spot. Knowing the limits is part of the craft.

## Lab

1. Generate embeddings for ~15 KFL support questions (local embedding model or sentence-transformers).
2. Compute a cosine-similarity matrix and show which pairs are closest.
3. Find one case where semantic search works well and one where it fails (e.g. negation or an exact ID).
4. Write up what embeddings can and can't do; commit the notebook.

## Your variation

Visualise the embeddings in 2D (PCA or t-SNE) and colour by topic to see the clusters.

## Workplace note

Understanding embeddings — and their failure modes — is what separates engineers who build retrieval that works from those who are surprised when semantic search returns confidently wrong matches.
