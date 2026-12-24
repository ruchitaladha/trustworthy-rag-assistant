# Trustworthy RAG Assistant

A portfolio project on AI architecture for technology leaders: how to build a document assistant people can actually trust.

> The model is only one component. Most production failures come from the architecture around it — retrieval, permissions, evaluation, and cost.

## What it does

A user asks a question in natural language. The assistant:

1. Retrieves only documents the user is allowed to see (access-level filtering before retrieval).
2. Prefers current document versions over superseded ones.
3. Answers using the retrieved documents, with citations.
4. Says “I don’t have enough evidence” when retrieval is weak, instead of hallucinating.
5. Logs who asked, what was retrieved, latency, and token cost.

## Architecture

| Layer | Choice in this project |
|---|---|
| Experience | CLI first, simple chat UI later |
| Orchestration | Retrieve → rerank → generate with citations → refuse if evidence is weak |
| Knowledge | Chunking with metadata (source, version/date, access level), hybrid search |
| Model | Embedding model + LLM; small-model routing later |
| Action | Read-only in v1; agent tools with human approval in Week 2 |
| Trust | Access filtering, citations, evaluation set, audit log |
| Operations | Latency and token-cost logging per query |

## Sample data

`data/policies/` contains 10 fictional NovaWorks policy documents with metadata, including a superseded policy version and restricted documents (managers-only, client-facing, engineering). No real or confidential data is used.

`data/eval/eval-questions.json` contains 15 evaluation questions: facts, policy, versioning, access control, and unanswerable cases.

## Roadmap

- [x] Sample dataset + evaluation questions
- [ ] Ingestion, chunking, embeddings
- [ ] Retrieval + cited answers
- [ ] Evaluation report + failure log
- [ ] Agent layer with human approval
- [ ] Observability + cost table
- [ ] Reference architecture write-up

## Lessons learned

_To be filled in as the project grows — one lesson per week._
