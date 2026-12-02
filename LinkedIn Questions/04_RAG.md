# RAG — questions reported on LinkedIn
### [← LinkedIn Questions index](./README.md) · [Question Bank](./Question_Bank.md)

RAG questions that candidates and interviewers posted on LinkedIn, synced from the **RAG** tab of the tracking sheet. Every question has its full answer **here**, so this file alone is enough for last-minute revision.

**Each question shows:**
- 🏢 **Asked at:** the company, when the post names one. "General" means a LinkedIn post that names no company.
- 📅 the date it was added to the sheet.
- 🔗 **Master ref:** the same or a related question in the master sets ([LangChain LangGraph](../LangChain%20LangGraph/README.md)), for deeper code. "New" means it exists only here.
- 🔁 **Also asked as:** later sheet rows that asked the same thing. They are not repeated as new questions.

**How to revise:** say the **Answer** out loud (20–30 seconds). Read the tables, formulas and examples for the follow-ups. Numbers marked *(illustrative)* are examples, not measured results.

## Formula cheat sheet

| What | Formula | Typical value |
|---|---|---|
| Cosine similarity | `cos(q, d) = (q · d) / (‖q‖ · ‖d‖)` | −1 to 1; equals the dot product for normalised vectors |
| Chunk count | `n ≈ ceil((L − O) / (C − O))` | L = doc tokens, C = chunk size, O = overlap |
| Vector storage | `N × dim × bytes_per_value` | 100M × 768 × 4 B = 307 GB (float32) |
| HNSW link memory | `≈ N × 2M × 4 bytes` (layer 0) | M = 16 → 128 B per vector |
| Precision@k | `relevant in top k / k` | noise in the context |
| Recall@k | `relevant in top k / total relevant` | did the LLM get what it needs |
| MRR | `mean(1 / rank of first relevant)` | 1.0 = always first |
| nDCG@k | `DCG / IDCG`, `DCG = Σ rel_i / log2(i + 1)` | 0 to 1, rewards good ordering |
| RRF | `Σ_lists 1 / (60 + rank)` | fuses BM25 + dense |
| Faithfulness | `supported claims / total claims` | aim > 0.9 |
| Latency | `t_retrieve + t_rerank + TTFT + output_tokens / decode_speed` | output length often dominates |
| Concurrency (Little's law) | `in_flight = QPS × latency` | 10 QPS × 5 s = 50 |
| InfoNCE (embedding training) | `−log( e^{s(q,p⁺)/τ} / Σ_j e^{s(q,p_j)/τ} )` | τ ≈ 0.01–0.05 |

## Table of Contents

1. (Easy) [What is RAG, and why do we need it?](#q1) — General
2. (Easy) [RAG vs. fine-tuning: when would you choose which?](#q2) — General
3. (Medium) [Explain the complete RAG architecture.](#q3) — General
4. (Easy) [How do you decide chunk size and chunk overlap?](#q4) — General
5. (Medium) [How do you reduce hallucinations in RAG?](#q5) — General
6. (Hard) [How would you scale RAG from 100 queries to 100K+ queries?](#q6) — General
7. (Hard) [How do you design caching, monitoring and multi-tenancy for a RAG system?](#q7) — General
8. (Hard) [A RAG answer is wrong even though the correct document exists. How do you debug it?](#q8) — General
9. (Medium) [What is the difference between bi-encoders and cross-encoders?](#q9) — General
10. (Medium) [When is hybrid search better than pure vector search?](#q10) — General
11. (Medium) [How do you improve poor retrieval quality?](#q11) — General
12. (Medium) [How do you handle questions when the answer isn't in the knowledge base?](#q12) — General
13. (Medium) [How do you evaluate retriever performance?](#q13) — General
14. (Hard) [How would you know your RAG system improved?](#q14) — General
15. (Hard) [A RAG chatbot takes 8 seconds per answer and costs too much. How do you make it fast and cheap?](#q15) — General
16. (Medium) [You've chunked your documents for a chatbot. Which indexing algorithm will you use (flat, IVF, HNSW, DiskANN), and why? Is cosine similarity an index?](#q16) — Interview (company not named)
17. (Medium) [How do you update or delete documents in a vector database?](#q17) — **EY**
18. (Medium) [How do you choose an embedding model and a vector database for a project?](#q18) — **Cognizant**
19. (Hard) [How do you process documents containing images, charts and graphs for a RAG system?](#q19) — **Deloitte India**
20. (Easy) [Why do you need a vector database in a RAG architecture?](#q20) — **Wipro**
21. (Medium) [A chatbot has given an answer. How do you know it is correct and complete?](#q21) — General
22. (Hard) [If your retriever misses a relevant chunk because it ranks below the top-k, how do you detect and fix the incomplete answer?](#q22) — General
23. (Medium) [Why do some embedding models need different prefixes or input types for queries versus documents?](#q23) — General
24. (Hard) [How much storage do 100 million chunk vectors need, and how would you reduce it?](#q24) — General
25. (Hard) [When and how should you fine-tune an embedding model?](#q25) — General
26. (Medium) [When is naive RAG enough, and when should you move to Corrective RAG, Self-RAG or Agentic RAG?](#q26) — General
27. (Medium) [When would you use a vector database like Pinecone or Weaviate instead of a relational database like PostgreSQL, and what changes about the query model?](#q27) — General
28. (Easy) [Why do we need a reranker in a RAG pipeline?](#q28) — General
29. (Medium) [When would you use query transformation in a RAG pipeline?](#q29) — General
30. (Medium) [Why do embeddings work?](#q30) — General
31. (Medium) [What document chunking strategies exist, and how do you choose one for a given use case?](#q31) — **Cognizant India**
32. (Hard) [A RAG application's performance has dropped over time. How would you troubleshoot it?](#q32) — **PwC**
33. (Medium) [If retrieval is correct but the LLM still hallucinates, what would you investigate?](#q33) — Interview (company not named)

---

<a name="q1"></a>
## Q1. (Easy) What is RAG, and why do we need it?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q1](../LangChain%20LangGraph/06_RAG.md#q1)

**Answer:** RAG (Retrieval-Augmented Generation) means that before the LLM answers, we **search our own knowledge source** for the most relevant passages and put them into the prompt, so the model answers from that evidence instead of from memory. We need it because an LLM on its own has four problems: it **doesn't know recent data** (training cutoff), it **doesn't know private data** (our PDFs, wikis, tickets), it **hallucinates** when it doesn't know, and it **can't cite** where an answer came from. RAG fixes all four without retraining: update the documents and the answers update.

| LLM problem | How RAG fixes it |
|---|---|
| Knowledge cutoff | Re-index new documents in minutes |
| No access to private data | Retrieve from your own store at query time |
| Hallucination | "Answer only from the context, else say you don't know" |
| No sources | Every chunk carries file and page metadata, so answers cite them |
| Everyone sees everything | Filter retrieval by the user's permissions |

**Two pipelines:** offline **indexing** (load → chunk → embed → store) and online **query** (embed question → retrieve top-k → prompt → LLM answers with citations).

**Simple version:** An open-book exam: find the right pages first, then answer using only those pages.

**Follow-up:** "Why not put all documents into a long context window?" You pay for every token on every call, latency grows, accuracy drops for facts buried in the middle ("lost in the middle"), and you still need per-user access control. Long context complements RAG; it doesn't replace it.

**Gotcha:** RAG doesn't make the model smarter. If retrieval brings the wrong chunk, the model gives a confident wrong answer. Most RAG failures are retrieval failures.

**Tie to your project (P2):** "FinSight is RAG over SEC filings: it finds the right filing 99% of the time on FinanceBench."

---

<a name="q2"></a>
## Q2. (Easy) RAG vs. fine-tuning: when would you choose which?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q2](../LangChain%20LangGraph/06_RAG.md#q2), [LangChain System Design · Q11](../LangChain%20LangGraph/14_System_Design.md#q11)

**Answer:** RAG adds **knowledge**; fine-tuning changes **behaviour**. If the problem is "the model doesn't know X" (facts that change, must be cited, or are access-controlled), use RAG. If the problem is "the model doesn't behave like Y" (a fixed output format, a domain style, a narrow task done by a small cheap model), fine-tune. Fine-tuning is a poor way to add facts: it still hallucinates, can't cite, and every update means retraining. Many production systems use both: fine-tune for format and tone, RAG for facts.

| | RAG | Fine-tuning (e.g. LoRA) |
|---|---|---|
| Fresh or changing facts | Yes, re-index | Poorly, needs retraining |
| Citations and audit trail | Yes | No |
| Per-user access control | Yes, filter at retrieval | No, knowledge is in the weights |
| Style, format, narrow skill | Weak (prompt only) | Strong |
| Data needed | Just documents | Hundreds to thousands of labelled examples |
| Cost | Per query (longer prompts) | Up front (training) plus hosting |
| Deleting a fact (GDPR) | Delete the chunk | Retrain |

**Order of attempts:** prompt engineering → RAG → fine-tuning. Each step is more expensive than the last.

**Example:** An HR assistant answering from this year's policy PDFs → RAG (policies change, auditors want sources). A model that must always turn support emails into a strict JSON ticket → fine-tune (or structured output first).

**Follow-up:** "What is RAFT?" Retrieval-Augmented Fine-Tuning: fine-tune the model on examples that include retrieved documents (some relevant, some distractors), so it learns to use context well and ignore noise. It combines both approaches.

**Gotcha:** Saying "fine-tune on our documents so the model knows them" is the classic wrong answer. The model memorises some facts unreliably and can't tell you which document it used.

---

<a name="q3"></a>
## Q3. (Medium) Explain the complete RAG architecture.
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q1](../LangChain%20LangGraph/06_RAG.md#q1), [LangChain System Design · Q1](../LangChain%20LangGraph/14_System_Design.md#q1)

**Answer:** A production RAG system has three parts. An **ingestion pipeline** (offline) turns raw documents into searchable chunks with metadata. A **query pipeline** (online) understands the question, retrieves and reranks chunks, builds a grounded prompt and generates a cited answer. **Cross-cutting services** (access control, caching, observability, evaluation and a feedback loop) keep it secure, fast and measurably correct. I describe it left to right and name the design choice at each step.

```text
INGESTION (offline, async workers)
sources ─► connectors ─► parse (layout-aware, OCR) ─► clean/dedupe ─► chunk ─► add metadata
(PDF, wiki, DB)                                                                (doc_id, page, ACL, date)
        ─► embed ─► vector index (HNSW) + keyword index (BM25) + docstore    [record manager: hash → skip unchanged]

QUERY (online, per request)
question ─► auth (user groups) ─► query understanding (rewrite, route, extract filters)
         ─► hybrid retrieve top 30 (dense + BM25, ACL pre-filter) ─► RRF fusion ─► rerank → top 5
         ─► context assembly (token budget, order, numbered chunks)
         ─► LLM (grounded prompt, temperature 0, structured output) ─► verify citations / groundedness
         ─► stream answer + sources to user

CROSS-CUTTING
caching (embedding, retrieval, answer) · tracing (LangSmith / OpenTelemetry) · metrics & alerts
offline eval in CI (golden set) · user feedback → new eval cases · index freshness jobs
```

**Design choice at each step:**

| Step | Key decision |
|---|---|
| Parse | Layout-aware for PDFs and tables; OCR only for scans |
| Chunk | Structure-aware, a few hundred tokens, 10–20% overlap ([Q4](#q4)) |
| Embed | Model chosen on your own eval set ([Q18](#q18)) |
| Index | HNSW for most cases ([Q16](#q16)); metadata for filters |
| Retrieve | Hybrid when text has exact terms ([Q10](#q10)); wide k for recall |
| Rerank | Cross-encoder to keep the best 3–8 ([Q28](#q28)) |
| Generate | "Answer only from context, cite [n], else say I don't know" |
| Verify | Citation ids must exist; optional groundedness check ([Q21](#q21)) |

**Serving:** a stateless async API (FastAPI or Django) for queries, a queue plus workers (Celery or RabbitMQ consumers) for ingestion, the vector DB, and the LLM provider behind a rate-limit-aware client with a fallback model.

**Follow-up:** "Where would LangGraph fit?" When the query pipeline needs loops or decisions (grade documents, rewrite and retry, route to another source), it becomes a graph instead of a chain ([Q26](#q26)).

**Tie to your project (P2 + P4):** "FinSight is the retrieval core; PNI Hub's Django, Redis and RabbitMQ setup shows how I'd serve it."

---

<a name="q4"></a>
## Q4. (Easy) How do you decide chunk size and chunk overlap?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q3](../LangChain%20LangGraph/06_RAG.md#q3), [LangChain RAG · Q4](../LangChain%20LangGraph/06_RAG.md#q4)

**Answer:** A chunk should be **small enough to be about one thing** (so its embedding is sharp) and **big enough to stand on its own** (so the answer has its context). I start from the content type and the question type: short factual questions want smaller chunks, explanation or summary questions want larger ones. I use 10–20% overlap so a sentence cut at a boundary still appears whole in one chunk. Two hard limits apply: the chunk must fit the **embedding model's max input** and `k × chunk size` must fit the **LLM's token budget**. Then I **pick the final values with an experiment** on a golden set, not by intuition.

**Starting points (then tune):**

| Content | Chunk size (tokens) | Why |
|---|---|---|
| FAQs, short support answers | 100–256 or one Q&A per chunk | One fact per chunk |
| General docs, wikis | 300–512 | The usual sweet spot |
| Legal, financial, research text | 512–1,024, section-aware | Arguments span paragraphs |
| Code | One function or class | Natural boundaries |

**Overlap:** 10–20% of chunk size. Less (or zero) when you split on natural boundaries (sections, paragraphs), because sentences aren't cut.

**Formula:**
```text
n_chunks ≈ ceil((L − O) / (C − O))          L = doc tokens, C = chunk size, O = overlap
prompt   ≈ system + question + k × C         must fit the LLM budget
Example: L = 100,000, C = 500, O = 50  →  ceil(99,950 / 450) = 223 chunks
         k = 5 → 2,500 context tokens per query
```

**How to choose with data:** run a small grid (sizes 256 / 512 / 1,024 × overlap 0 / 10% / 20%), index each, and compare recall@5 and MRR on 50–200 real questions ([Q13](#q13)). Pick the smallest setup that wins.

**Code:**
```python
from langchain_text_splitters import RecursiveCharacterTextSplitter

# from_tiktoken_encoder makes chunk_size count TOKENS, not characters
splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(chunk_size=500, chunk_overlap=75)
chunks = splitter.split_documents(docs)
```

**Gotcha 1:** `chunk_size=1000` in `RecursiveCharacterTextSplitter` means 1,000 **characters** (about 250 tokens), not tokens.

**Gotcha 2:** Embedding models silently **truncate** long input: `all-MiniLM-L6-v2` reads 256 word pieces, `bge-small-en-v1.5` 512 tokens. A 1,000-token chunk embedded with them is searched only by its first part.

---

<a name="q5"></a>
## Q5. (Medium) How do you reduce hallucinations in RAG?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q16](../LangChain%20LangGraph/06_RAG.md#q16)

**Answer:** First I separate the two root causes: **the right context never reached the model** (a retrieval problem, the most common) or **the context was there but the model ignored or misread it** (a generation problem). Then I use defence in depth: improve retrieval (hybrid, rerank, filters), a strict grounding prompt with an explicit "I don't know" path, citations per claim that I **verify in code**, temperature 0 and structured output, a groundedness check before returning, and tools for arithmetic. Finally I **measure faithfulness** on an eval set so I can prove it went down.

| Layer | Technique | What it prevents |
|---|---|---|
| Retrieval | Hybrid + rerank + metadata filters | Model filling gaps when context is missing |
| Prompt | "Use only the context. If it isn't there, say: I don't know." | Answering from memory |
| Output | Structured output with `citations: list[int]`, `found_in_context: bool` | Uncheckable free text |
| Verify | Citation ids must exist; claim-level groundedness check (LLM judge or NLI) | Unsupported claims reaching the user |
| Decoding | Temperature 0–0.3 | Random drift (it does **not** make answers true) |
| Tools | Calculator / Python for numbers | Arithmetic errors over tables |
| UX | Show sources; let users flag answers | Silent errors |

**Metric:**
```text
faithfulness = claims supported by the retrieved context / total claims in the answer
Example: answer has 5 claims, 4 supported → 0.8 → below a 0.9 threshold → regenerate once or abstain
```

**Prompt pattern:**
```text
Rules:
1. Use ONLY the numbered context. Do not use prior knowledge.
2. Cite the chunk after every factual sentence, like [2].
3. If the context does not contain the answer, reply exactly: "I don't know based on the documents."
4. Quote numbers exactly, with units and dates.
```

**Follow-up:** "Retrieval is correct but it still hallucinates. Why?" See [Q33](#q33): lost in the middle, conflicting chunks, the model trusting its training memory, or arithmetic.

**Gotcha:** Temperature 0 makes output deterministic, not correct. A wrong answer at temperature 0 is consistently wrong.

---

<a name="q6"></a>
## Q6. (Hard) How would you scale RAG from 100 queries to 100K+ queries?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain Production · Q11](../LangChain%20LangGraph/13_Production_and_Django.md#q11), [LangChain RAG · Q20](../LangChain%20LangGraph/06_RAG.md#q20)

**Answer:** I first turn "100K queries" into numbers: **peak QPS, concurrent requests and tokens per minute**, because at scale the first wall is usually the **LLM provider's rate limit and cost**, not the vector DB. Then I scale each layer separately: a **stateless async API** that autoscales, **ingestion moved to queue workers**, a **vector DB with replicas** (for QPS) and **shards plus quantization** (for size), **caching** at several layers so many queries never reach the LLM, and **model routing** so easy questions go to a small cheap model. I protect it with timeouts, backpressure and fallback models, and I load-test before launch.

**Capacity maths (say this, it shows seniority):**
```text
100,000 queries/day  → average 100,000 / 86,400 ≈ 1.2 QPS
peak factor ~10×     → ≈ 12 QPS at peak
Little's law         → in-flight requests = QPS × latency = 12 × 5 s = 60 concurrent
tokens               → 12 QPS × 60 s × 3,000 prompt tokens ≈ 2.2M input tokens per minute (TPM)
cost/day             → 100,000 × 3,000 = 300M input tokens/day × price per token
```
2.2M TPM is above many default rate limits, so you plan quota, multiple deployments or regions, and caching early.

**What changes per layer:**

| Layer | At 100 queries | At 100K+ queries |
|---|---|---|
| API | One process, sync | Stateless async workers behind a load balancer, autoscaled on in-flight requests |
| LLM | One API key | Quota planning, several deployments/regions, retry with backoff, fallback model, small-model routing |
| Retrieval | FAISS/Chroma in memory | Managed or clustered vector DB; replicas for QPS, shards for size, int8/binary quantization |
| Caching | None | Embedding, retrieval and answer caches; semantic cache for repeated questions; provider prompt caching |
| Ingestion | A script | Queue + workers, incremental by content hash, separate from the query path |
| Reliability | — | Timeouts per stage, circuit breaker, backpressure (queue or 429), graceful "try again" |
| Observability | Logs | Tracing per stage, p95 latency, TPM, cost per tenant, error and 429 rates |
| Quality | Manual checks | Golden set in CI plus sampled online evaluation |

**Order of work:** load-test to find the first bottleneck → cache and route (cheapest wins) → scale the API horizontally → scale the vector DB → negotiate LLM quota.

**Follow-up:** "What breaks first?" Usually provider rate limits (429s) and cost, then reranker CPU/GPU, then vector DB memory. The API servers are rarely the bottleneck because they mostly wait on I/O.

**Gotcha:** Synchronous workers waste capacity: each waits 5 seconds on the LLM. Use async I/O (`ainvoke`, `astream`) so one worker handles many in-flight requests.

---

<a name="q7"></a>
## Q7. (Hard) How do you design caching, monitoring and multi-tenancy for a RAG system?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain Production · Q6](../LangChain%20LangGraph/13_Production_and_Django.md#q6), [LangChain Production · Q13](../LangChain%20LangGraph/13_Production_and_Django.md#q13), [LangChain Production · Q16](../LangChain%20LangGraph/13_Production_and_Django.md#q16)

**Answer:** **Caching:** cache at several layers (embeddings, retrieval results, final answers, provider prompt prefix). Every cache key includes the **tenant, the user's permission scope and the index version**, so a cache never leaks data or serves stale answers. **Monitoring:** watch four groups of signals: system (latency per stage, errors, 429s), cost (tokens and cost per tenant), quality proxies (low-score retrievals, "I don't know" rate, thumbs-down) and data health (index lag, ingestion failures). **Multi-tenancy:** pick an isolation model (collection per tenant, or a shared collection with a mandatory tenant filter) and enforce the tenant filter in **one server-side place**, never from client input.

**1. Caching layers**

| Cache | Key | Saves | Risk |
|---|---|---|---|
| Embedding | hash(model, text) | Re-embedding the same chunk or query | None |
| Retrieval | query + filters + index_version | Vector search + rerank | Stale after re-index → version in key |
| Exact answer | normalised question + tenant + ACL scope + index_version + prompt_version | The whole LLM call | Leak across users if scope is missing |
| Semantic answer | question embedding, cosine ≥ ~0.95, same scope | LLM call on paraphrases | "Q3 2023" vs "Q3 2024" look similar: exclude questions with dates and numbers, or require equal extracted entities |
| Provider prompt cache | Static system prompt first | Input-token cost and TTFT | None |

```python
import hashlib
import json

def answer_cache_key(question, tenant_id, acl_groups, index_version, prompt_version):
    payload = json.dumps({
        "q": " ".join(question.lower().split()),
        "tenant": tenant_id,
        "acl": sorted(acl_groups),
        "index": index_version,      # bump on re-index → old entries stop matching
        "prompt": prompt_version,
    }, sort_keys=True)
    return "rag:answer:" + hashlib.sha256(payload.encode()).hexdigest()
```

**2. Monitoring**

| Group | Metrics | Alert example |
|---|---|---|
| System | p50/p95 latency per stage, time to first token, error rate, 429s, queue depth | p95 > 6 s for 10 min |
| Cost | Input/output tokens per request, cost per tenant per day, cache hit rate | Cost per tenant 2× its 7-day average |
| Quality proxies | Top reranker score distribution, empty-retrieval rate, "I don't know" rate, thumbs-down rate, sampled faithfulness | "I don't know" rate doubles |
| Data | Index lag (`now − last successful sync`), ingestion failures, document count | Lag > 24 h |

Tools: LangSmith or Langfuse for traces, Prometheus/Grafana or the cloud APM for metrics.

**3. Multi-tenancy**

| Model | How | Good for | Watch out |
|---|---|---|---|
| Collection (or index) per tenant | Separate namespace each | Few large tenants, strict isolation, easy "delete tenant" | Overhead with thousands of tenants |
| Shared collection + `tenant_id` filter | Payload index on tenant_id; filter on every query | Many small tenants | One missing filter = data leak |
| Hybrid | Large tenants dedicated, small ones shared | SaaS with mixed sizes | Two code paths |

Built-in support: Weaviate native multi-tenancy, Qdrant payload index with `is_tenant=True`, pgvector with Postgres row-level security.

**Rules:** the tenant comes from the auth token, never from the request body; one `retriever_for(tenant, groups)` factory used everywhere (vector, BM25, cache); per-tenant rate limits and cost attribution; an automated test that tenant A can never retrieve tenant B's chunks.

**Gotcha:** A semantic cache shared across tenants is a data leak even if retrieval is filtered correctly.

---

<a name="q8"></a>
## Q8. (Hard) A RAG answer is wrong even though the correct document exists. How do you debug it?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain System Design · Q5](../LangChain%20LangGraph/14_System_Design.md#q5), [LangChain Evaluation · Q7](../LangChain%20LangGraph/12_LangSmith_and_Evaluation.md#q7)

**Answer:** I follow the document through the pipeline stage by stage, using the trace, until I find where it got lost. The one question that splits the problem in half is: **"Was the correct chunk in the final prompt?"** If no, it is an ingestion or retrieval bug. If yes, it is a generation bug. I check in order: was the document **ingested and parsed** correctly, does a **chunk contain the answer intact**, at what **rank** is that chunk retrieved, did it **survive reranking and the token budget**, and if it reached the LLM, **why was it ignored**. Then I fix that stage and add the question to the golden set so it can't regress.

| # | Stage | Check | Typical cause | Fix |
|---|---|---|---|---|
| 1 | Ingestion | Search the index by `doc_id` | Sync job failed, parser crashed, ACL filter hides it | Fix job, alert on ingestion errors |
| 2 | Parsing / chunking | Read the chunk that should answer | Table split from its header, OCR garbage, answer split across two chunks | Layout-aware parsing, table-as-one-chunk, overlap |
| 3 | Retrieval | Rank of the gold chunk at k = 100 | Vocabulary mismatch, wrong metadata filter, missing query prefix, old duplicate versions outrank it | Hybrid search, query rewrite, fix filters, dedupe |
| 4 | Rerank / budget | Is it in the reranked top-k and the final prompt? | Reranker dropped it; token budget truncated it | Bigger candidate set, better reranker, fewer longer chunks |
| 5 | Generation | Chunk is in the prompt but the answer is wrong | Conflicting chunks, lost in the middle, model used memory, arithmetic | See [Q33](#q33) |

**Code: find where the gold chunk ranks**
```python
def gold_rank(store, question, gold_snippet, k=100):
    """Return the 1-based rank of the first chunk containing gold_snippet, or None."""
    for rank, doc in enumerate(store.similarity_search(question, k=k), start=1):
        if gold_snippet in doc.page_content:
            return rank
    return None

# None  → ingestion/chunking or a hard retrieval miss
# 37    → retrieval works but ranking is weak: rerank or raise candidate k
# 2     → retrieval is fine; look at the prompt and generation
```

**After the fix:** check whether this is one case or a class (all table questions? all questions about one product?) by slicing the eval set, and add the case to the golden set.

**Gotcha:** Don't start by changing the prompt. Prompt tweaks hide retrieval bugs for one question and break others.

---

<a name="q9"></a>
## Q9. (Medium) What is the difference between bi-encoders and cross-encoders?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q10](../LangChain%20LangGraph/06_RAG.md#q10)

**Answer:** A **bi-encoder** encodes the query and each document **separately** into vectors and compares them with cosine similarity. Document vectors are computed once and indexed, so searching millions takes milliseconds; that's what embedding models are. A **cross-encoder** reads the query and one document **together** in one transformer pass and outputs a relevance score. Because it sees word-level interactions between the two, it is more accurate, but nothing can be pre-computed and it needs one pass per pair. So: **bi-encoders retrieve, cross-encoders rerank**.

| | Bi-encoder | Cross-encoder |
|---|---|---|
| Input | `enc(q)`, `enc(d)` separately | `enc([q ; d])` jointly |
| Output | Two vectors → cosine | One relevance score |
| Pre-compute documents | Yes | No |
| Cost for N documents | 1 query encode + ANN search | N model passes |
| Accuracy | Good | Better |
| Role | Stage 1: recall | Stage 2: precision |
| Examples | bge, e5, nomic-embed, OpenAI embeddings | bge-reranker, Cohere Rerank, ms-marco MiniLM |

**Cost arithmetic:** 1M chunks × ~5 ms per cross-encoder pass ≈ 83 minutes per query (impossible). Reranking 30 candidates ≈ 150 ms (fine). That is why retrieval is two-stage.

**Code:**
```python
from sentence_transformers import CrossEncoder, SentenceTransformer

docs = ["Purchases of PP&E were $1,749M in 2022.", "The company was founded in 1902."]
query = "capex 2022"

bi = SentenceTransformer("BAAI/bge-small-en-v1.5")
scores_bi = bi.encode(docs, normalize_embeddings=True) @ bi.encode(query, normalize_embeddings=True)

ce = CrossEncoder("BAAI/bge-reranker-base")
scores_ce = ce.predict([(query, d) for d in docs])   # one pass per (query, doc) pair
```

**Follow-up:** "What is ColBERT?" Late interaction: one vector per token, scored with MaxSim. More accurate than a bi-encoder, cheaper than a cross-encoder, but much more storage.

---

<a name="q10"></a>
## Q10. (Medium) When is hybrid search better than pure vector search?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q7](../LangChain%20LangGraph/06_RAG.md#q7), [LangChain RAG · Q8](../LangChain%20LangGraph/06_RAG.md#q8)

**Answer:** Hybrid search (dense vectors + BM25 keywords, fused with Reciprocal Rank Fusion) wins whenever **exact tokens matter**: product codes, error codes, ticker symbols, IDs, legal section numbers, people's names, acronyms and new jargon the embedding model never saw. Embeddings capture meaning but blur exact strings, so "ERR-4031" and "ERR-4032" look nearly identical to them; BM25 treats them as different words. Pure vector search is enough when queries are natural-language paraphrases of the content, or **cross-lingual**, where keyword overlap is zero. I decide with an eval: dense vs BM25 vs hybrid on the same golden set, sliced by query type.

| Query type | Dense | BM25 | Winner |
|---|---|---|---|
| "how do I get my money back" (doc says "refund policy") | ✓ | ✗ | Dense |
| "ERR-4031 on checkout" | ✗ (near-identical codes blur) | ✓ | BM25 → hybrid |
| "MMM 10-K 2022 PP&E" | ~ | ✓ | Hybrid |
| Hindi question, English documents | ✓ (multilingual model) | ✗ | Dense |
| Short 1–2 word queries | Weak | ✓ | Hybrid |

**Fusion (RRF):**
```text
RRF(d) = Σ_lists 1 / (60 + rank(d))
Doc B: BM25 rank 3, dense rank 1  →  1/63 + 1/61 = 0.0159 + 0.0164 = 0.0323   (wins)
Doc A: BM25 rank 1, dense rank 4  →  1/61 + 1/64 = 0.0164 + 0.0156 = 0.0320
```
Agreement between both lists beats being first in one. RRF uses only ranks, so no score normalisation is needed.

**Cost:** one more index and almost no extra latency if both searches run in parallel. Many vector DBs (Qdrant, Weaviate, Elasticsearch/OpenSearch, Pinecone sparse-dense) do it natively.

**Tie to your project (P2):** "SEC filings are full of exact terms like company names and fiscal years, so FinSight uses BM25 alongside dense search."

---

<a name="q11"></a>
## Q11. (Medium) How do you improve poor retrieval quality?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q13](../LangChain%20LangGraph/06_RAG.md#q13), [LangChain RAG · Q12](../LangChain%20LangGraph/06_RAG.md#q12)

**Answer:** I don't guess; I **measure, classify the misses, then fix the biggest cause first**. Step one is a golden set of real questions with labelled relevant chunks, measured with recall@k and MRR. Step two is reading 30–50 misses and tagging why each failed (bad parsing, chunk too big, wrong document version, vocabulary mismatch, needed two hops). Step three is applying fixes cheapest-first: **data and parsing → chunking → metadata filters → hybrid search → reranking → query transformation → embedding model change or fine-tuning**. Each change is re-measured on the same set.

| Miss category | Symptom | Fix |
|---|---|---|
| Bad parsing | Chunk text is garbled, tables broken | Layout-aware parser, tables as Markdown |
| Chunks too big / too small | Right doc, fuzzy match or missing context | Re-chunk, structure-aware splitting, contextual headers |
| Wrong doc version or year | Old policy ranks above new | Metadata filters (date, version, product); keep only latest |
| Vocabulary mismatch | User says "money back", doc says "refund" | Hybrid search, multi-query, HyDE |
| Exact IDs missed | Codes and names not found | BM25 / hybrid |
| Right chunk at rank 15 | Hit rate@50 fine, @5 poor | Cross-encoder reranker |
| Multi-hop questions | Needs facts from two places | Query decomposition, agentic retrieval |
| Domain language | Everything above tried, still poor | Different embedding model, then fine-tune ([Q25](#q25)) |

**Rule of thumb:** If **hit rate@50 is high but @5 is low**, it's a ranking problem → rerank. If **hit rate@50 is low**, it's a recall problem → parsing, chunking, hybrid, query rewriting. A reranker can't fix recall.

**Tie to your project (P2):** "FinSight finds the right filing 99% of the time but the gold page in the top 10 only 61%, so the remaining work is page-level ranking: metadata filters, table-aware chunks and reranking."

---

<a name="q12"></a>
## Q12. (Medium) How do you handle questions when the answer isn't in the knowledge base?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q16](../LangChain%20LangGraph/06_RAG.md#q16)

**Answer:** The goal is to **abstain honestly instead of guessing**, and to learn from it. I use signals at three points: **before generation**, a relevance threshold on the reranker score (if no chunk clears it, don't call the LLM); **during generation**, a prompt with an explicit "I don't know" path plus a structured `answerable` flag; **after generation**, a groundedness check. The user gets a clear message ("I couldn't find this in the HR policies"), the closest sources, and a way to escalate. Every abstention is logged as a **content gap** for the owners. I tune the threshold on an eval set that includes unanswerable questions.

**Code: threshold gate before the LLM**
```python
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("BAAI/bge-reranker-base")   # outputs 0..1 relevance

def answer(question, threshold=0.3):                 # threshold tuned on the eval set
    candidates = retriever.invoke(question)
    scores = reranker.predict([(question, d.page_content) for d in candidates])
    relevant = [d for d, s in sorted(zip(candidates, scores), key=lambda x: -x[1]) if s >= threshold][:5]
    if not relevant:
        log_content_gap(question)
        return "I couldn't find this in the knowledge base. Please contact the HR team."
    return rag_chain.invoke({"question": question, "docs": relevant})
```

**Evaluate abstention like a classifier:** add 10–20% unanswerable questions to the golden set.
```text
abstain precision = correct abstentions / all abstentions     (low → refuses answerable questions)
abstain recall    = correct abstentions / unanswerable questions   (low → hallucinates)
```

**Options after abstaining:** escalate to a human or ticket, ask a clarifying question, or fall back to web search **only if policy allows and the answer is labelled as external**.

**Gotcha:** Raw cosine scores are a weak threshold: their range differs per embedding model and per query. Cross-encoder scores are better calibrated, but still tune the threshold on your own data.

---

<a name="q13"></a>
## Q13. (Medium) How do you evaluate retriever performance?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q11](../LangChain%20LangGraph/06_RAG.md#q11)
>
> 🔁 **Also asked as:** "Which metrics would you use to evaluate retrieval quality (Precision@K, Recall@K, MRR, NDCG)?" (General, 2026-11-30)

**Answer:** I evaluate the retriever **on its own, separately from the LLM**, using a labelled set of queries → relevant chunk ids. I build it from real user questions labelled by experts, plus LLM-generated questions per chunk to scale it up. Then I report **Recall@k** (did the LLM get what it needs; the most important for RAG), **Precision@k** (how much noise went into the prompt), **MRR** (how high the first relevant result is; what a reranker improves) and **nDCG@k** (ordering quality with graded relevance). I also track retrieval latency and ANN recall against exact search. Every number is tied to a config (chunking, model, k) so changes can be compared.

**Formulas:**
```text
Precision@k = (relevant in top k) / k
Recall@k    = (relevant in top k) / (total relevant for the query)
Hit rate@k  = 1 if any relevant in top k else 0        (= Recall@k when there is one gold chunk)
MRR         = mean over queries of 1 / rank_of_first_relevant   (0 if none)
DCG@k       = Σ_{i=1..k} rel_i / log2(i + 1)            graded form: (2^rel_i − 1) / log2(i + 1)
nDCG@k      = DCG@k / IDCG@k                            IDCG = DCG of the perfect ordering
```

**Worked example:** top 5 = [R, N, R, N, N], 3 relevant chunks exist in total.
```text
Precision@5 = 2/5 = 0.40
Recall@5    = 2/3 = 0.67
RR          = 1/1 = 1.00          (first result is relevant)
DCG@5       = 1/log2(2) + 1/log2(4) = 1 + 0.5 = 1.5
IDCG@5      = 1 + 1/log2(3) + 1/log2(4) = 1 + 0.631 + 0.5 = 2.131
nDCG@5      = 1.5 / 2.131 = 0.70
```

**Which metric when:**

| Metric | Use when | Blind spot |
|---|---|---|
| Recall@k | The LLM reads all k chunks (normal RAG) | Ignores order |
| Precision@k | Prompt budget and noise matter | Penalises you when few relevant exist |
| MRR | Only the first hit matters; comparing rerankers | Ignores the 2nd, 3rd relevant |
| nDCG@k | Graded relevance (highly / partly relevant) | Needs graded labels |

**Code:**
```python
import math

def retrieval_metrics(ranked, relevant, k=5):
    top = ranked[:k]
    hits = [1 if d in relevant else 0 for d in top]
    precision = sum(hits) / k
    recall = sum(hits) / len(relevant)
    rr = next((1 / i for i, h in enumerate(hits, 1) if h), 0.0)
    dcg = sum(h / math.log2(i + 1) for i, h in enumerate(hits, 1))
    idcg = sum(1 / math.log2(i + 1) for i in range(1, min(len(relevant), k) + 1))
    return {"precision": precision, "recall": recall, "rr": rr, "ndcg": dcg / idcg}

print(retrieval_metrics(["c1", "c9", "c4", "c7", "c8"], {"c1", "c4", "c5"}))
# {'precision': 0.4, 'recall': 0.666..., 'rr': 1.0, 'ndcg': 0.703...}
```

**Without labels:** RAGAS-style **context precision** and **context recall** use an LLM judge to estimate relevance. Good for monitoring, but calibrate against human labels.

**Gotcha:** Synthetic questions generated from a chunk are easy for that chunk (same words). Keep real user questions in the set or the scores look better than reality.

---

<a name="q14"></a>
## Q14. (Hard) How would you know your RAG system improved?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain Evaluation · Q14](../LangChain%20LangGraph/12_LangSmith_and_Evaluation.md#q14), [LangChain Evaluation · Q5](../LangChain%20LangGraph/12_LangSmith_and_Evaluation.md#q5)

**Answer:** I define "better" **before** changing anything: a fixed, versioned golden set with slices (question types, unanswerable questions), metrics at both layers (retrieval recall@k and MRR; generation faithfulness, correctness and abstention accuracy) and **guardrail metrics** that must not get worse (p95 latency, cost per query). I run baseline and candidate on the **same set with the same judge** and compare per question (wins, losses, ties), check whether the difference is bigger than noise, and look for regressions in any slice. Then I confirm online with a shadow run or A/B test on user signals: thumbs-up rate, escalations, rephrased follow-ups.

**Is the gain real? (noise check)**
```text
Standard error of an accuracy p on n questions:  SE = sqrt(p(1 − p) / n)
p = 0.70, n = 200  →  SE = sqrt(0.21 / 200) = 0.032  →  95% interval ≈ ±6.3 points
```
So "70% → 73% on 200 questions" is **not** proof by itself. Use a **paired** comparison (the same questions, count which flipped from wrong to right and right to wrong; McNemar test or paired bootstrap), which is much more sensitive, or grow the set.

**Offline → online checklist:**

| Stage | What I check |
|---|---|
| Offline golden set | Retrieval + generation metrics, per-slice, paired comparison |
| Guardrails | p95 latency, tokens/cost per query, abstention rate |
| Shadow traffic | Run the new version on real queries without showing users; judge-score sample |
| A/B test | Thumbs-up rate, escalation/ticket rate, rephrase rate, citation clicks |
| Rollout | Gradual ramp, rollback ready, then add new failures to the golden set |

**Example:** A new reranker lifts MRR 0.52 → 0.61 *(illustrative)*, faithfulness unchanged, p95 latency +180 ms within budget, no slice regresses. Wins on 31 questions, losses on 6. That's a clear improvement.

**Gotcha:** If you tune on the golden set repeatedly, you overfit to it. Keep a held-out set you look at rarely, and refresh both from recent production questions.

---

<a name="q15"></a>
## Q15. (Hard) A RAG chatbot takes 8 seconds per answer and costs too much. How do you make it fast and cheap?
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q20](../LangChain%20LangGraph/06_RAG.md#q20), [LangChain Production · Q5](../LangChain%20LangGraph/13_Production_and_Django.md#q5)

**Answer:** First I **trace one request and split the 8 seconds by stage**; I don't optimise blind. Usually the LLM dominates, and inside the LLM, **output length** and **prompt size** dominate. Then: **stream** the answer so users see text in under a second; **cut prompt tokens** (send 5 reranked chunks, not 20); **cap and shorten output**; **route** easy questions to a small model and use the big one only when needed; **cache** answers, retrievals and the static prompt prefix; run retrieval branches **in parallel**. After every change I re-run the eval set, because a faster system that is less faithful is a regression.

**Latency model:**
```text
latency ≈ t_embed + t_retrieve + t_rerank + TTFT + output_tokens / decode_speed
TTFT grows with prompt tokens (prefill); decoding is sequential, so long answers are slow.

Example (illustrative):  400 output tokens at 50 tokens/s = 8.0 s
                         150 output tokens at 50 tokens/s = 3.0 s   ← just by asking for concise answers
```

**Typical breakdown and fixes (illustrative):**

| Stage | Before | Fix | After |
|---|---|---|---|
| Query rewrite (LLM) | 1.0 s | Small model, or skip for standalone questions | 0.2 s |
| Retrieval (dense then BM25) | 0.4 s | Run in parallel, HNSW `ef` tuned | 0.1 s |
| Rerank 50 chunks | 0.6 s | Rerank 20, smaller reranker | 0.2 s |
| LLM: 12k prompt, 400-token answer | 6.0 s | k 20 → 5, concise answer, streaming | 2.5 s (TTFT ≈ 0.6 s) |
| **Total** | **8.0 s** | | **≈ 3.0 s, first words in < 1 s** |

**Cost formula:**
```text
cost/query = input_tokens × input_price + output_tokens × output_price
input_tokens ≈ system + question + k × chunk_tokens
k 20 → 5 at 500 tokens/chunk = 7,500 fewer input tokens per query
```

**More levers:** semantic cache for repeated questions (same permission scope), provider prompt caching (static system prompt first), batch embeddings at ingestion, quantised vectors, a small model for grading/routing.

**Gotcha:** Streaming fixes *perceived* latency, not cost. Do both: stream for UX, cut tokens for cost.

---

<a name="q16"></a>
## Q16. (Medium) You've chunked your documents for a chatbot. Which indexing algorithm will you use (flat, IVF, HNSW, DiskANN), and why? Is cosine similarity an index?
> 🏢 **Asked at:** Interview (company not named; question an interviewer asked a candidate) · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q5](../LangChain%20LangGraph/06_RAG.md#q5)

**Answer:** **Cosine similarity is not an index.** It is the *metric* that scores how close two vectors are. The *index* is the data structure that decides **which** vectors you compare at all. The choice depends on corpus size, memory budget and update pattern. **Flat** (brute force) is exact and fine up to a few hundred thousand vectors. **HNSW** is my default for a chatbot: high recall, millisecond latency, supports incremental inserts, at the cost of RAM. **IVF** (optionally with PQ compression) uses less memory but needs training and loses recall when data drifts. **DiskANN** is for billion-scale when RAM is too expensive, because it keeps the graph and full vectors on SSD.

| Index | How it works | Recall | Memory | Updates | Use when |
|---|---|---|---|---|---|
| Flat | Compare the query with every vector | 100% (exact) | Vectors only | Trivial | < ~100K–1M vectors, or as ground truth |
| IVF | k-means into `nlist` clusters; search the `nprobe` nearest clusters | 90–99%, tunable | Low (with PQ: very low) | Needs training; retrain as data drifts | Large, mostly static, memory-limited |
| HNSW | Multi-layer proximity graph, greedy search top-down | 95–99%+ | High (vectors + links) | Good inserts; deletes are soft | Default for millions of vectors in RAM |
| DiskANN | Vamana graph on SSD, compressed vectors in RAM | 95%+ | RAM small, SSD large | Supported (fresh/streaming variants) | 100M–billions on one node |

**Decision for a typical chatbot:** a few thousand documents → 50K–2M chunks → **HNSW** (or Flat if under ~100K). Tune `M` (16–32), `ef_construction` (100–200) and `ef_search` (≥ k, raise until recall ≥ 0.95 against Flat).

**Metric vs index:**
```text
metric (how to score):   cosine(q, d) = q·d / (‖q‖‖d‖),  dot product,  L2 distance
index  (whom to score):  Flat = all N,  IVF ≈ N × nprobe / nlist,  HNSW ≈ O(log N) hops
Example: N = 1,000,000, nlist = 1,024, nprobe = 16 → IVF compares ~15,600 vectors instead of 1M
```

**Code (FAISS, all three in-memory types):**
```python
import faiss
import numpy as np

d = 768
xb = np.random.rand(100_000, d).astype("float32")
faiss.normalize_L2(xb)                                    # inner product == cosine after this

flat = faiss.IndexFlatIP(d)
flat.add(xb)

hnsw = faiss.IndexHNSWFlat(d, 32, faiss.METRIC_INNER_PRODUCT)   # M = 32
hnsw.hnsw.efSearch = 64
hnsw.add(xb)

ivf = faiss.IndexIVFFlat(faiss.IndexFlatIP(d), d, 1024, faiss.METRIC_INNER_PRODUCT)
ivf.train(xb)                                             # k-means on the data
ivf.add(xb)
ivf.nprobe = 16
```

**Where they live:** pgvector has `ivfflat` and `hnsw`; Qdrant uses HNSW plus quantization; Milvus supports Flat, IVF, HNSW and DiskANN; pgvectorscale adds a DiskANN-style index to Postgres.

**Gotcha:** Normalise vectors if you use inner product as cosine, and use the metric the embedding model was trained with.

---

<a name="q17"></a>
## Q17. (Medium) How do you update or delete documents in a vector database?
> 🏢 **Asked at:** **EY** (Senior GenAI Engineer interview) · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q17](../LangChain%20LangGraph/06_RAG.md#q17)

**Answer:** Every chunk carries its **source `doc_id`** and a **deterministic chunk id**, and every source document has a **content hash**. **Delete** = delete all chunks where `doc_id = X` (delete by filter). **Update** = delete the old chunks of that document and insert the new ones, because when text changes the chunk boundaries shift, so "patch chunk 3 in place" is wrong. Unchanged documents (same hash) are skipped, so a sync only re-embeds what changed. LangChain's indexing API with a record manager does this bookkeeping. Under the hood, most ANN indexes **soft-delete** (tombstones), so the DB needs background compaction, and heavy churn can degrade recall until it runs.

**Flow:**
```text
for each source doc:
    new hash == stored hash  → skip (no re-embedding)
    new or changed           → chunk → embed → delete old chunks (doc_id) → insert new chunks
    missing from source      → delete chunks (doc_id)
then: invalidate caches for that doc_id, update BM25 index and docstore, record sync time
```

**Code (Qdrant via LangChain, deterministic ids):**
```python
import uuid

from qdrant_client import models

NAMESPACE = uuid.UUID("6f1c2b1e-0000-4000-8000-000000000000")

def replace_document(store, doc_id, new_chunks):
    # 1. remove every old chunk of this document (the chunk count may have changed)
    store.client.delete(
        collection_name=store.collection_name,
        points_selector=models.FilterSelector(filter=models.Filter(must=[
            models.FieldCondition(key="metadata.doc_id", match=models.MatchValue(value=doc_id)),
        ])),
    )
    # 2. insert new chunks; uuid5 makes ids stable across re-runs (no duplicates)
    for chunk in new_chunks:
        chunk.metadata["doc_id"] = doc_id
    ids = [str(uuid.uuid5(NAMESPACE, f"{doc_id}:{i}")) for i in range(len(new_chunks))]
    store.add_documents(new_chunks, ids=ids)
```

**What happens inside the DB:**

| Index / DB | Delete behaviour | Maintenance |
|---|---|---|
| HNSW (Qdrant, Weaviate, pgvector) | Marked deleted, skipped in results | Background optimiser / vacuum rebuilds segments |
| pgvector | Row deleted; index entry cleaned by `VACUUM` | Autovacuum; `REINDEX` after very heavy churn |
| IVF | Removed from its cluster list | Retrain centroids when data distribution drifts |

**Production concerns:** delete-then-insert leaves a short window with no chunks, so for critical docs insert the new version first with a `version` field, then delete the old one. For a full re-embed (new model), build a new collection and switch an alias (blue/green). For GDPR deletion, also purge caches, the docstore, logs and backups.

**Follow-up:** "How do you stop duplicates?" Deterministic ids (hash of doc_id + position or content) make re-runs upserts. Random UUIDs on every run duplicate the index.

---

<a name="q18"></a>
## Q18. (Medium) How do you choose an embedding model and a vector database for a project?
> 🏢 **Asked at:** **Cognizant** (Full Stack AI Engineer interview) · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain Models · Q13](../LangChain%20LangGraph/04_Models_and_Structured_Output.md#q13), [LangChain RAG · Q6](../LangChain%20LangGraph/06_RAG.md#q6)

**Answer:** Both are chosen by **constraints first, then measurement on my own data**. For the **embedding model**: language and domain, max input length versus my chunk size, dimensions (storage and speed), hosting and data-privacy rules (API vs self-hosted), cost and throughput. I use the MTEB retrieval leaderboard only to shortlist 3–4 models, then pick by recall@k and MRR on my golden set. For the **vector DB**: scale now and in a year, filtering needs (tenant, ACL, dates), hybrid search, latency target, and who operates it. If we already run Postgres at moderate scale, pgvector is often the right answer.

**Embedding model checklist:**

| Criterion | Question to ask |
|---|---|
| Quality | Recall@k / MRR on *our* questions, not just the MTEB rank |
| Language | English only, or multilingual / cross-lingual? |
| Domain | Legal, finance, code, medical jargon? |
| Max tokens | ≥ chunk size? (otherwise silent truncation) |
| Dimensions | 384 / 768 / 1,024 / 3,072 → storage and RAM; Matryoshka models can be truncated |
| Hosting | Can data leave our network? → self-hosted (bge, e5, nomic) vs API (OpenAI, Cohere, Voyage, Gemini) |
| Cost / throughput | Price per 1M tokens, or GPU cost to embed the whole corpus |
| Query/document prefixes | Does it need them? ([Q23](#q23)) |

**Vector DB checklist:**

| Need | Pick |
|---|---|
| Already on Postgres, up to a few million vectors, joins with app data | pgvector |
| Rich filters, native hybrid, quantization, self-hosted | Qdrant / Weaviate |
| Billions of vectors, distributed | Milvus |
| Fully managed, no ops team | Pinecone or managed Qdrant/Weaviate |
| Prototype | Chroma or FAISS |

**Process:** shortlist → embed a sample (for example 10K chunks) with each model → run the golden set → compare quality per cost → load-test the chosen DB at expected size and QPS with filters on.

**Gotcha:** Changing the embedding model later means re-embedding everything. Store the raw chunk text and the model name/version in metadata so a re-embed is a batch job, not a re-ingestion.

**Tie to your project (P2):** "In FinSight I compared two embedding models, including the local bge-small, on FinanceBench before choosing."

---

<a name="q19"></a>
## Q19. (Hard) How do you process documents containing images, charts and graphs for a RAG system?
> 🏢 **Asked at:** **Deloitte India** (AI/ML Engineer interview) · 📅 2026-11-28 · 🔗 **Master ref:** [LangChain RAG · Q15](../LangChain%20LangGraph/06_RAG.md#q15), [LangChain Models · Q14](../LangChain%20LangGraph/04_Models_and_Structured_Output.md#q14)

**Answer:** Text embeddings can't see pixels, so visual content must be made searchable. There are three approaches. **1. Convert to text (default):** a layout-aware parser extracts each image; OCR captures any text inside it; a vision LLM writes a detailed description (chart type, title, axes, series, key values, trend). I embed that description, keep the image path and page in metadata, and at answer time pass the description, and if needed the original image, to a multimodal LLM. **2. Extract the data:** turn charts into tables and keep tables as Markdown, so numbers are exact and searchable. **3. Multimodal retrieval:** embed page images directly (CLIP-style or ColPali-style models) when the layout itself carries meaning, as in slides and infographics. All captioning runs once at ingestion, not per query.

```text
PDF ─► layout parser (Docling / Unstructured / PyMuPDF)
        ├─ text blocks  ─► structure-aware chunks ─────────────────────────┐
        ├─ tables       ─► Markdown table + short summary ──────────────────┤─► embed ─► vector DB
        └─ images/charts ─► OCR + vision-LLM description (+ data table) ───┘      (metadata: page,
                                                                                  figure_id, image_path)
query ─► retrieve description/table ─► LLM gets text (+ original image if multimodal) ─► cites page/figure
```

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Describe with a vision LLM | Works with any text retriever; cheap at query time | Description can misread values | Most enterprise PDFs |
| Chart → table | Exact numbers, good for "what was X in 2022" | Not all charts have readable data | Financial / analytics reports |
| Page-image embeddings (ColPali-style) | No OCR or parsing pipeline; keeps layout | More storage, newer tooling | Slides, scanned forms, infographics |

**Code: describe a chart at ingestion**
```python
import base64

from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama

vlm = ChatOllama(model="llama3.2-vision", temperature=0)   # any vision-capable model

def describe_chart(png_path: str) -> str:
    with open(png_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    msg = HumanMessage(content=[
        {"type": "text", "text": "Describe this figure for search: title, chart type, axes and units, "
                                 "series, key values, main trend. Write 'unreadable' instead of guessing numbers."},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
    ])
    return vlm.invoke(msg).content
```

**Gotcha:** Vision models misread chart values. Label extracted values as "read from chart", prefer the underlying table when the document has one, and spot-check descriptions on a sample.

**Follow-up:** "How do you cite it?" Store `page` and `figure_id`; the UI shows the cropped figure next to the answer.

---

<a name="q20"></a>
## Q20. (Easy) Why do you need a vector database in a RAG architecture?
> 🏢 **Asked at:** **Wipro** (AI/ML Engineer interview) · 📅 2026-11-28 · 🔗 **Master ref:** [LangChain RAG · Q5](../LangChain%20LangGraph/06_RAG.md#q5), [LangChain RAG · Q6](../LangChain%20LangGraph/06_RAG.md#q6)

**Answer:** RAG retrieval means "find the chunks closest **in meaning** to this question", which is a **nearest-neighbour search over embeddings**. A normal database index (B-tree) can find equal or sorted values, not "most similar 768-number vectors". A vector database gives four things: an **ANN index** (HNSW, IVF) that finds the top-k among millions of vectors in milliseconds instead of comparing with all of them; **metadata filtering** combined with similarity (tenant, ACL, year); **CRUD and persistence** for continuous updates; and **scaling** (replicas, sharding, quantization), often with built-in hybrid search. Honest nuance: you need *vector search*, not necessarily a separate database. For a few thousand chunks an in-memory FAISS index works, and on Postgres, pgvector is often enough.

**Why brute force doesn't scale:**
```text
Exact search cost per query = N × d multiply-adds
N = 10,000,000 chunks, d = 768  →  7.7 billion operations per query
HNSW visits only a few thousand vectors  →  single-digit milliseconds
```

| Option | Scale | Notes |
|---|---|---|
| NumPy / FAISS in memory | Up to ~1M, single process | No persistence, filters or concurrency by default |
| pgvector | Up to a few million (more with tuning) | SQL joins, transactions, one less system |
| Dedicated vector DB | Millions to billions | Filters, hybrid, quantization, replication |

**Follow-up:** "How is it different from PostgreSQL?" See [Q27](#q27): similarity ranking vs exact match.

---

<a name="q21"></a>
## Q21. (Medium) A chatbot has given an answer. How do you know it is correct and complete?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** [LangChain RAG · Q11](../LangChain%20LangGraph/06_RAG.md#q11), [LangChain Evaluation · Q4](../LangChain%20LangGraph/12_LangSmith_and_Evaluation.md#q4)

**Answer:** I split "correct and complete" into three checks. **Grounded:** is every claim supported by the retrieved context? Checked at runtime by verifying citations and running a claim-level groundedness check. **Correct:** does it match the truth? Checked offline against reference answers in a golden set, because at runtime there is no ground truth. **Complete:** does it answer every part of the question and use all the relevant evidence? Checked by decomposing the question into required parts or key facts and verifying each is covered. Online, user feedback and expert review of a sample close the loop.

| Check | Runtime (every answer) | Offline (golden set) |
|---|---|---|
| Grounded / faithful | Citation ids exist and support the sentence; LLM judge or NLI per claim | Faithfulness score |
| Correct | Not knowable directly; proxies: abstain on low retrieval scores | Compare with reference answer (key facts, numbers) |
| Complete | Question decomposed into parts; judge checks each is addressed | Key-fact coverage, context recall |
| Relevant | Answer-relevance check (does it address the question?) | Answer relevance score |

**Formulas:**
```text
faithfulness  = supported claims / total claims in the answer
completeness  = required facts covered / required facts for the question
Example: "What were revenue and operating margin in FY2022?"
         Answer gives revenue only, correctly cited → faithfulness 1.0, completeness 0.5 → incomplete
```

**Runtime pattern:** structured output `{answer, citations[], parts_answered[]}` → verify citation ids in code → a small judge model checks each claim against its cited chunk → if a part is missing, retrieve again for that part or tell the user what wasn't found.

**Gotcha:** An answer can be 100% faithful and still wrong if the retrieved document is outdated. Freshness and version metadata are part of correctness.

---

<a name="q22"></a>
## Q22. (Hard) If your retriever misses a relevant chunk because it ranks below the top-k, how do you detect and fix the incomplete answer?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** [LangChain RAG · Q19](../LangChain%20LangGraph/06_RAG.md#q19), [LangChain RAG · Q9](../LangChain%20LangGraph/06_RAG.md#q9)

**Answer:** **Detect offline** by logging the gold chunk's rank up to k = 50 on the golden set and plotting recall@k against k. If recall keeps rising past my k, relevant chunks are being cut off. **Detect online** with a completeness check (each part of the question covered?), by flagging multi-part or "list all" questions, and by watching reranker scores near the cut-off. **Fix** by retrieving wide and reranking down (50 → 5), using a dynamic k based on a score threshold, decomposing multi-part questions so each part gets its own top-k, removing near-duplicate chunks that crowd out others (MMR or dedupe), and using parent-document retrieval for context that sits next to the hit. For exhaustive questions ("list all risk factors"), top-k retrieval is the wrong tool; use structured extraction or map-reduce over the whole document.

**Detecting it:**
```text
Recall@k on the golden set (illustrative):
k:          3     5     10    20    50
recall:   0.48  0.55  0.66  0.74  0.80
→ at k = 5, ~25 points of reachable recall are below the cut-off → retrieve 30–50, rerank to 5
```

| Cause | Sign | Fix |
|---|---|---|
| k too small for the question | Multi-part question, one part unanswered | Query decomposition; per-part retrieval |
| Duplicates crowd the top-k | Top 5 are near-identical paragraphs | MMR (`search_type="mmr"`), dedupe at ingestion |
| Weak ranking | Gold chunk at rank 8–30 | Cross-encoder rerank over a wide candidate set |
| Answer spread over adjacent chunks | Hit chunk has half the answer | Parent-document / neighbour expansion |
| Exhaustive question | "List all…", "how many…" | Extract to a table/SQL, or map-reduce over all chunks |

**Dynamic k (code):**
```python
def select_chunks(question, candidates, reranker, threshold=0.3, k_min=2, k_max=8):
    scored = sorted(zip(candidates, reranker.predict([(question, c.page_content) for c in candidates])),
                    key=lambda x: -x[1])
    keep = [c for c, s in scored if s >= threshold][:k_max]
    return keep if len(keep) >= k_min else [c for c, _ in scored[:k_min]]
```

**Gotcha:** Raising k blindly adds distractors and cost, and buries the right chunk in the middle of the prompt. Widen the *candidate* k, keep the *final* k small.

---

<a name="q23"></a>
## Q23. (Medium) Why do some embedding models need different prefixes or input types for queries versus documents?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** New (only here)

**Answer:** Because retrieval is **asymmetric**: a query is a short question, a document is a long statement that answers it. They look different, and we want the query vector to land near the **passages that answer it**, not near other text that *looks like* the question. Models such as E5, nomic-embed, BGE, Cohere, Voyage and Gemini were trained with a **role marker** on each side ("query: …" / "passage: …", or an `input_type` parameter), so one encoder learns two modes. If you skip the marker, or use the wrong one, the input doesn't match what the model saw in training and recall drops, sometimes a lot. The rule: use exactly the convention the model card specifies, the same way at index time and query time.

| Model | Query side | Document side |
|---|---|---|
| E5 (`intfloat/e5-*`) | `"query: "` | `"passage: "` (symmetric tasks: `"query: "` on both) |
| nomic-embed-text | `"search_query: "` | `"search_document: "` |
| BGE v1.5 (English) | Optional instruction `"Represent this sentence for searching relevant passages: "` | No prefix |
| Cohere Embed v3+ | `input_type="search_query"` | `input_type="search_document"` |
| Voyage | `input_type="query"` | `input_type="document"` |
| Gemini embeddings | `task_type="RETRIEVAL_QUERY"` | `task_type="RETRIEVAL_DOCUMENT"` |
| OpenAI text-embedding-3 | None | None |

**Example:** Query "what is the refund window?" Without a prefix it may sit closest to an FAQ *heading* "What is the refund window?" that has no answer text; with the query prefix it moves toward the paragraph "Customers can return items within 30 days…".

**Code:**
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("intfloat/e5-base-v2")
doc_vecs = model.encode([f"passage: {c}" for c in chunks], normalize_embeddings=True)
q_vec = model.encode("query: what is the refund window?", normalize_embeddings=True)
scores = doc_vecs @ q_vec
```

**Gotcha:** Wrappers don't always add prefixes for you. With `OllamaEmbeddings` and nomic-embed-text, you must add `search_document: ` / `search_query: ` yourself. Changing the convention later means re-embedding the corpus.

---

<a name="q24"></a>
## Q24. (Hard) How much storage do 100 million chunk vectors need, and how would you reduce it?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** New (only here; the storage formula is in [LangChain RAG · Q3](../LangChain%20LangGraph/06_RAG.md#q3))

**Answer:** Raw vector storage is **N × dimensions × bytes per value**. 100M vectors × 768 dims × 4 bytes (float32) = **307 GB**, before index overhead, metadata, chunk text and replicas. HNSW links add roughly 2M × 4 bytes per vector (about 13 GB at M = 16), and the chunk text (about 2 KB each) adds ~200 GB if stored in the DB. To reduce it: **quantise** (int8 = 4× smaller, binary = 32× smaller, with rescoring), **use fewer dimensions** (Matryoshka models can be truncated to 256), **keep full vectors on SSD and only compressed ones in RAM**, **store the text outside** the vector DB, and **index fewer vectors** (dedupe boilerplate, avoid tiny chunks).

**Formula and table:**
```text
bytes = N × d × bytes_per_value
100,000,000 × 768 × 4 = 307,200,000,000 B ≈ 307 GB
HNSW layer-0 links ≈ N × 2M × 4 B = 100M × 32 × 4 = 12.8 GB   (M = 16)
```

| Dimensions | float32 | float16 | int8 | binary (1 bit) |
|---|---|---|---|---|
| 384 | 154 GB | 77 GB | 38 GB | 4.8 GB |
| 768 | 307 GB | 154 GB | 77 GB | 9.6 GB |
| 1,536 | 614 GB | 307 GB | 154 GB | 19.2 GB |

**Reduction levers:**

| Lever | Saving | Cost |
|---|---|---|
| Scalar int8 quantisation | 4× | ~1% recall loss, fixed by rescoring the top candidates |
| Binary quantisation | 32× | Bigger recall loss; needs oversampling + rescoring with full vectors; works best with high-dim models |
| Product quantisation (PQ) | 8–64× | Training step, recall loss |
| Fewer dimensions (Matryoshka, `dimensions=256` in text-embedding-3) | 3× (768 → 256) | Small quality loss; measure it |
| Full vectors on SSD, quantised in RAM (Qdrant `on_disk`, DiskANN) | RAM ≈ quantised size | Slightly higher latency |
| Text and metadata in object storage / Postgres | ~200 GB out of the vector DB | One extra lookup by id |
| Dedupe and drop junk chunks | Proportional | Ingestion work |

**Worked design:** binary vectors in RAM (9.6 GB) to find the top 200 candidates → rescore them with float32 vectors from SSD (307 GB) → return the top 10. RAM goes from 307 GB to ~10 GB plus graph.

**Code (Qdrant: int8 in RAM, originals on disk, rescoring):**
```python
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")
client.create_collection(
    collection_name="chunks",
    vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE, on_disk=True),
    quantization_config=models.ScalarQuantization(
        scalar=models.ScalarQuantizationConfig(type=models.ScalarType.INT8, always_ram=True),
    ),
)
hits = client.query_points(
    collection_name="chunks", query=query_vector, limit=10,
    search_params=models.SearchParams(
        quantization=models.QuantizationSearchParams(rescore=True, oversampling=2.0),
    ),
)
```

**Gotcha:** Multiply the final number by the replication factor (usually 2–3×) for high availability.

---

<a name="q25"></a>
## Q25. (Hard) When and how should you fine-tune an embedding model?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** New (only here)

**Answer:** **When:** after the cheaper fixes (better chunking, hybrid search, a reranker, query rewriting) and retrieval is still weak **because of domain language**: internal product names, acronyms, legal or medical jargon, or cases where "similar" in general English is not "relevant" in your domain. You also need enough query–passage pairs and the budget to re-embed the corpus. **How:** build (query, relevant passage) pairs from logs, expert labels or LLM-generated questions; mine **hard negatives** with the current retriever; train with a **contrastive loss** (MultipleNegativesRankingLoss / InfoNCE); evaluate on held-out **real** queries against the baseline; then re-embed the corpus and switch indexes blue/green. Often fine-tuning the **reranker** gives most of the gain without any re-indexing, so I try that first.

**Steps:**

| Step | Detail |
|---|---|
| 1. Data | 1K–10K+ (query, positive) pairs *(illustrative)*: query logs + clicks, expert labels, or an LLM writing 2–3 questions per chunk |
| 2. Hard negatives | Top results from the current retriever that are *not* the positive; check they aren't unlabeled positives |
| 3. Loss | MultipleNegativesRankingLoss: other positives in the batch act as negatives, so larger batches help |
| 4. Train | Small base model (bge-small, e5-base), 1–3 epochs, low learning rate |
| 5. Evaluate | Recall@k / MRR on held-out real queries, split **by document** (no leakage); check a general benchmark for regressions |
| 6. Deploy | Re-embed corpus into a new collection, run evals, switch the alias, keep the old one for rollback |

**Loss (InfoNCE):**
```text
L = −log( exp(s(q, p⁺)/τ) / Σ_j exp(s(q, p_j)/τ) )
s = cosine similarity, p⁺ = the correct passage, p_j = all passages in the batch, τ = temperature (≈ 0.05)
Training raises s(q, p⁺) and lowers s(q, negatives): it reshapes the space around YOUR notion of relevance.
```

**Code (sentence-transformers v3+):**
```python
from datasets import Dataset
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, losses

model = SentenceTransformer("BAAI/bge-small-en-v1.5")
train = Dataset.from_dict({
    "anchor": ["What is the notice period for contractors?", "How do I reset my VPN token?"],
    "positive": ["Contractors must give 15 days' notice ...", "To reset the VPN token, open ..."],
})
loss = losses.MultipleNegativesRankingLoss(model)
trainer = SentenceTransformerTrainer(model=model, train_dataset=train, loss=loss)
trainer.train()
model.save_pretrained("bge-small-hr-finetuned")
```

**Cheaper alternatives:** fine-tune the cross-encoder reranker (no re-indexing); train a small **linear adapter on query embeddings only** (documents stay as they are); or simply switch to a stronger off-the-shelf model.

**Gotcha:** Evaluating on synthetic questions generated from the same chunks you trained on gives inflated scores. Hold out whole documents and use real queries.

---

<a name="q26"></a>
## Q26. (Medium) When is naive RAG enough, and when should you move to Corrective RAG, Self-RAG or Agentic RAG?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** [LangChain RAG · Q14](../LangChain%20LangGraph/06_RAG.md#q14)

**Answer:** **Naive RAG** (retrieve once, then generate) is enough when questions are single-hop, the knowledge base is clean and in one place, and latency matters; with hybrid search and a reranker it covers most FAQ and policy bots. I move up **only when the eval shows a specific failure**. **Corrective RAG** adds a grader after retrieval: if the documents aren't relevant, it rewrites the query or searches another source. **Self-RAG** makes the model decide *whether* to retrieve and critique its own answer (is it relevant, supported, useful?) before returning. **Agentic RAG** gives an LLM agent retrieval tools over several sources and lets it plan multi-step searches. Each step adds LLM calls, latency, cost and evaluation difficulty.

| Pattern | Flow | Fixes | Cost |
|---|---|---|---|
| Naive / advanced RAG | retrieve → (rerank) → generate | Most single-hop Q&A | 1 LLM call |
| Corrective RAG (CRAG) | retrieve → **grade docs** → if poor: rewrite / web search → generate | Irrelevant retrievals, vague queries | +1–3 calls |
| Self-RAG | decide to retrieve? → generate → **critique** (relevant? supported? useful?) → retry | Unneeded retrieval, ungrounded answers | +2–4 calls |
| Agentic RAG | agent plans → calls tools (vector search, SQL, web) in a loop → answers | Multi-hop, multi-source, comparisons | Unbounded; cap steps |

**Decision guide:**

| Failure seen in eval | Move to |
|---|---|
| Retrieved docs often irrelevant | Corrective RAG (grade + rewrite) |
| Answers not supported by the docs | Self-RAG-style groundedness check + retry |
| Simple chit-chat triggers pointless retrieval | Router (adaptive RAG) |
| Questions need several lookups or sources ("compare A's and B's policy") | Agentic RAG |

**Note on the papers:** Self-RAG (2023) trains the model to emit "reflection tokens"; in practice teams implement the same idea with LangGraph nodes that call a small grader model. CRAG (2024) adds a retrieval evaluator that triggers corrective actions such as web search.

**Follow-up:** "Which would you start with?" Corrective RAG: it is a fixed graph I design, so it is predictable and testable. Agentic RAG is the last step, with a step cap and trajectory evaluation.

**Gotcha:** Agentic loops multiply latency 2–5× and make failures harder to reproduce. Cap attempts, use a small fast grader model, and trace every branch.

---

<a name="q27"></a>
## Q27. (Medium) When would you use a vector database like Pinecone or Weaviate instead of a relational database like PostgreSQL, and what changes about the query model?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** [LangChain RAG · Q6](../LangChain%20LangGraph/06_RAG.md#q6)

**Answer:** The **query model changes from exact matching to similarity ranking**. A relational query says "return **all** rows where these conditions are true": deterministic, complete, with joins and transactions. A vector query says "return the **k nearest** items to this vector": ranked, approximate (ANN can miss a true neighbour), and it **always returns k results even if none is relevant**, so you need score thresholds. Filters interact with the ANN index, so very selective filters can return fewer or worse results. I choose a dedicated vector DB (Pinecone, Weaviate, Qdrant) for tens of millions of vectors, high QPS, native hybrid search, quantization and multi-tenancy at scale. I stay on **Postgres with pgvector** when I already run Postgres, the scale is moderate and I need joins with business data, transactions or row-level security.

| | Relational (SQL) | Vector DB |
|---|---|---|
| Question | "Which rows match?" | "Which items are most similar?" |
| Result | All matches, exact | Top-k, ranked, approximate |
| Empty result | Yes, when nothing matches | Never; needs a score threshold |
| Index | B-tree, hash | HNSW, IVF, DiskANN |
| Joins / transactions | Yes | Limited or none |
| Consistency | Strong | Often eventual (new vectors searchable after a short delay) |
| Scale-out for vectors | Vertical, harder | Sharding, replicas, quantization built in |

**pgvector query (both models in one statement):**
```sql
SELECT id, content, 1 - (embedding <=> :query_vec) AS cosine_similarity
FROM chunks
WHERE tenant_id = :tenant AND fiscal_year = 2022          -- exact relational filter
ORDER BY embedding <=> :query_vec                         -- similarity ranking (<=> = cosine distance)
LIMIT 5;
-- index: CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
```

**When to move off Postgres:** more than roughly 10–50M vectors, p95 latency targets that pgvector can't meet with filters, need for native hybrid/sparse vectors, or the vector load starts hurting the transactional database.

**Gotcha:** With an HNSW index and a selective `WHERE`, pgvector can return **fewer than k rows**, because the index finds `ef_search` candidates first and then filters. pgvector 0.8+ adds iterative index scans (`hnsw.iterative_scan`) to fix this; otherwise raise `hnsw.ef_search`.

---

<a name="q28"></a>
## Q28. (Easy) Why do we need a reranker in a RAG pipeline?
> 🏢 **Asked at:** General · 📅 2026-11-30 · 🔗 **Master ref:** [LangChain RAG · Q9](../LangChain%20LangGraph/06_RAG.md#q9)

**Answer:** Because first-stage retrieval is built for **speed and recall**, not precision. An embedding model squeezes each chunk into one vector *before* it sees the question, so its ranking is approximate, and the best chunk often sits at rank 10–30. A **reranker** (a cross-encoder) reads the question and each candidate **together** and scores real relevance, so we can retrieve wide (top 30–50) and send only the best 3–8 to the LLM. The result is better answers, fewer distractors that cause hallucinations, and fewer prompt tokens. It costs roughly 100–300 ms *(illustrative)* for 30 candidates.

```text
question ─► hybrid search: top 30 (fast, recall) ─► cross-encoder: score 30 pairs (precise) ─► top 5 ─► LLM
```

**Example:** For "What is the parental leave for adoptive parents?", vector search ranks the general "parental leave" page first and the "adoption" clause at rank 12. The reranker reads both with the question and moves the adoption clause to rank 1.

**Options:** Cohere Rerank or Voyage rerank (hosted), bge-reranker or ms-marco MiniLM (self-hosted), FlashRank (CPU, light), or an LLM as a listwise reranker (most accurate, slowest).

**Measure it:** MRR and precision@5 should go up; recall@30 can't change, because the reranker only reorders what stage 1 found.

**Gotcha:** A reranker can't fix recall. If the right chunk isn't in the candidate set, fix retrieval first. See [bi-encoder vs cross-encoder](#q9).

---

<a name="q29"></a>
## Q29. (Medium) When would you use query transformation in a RAG pipeline?
> 🏢 **Asked at:** General · 📅 2026-11-30 · 🔗 **Master ref:** [LangChain RAG · Q13](../LangChain%20LangGraph/06_RAG.md#q13)

**Answer:** When the user's question is **not a good search query**. That happens in five common cases: **follow-up questions** in a chat ("and what about 2023?") need rewriting into a standalone query using the history; **vocabulary mismatch** (user words differ from document words) needs multi-query or HyDE; **multi-part or comparison questions** need decomposition into sub-queries; **filters hidden in text** ("Q3 2024 sales in India") need extraction into metadata filters (self-query); and **overly specific questions** benefit from a step-back query for background. Each transformation adds an LLM call, so I use a small fast model, apply it only when a router says it's needed, and keep it only if the eval shows a recall gain.

| Technique | Problem it fixes | Example |
|---|---|---|
| Standalone rewrite (condense) | Follow-ups lose context | "What about 2023?" → "What was the leave policy change in 2023?" |
| Multi-query | Vocabulary mismatch | 3–5 paraphrases, union of results |
| HyDE | Short question vs long documents | Embed a hypothetical answer instead of the question |
| Decomposition | Multi-hop / comparison | "Compare policy A and B" → two queries |
| Step-back | Question too specific | "Why did X fail on date Y?" → also "How does X work?" |
| Self-query (filter extraction) | Filters in natural language | `{year: 2024, region: "India"}` + query "sales" |
| Routing | Several indexes or sources | HR question → HR index; numbers → SQL |

**Code: one structured planning call (rewrite + split + filters)**
```python
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

class SearchPlan(BaseModel):
    queries: list[str] = Field(description="1-3 standalone search queries")
    fiscal_year: int | None = None
    region: str | None = None

prompt = ChatPromptTemplate.from_messages([
    ("system", "Rewrite the latest user question into standalone search queries. "
               "Resolve pronouns from the chat history. Split multi-part questions. Extract filters."),
    ("placeholder", "{history}"),
    ("human", "{question}"),
])
planner = prompt | llm.with_structured_output(SearchPlan)
plan = planner.invoke({"history": history, "question": "And what about 2023 in India?"})
```

**Gotcha:** Rewriting can drift from what the user meant. Keep the original question too (search with both), and always pass the **original** question to the final answer prompt.

---

<a name="q30"></a>
## Q30. (Medium) Why do embeddings work?
> 🏢 **Asked at:** General · 📅 2026-11-30 · 🔗 **Master ref:** [LangChain Models · Q13](../LangChain%20LangGraph/04_Models_and_Structured_Output.md#q13)

**Answer:** Three ideas. **1. Distributional hypothesis:** words and sentences that appear in similar contexts have similar meanings, so meaning can be learned from huge amounts of text. **2. Contrastive training:** retrieval embedding models are trained on hundreds of millions of related pairs (question–answer, title–body, query–clicked result) with a loss that **pulls related pairs together and pushes unrelated ones apart**. After training, distance in the vector space *is* the learned notion of relatedness. **3. A transformer encoder** turns each token into a context-dependent vector ("bank" in "river bank" vs "bank loan") and pools them into one vector for the whole text. High-dimensional space has room for many independent "features" (topic, intent, entity type), and cosine similarity measures how many of them two texts share.

**The training objective (InfoNCE):**
```text
L = −log( exp(s(q, p⁺)/τ) / Σ_j exp(s(q, p_j)/τ) )

Worked example, τ = 0.05: s(q, p⁺) = 0.80, negatives 0.30 and 0.10
exp(16) ≈ 8,886,000   exp(6) ≈ 403   exp(2) ≈ 7.4
p(correct) = 8,886,000 / 8,886,410 ≈ 0.99995  →  loss ≈ 0.00005  (already well separated)
If a negative scored 0.85 instead, p(correct) drops below 0.5 and the gradient pushes the vectors apart.
```

**Where embeddings fail (and what to add):**

| Weakness | Example | Fix |
|---|---|---|
| Negation | "approved" ≈ "not approved" | Reranker, LLM check |
| Exact numbers and IDs | "ERR-4031" ≈ "ERR-4032" | BM25 / hybrid ([Q10](#q10)) |
| Rare domain jargon | Internal product names | Hybrid, fine-tuning ([Q25](#q25)) |
| Long, multi-topic text | One vector averages many topics | Smaller, focused chunks |
| Asymmetric inputs | Short query vs long passage | Query/document prefixes ([Q23](#q23)) |

**Simple version:** The model learns a map where things people treat as related end up close together. Search becomes "find what is near this point on the map".

**Follow-up:** "Why cosine and not Euclidean?" Most models are trained with cosine similarity, so direction carries meaning and length doesn't. With normalised vectors, cosine, dot product and Euclidean distance give the same ranking.

---

<a name="q31"></a>
## Q31. (Medium) What document chunking strategies exist, and how do you choose one for a given use case?
> 🏢 **Asked at:** **Cognizant India** (AI/ML Engineer interview) · 📅 2026-12-02 · 🔗 **Master ref:** [LangChain RAG · Q3](../LangChain%20LangGraph/06_RAG.md#q3)

**Answer:** The main strategies are **fixed-size**, **recursive** (split on paragraphs, then sentences, then words until it fits; the usual baseline), **structure-aware** (by headings, sections, pages or HTML tags), **semantic** (break where meaning shifts, measured by embedding similarity between sentences), **document-specific** (one Q&A pair, one function, one table, one slide per chunk) and **hierarchical / parent-child** (search small chunks, return the bigger section). **Contextual chunking** adds a short header or an LLM-written summary of the surrounding document to each chunk before embedding. I choose from the **document structure** and the **question type**, start with structure-aware or recursive, and confirm with recall@k on a golden set. Size and overlap are tuned separately ([Q4](#q4)).

| Strategy | Good for | Weakness |
|---|---|---|
| Fixed-size | Logs, baselines | Cuts sentences and tables |
| Recursive | General prose, mixed content | Ignores document structure |
| Structure-aware (headers, sections, pages) | Policies, manuals, reports, Markdown/HTML | Very uneven section sizes → combine with recursive |
| Semantic | Long unstructured text with topic shifts | Slower, unpredictable sizes, extra embedding cost |
| Document-specific | FAQs, code, tables, slides, emails | Needs a parser per format |
| Parent-child (small-to-big) | Precise search plus enough context for the LLM | More storage, two stores |
| Contextual chunk headers / summaries | Chunks that lose meaning alone ("it rose 12%") | Extra LLM cost at ingestion (summaries) |

**Choosing by use case:**

| Use case | Strategy |
|---|---|
| FAQ / support knowledge base | One Q&A pair per chunk |
| HR / legal policies | Section-aware with clause numbers and section titles in the chunk |
| Financial reports (10-K) | Page- or section-aware, tables kept whole, parent-child |
| Code repository | By function or class (AST-based), with file path in metadata |
| Chat transcripts, emails | By message or thread |
| Research papers | Section-aware + parent-child |
| Unknown mixed documents | Recursive, 300–500 tokens, 10–15% overlap as a baseline |

**Code: structure-aware then recursive (the common combination)**
```python
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

headers = [("#", "h1"), ("##", "h2"), ("###", "h3")]
sections = MarkdownHeaderTextSplitter(headers_to_split_on=headers).split_text(markdown_text)
splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(sections)      # header values are kept in metadata["h1"], ["h2"], ...
```
Semantic chunking is available as `SemanticChunker` in `langchain_experimental.text_splitter`.

**Gotcha:** Don't pick semantic chunking because it sounds advanced. On many benchmarks a well-tuned recursive or structure-aware splitter does as well, at a fraction of the cost. Measure.

**Tie to your project (P2):** "On FinanceBench I compared four chunking strategies; page-level labels pushed me toward structure-aware chunks." \[Fill: the four strategies and the winner.\]

---

<a name="q32"></a>
## Q32. (Hard) A RAG application's performance has dropped over time. How would you troubleshoot it?
> 🏢 **Asked at:** **PwC** (GenAI Engineer interview) · 📅 2026-12-02 · 🔗 **Master ref:** [LangChain System Design · Q5](../LangChain%20LangGraph/14_System_Design.md#q5), [LangChain RAG · Q17](../LangChain%20LangGraph/06_RAG.md#q17)

**Answer:** First I make "dropped" concrete: **which metric** (accuracy, user rating, latency, cost), **since when**, and **for which slice** of users or questions. Then one experiment splits the problem: **re-run the fixed golden set on today's system.** If golden-set scores also dropped, **the system changed**: a model or provider version, a prompt, an embedding model mismatch, index settings, or a parser upgrade, so I diff deployments and configs around that date. If the golden set is still fine but production got worse, **the world changed**: new documents aren't ingested or old versions compete with new ones, the corpus grew and brought more distractors, or users now ask new kinds of questions. I fix the cause, then add monitoring so it is caught early next time.

```text
                    re-run golden set
                   /                 \
           scores dropped        scores stable
           (system changed)      (data or queries changed)
           ├ model/provider update     ├ ingestion broken → index stale (check index lag)
           ├ prompt / config change    ├ duplicates / old versions outrank new docs
           ├ embedding model mismatch  ├ corpus grew 10× → more distractors at the same k
           ├ index params, quantization├ new topics / phrasing (query drift)
           └ parser / library upgrade  └ new user group, language or document format
```

| Signal to check | What it suggests |
|---|---|
| Index lag, ingestion error count | Sync jobs failing → stale answers |
| Mix of `embedding_model` values in chunk metadata | Some chunks embedded with a different model → not comparable |
| Average top reranker score over time | Falling = retrieval getting weaker (data or query drift) |
| "I don't know" rate by topic | New topics with no content → content gap |
| Duplicate / version count per document | Old versions competing → filter by latest version |
| Provider model version in traces | Silent model update changed behaviour |
| p95 latency by stage | Index degradation, bigger prompts, provider slowdown |

**Fix and prevent:**
- Pin model versions; record model, prompt and index versions in every trace.
- Store the embedding model name in chunk metadata; re-embed with blue/green when it changes.
- Keep only the latest document version searchable (or filter by `is_latest`).
- Schedule the golden-set eval (nightly or weekly) and alert on drops; refresh the set from recent production questions every month.
- Alert on index lag and ingestion failures.

**Gotcha:** Corpus growth alone lowers precision: 10× more documents means more near-matches competing for the same top-k, even with no code change. Re-tune k, filters and reranking as the corpus grows.

---

<a name="q33"></a>
## Q33. (Medium) If retrieval is correct but the LLM still hallucinates, what would you investigate?
> 🏢 **Asked at:** Interview (AI Engineer interview; company not named) · 📅 2026-12-02 · 🔗 **Master ref:** [LangChain RAG · Q16](../LangChain%20LangGraph/06_RAG.md#q16)

**Answer:** First I **confirm the right chunk actually reached the final prompt**, because truncation, the token budget or broken formatting often drops it after retrieval. If it's there, I investigate why the model didn't use it: **position** (lost in the middle of a long context), **distractors and conflicts** (many chunks, or an old version that disagrees), **a weak prompt** that doesn't force grounding or allow "I don't know", **knowledge conflict** (the model trusts what it memorised over the context), **reasoning or arithmetic** the model can't do reliably, an **ambiguous chunk** (pronouns, missing headers, a table without column names), or simply a **model that is too small** for the context length. I check each cause in the trace, fix it, and confirm with a claim-level faithfulness score.

| Cause | How to check | Fix |
|---|---|---|
| Chunk not in the final prompt | Inspect the exact prompt in the trace | Fix the token budget, ordering, formatting |
| Lost in the middle | Gold chunk at position 6 of 10 | Fewer chunks; best chunks first (or first and last) |
| Distractors / conflicting versions | Several chunks with different numbers | Rerank, dedupe, filter to the latest version, show dates |
| Prompt doesn't enforce grounding | No "only from context" or "I don't know" rule | Strict prompt, citations per sentence |
| Knowledge conflict | Answer matches public or old knowledge, not the doc | "The context overrides your knowledge"; include document dates |
| Arithmetic / multi-step reasoning | Wrong totals or percentages | Compute with a tool (Python), the LLM explains |
| Ambiguous chunk | Chunk reads "it rose 12%" with no subject | Contextual chunk headers, keep table headers |
| Model too weak / context too long | Fails more as context grows | Bigger model for the answer step, shorter context |
| High temperature | Answers vary between runs | Temperature 0–0.3 |

**Prompt layout that helps:**
```text
[System rules: answer only from context, cite [n], say "I don't know" if missing]
[Context: chunks ordered by rerank score, each with source, date, section header]
[Question]
[Reminder: if the context and your knowledge disagree, the context wins]
```

**Runtime guard:** verify cited chunk ids exist and support the claim; run a groundedness check and regenerate once or abstain when faithfulness is low ([Q21](#q21)).

**Gotcha:** Don't jump to fine-tuning. Almost every case above is fixed by context assembly, prompt rules or a verification step.
