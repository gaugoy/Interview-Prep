# ML System Design — questions reported on LinkedIn
### [← LinkedIn Questions index](./README.md) · [Question Bank](./Question_Bank.md)

ML system design questions that candidates posted on LinkedIn, Glassdoor and Prepfully, synced from the **ML System Design** tab of the tracking sheet. Every answer uses the **same 7-step frame** and a **flowchart**, so you can draw it on a whiteboard and talk through it box by box.

**Each question shows:** 🏢 **Asked at** (company only; "General" when the post names none) · 📅 date added · 🔗 **Master ref** (related question elsewhere in this repo, or "New").

---

## Part 0 — The toolkit (read this first, it works for every design question)

### How to run a 45-minute design interview

| Step | Time | What you do | What to say |
|---|---|---|---|
| 1. Clarify | 2–3 min | Ask 3–5 questions: users, scale, goal, latency, constraints | "Before I design, can I confirm…?" |
| 2. Requirements + numbers | 3–5 min | Functional vs non-functional; QPS, data size, latency budget | "So we need ~X QPS at p99 < Y ms." |
| 3. High-level design (HLD) | 10 min | Draw the boxes and arrows: data in → model → serving → feedback | "Let me draw the big picture first." |
| 4. Low-level design (LLD) | 15 min | Deep dive 2–3 boxes: data schema, features + labels, model, APIs, key algorithm | "The interesting part is X; let me go deeper." |
| 5. Metrics | 5 min | Offline (model) · online (business) · system (latency, cost) | "I'd know it works if…" |
| 6. Scale, failures, trade-offs | 5 min | What breaks, fallbacks, cost, privacy, fairness | "The main trade-off is…" |

**HLD vs LLD in one line each:**
- **HLD (high-level design)** = the boxes, the arrows and the data flow. *What components exist and how data moves.*
- **LLD (low-level design)** = inside one box: tables and fields, API request/response, model features and labels, algorithm, sizing. *How one component actually works.*

### The generic ML system (almost every answer is a version of this)

```text
                 ┌──────────────────────────── OFFLINE (batch, hours/days) ────────────────────────────┐
 app events ──►  │ event logs ─► data lake ─► data validation ─► feature pipeline ─► training ─► evaluation │
 (clicks, txns)  │                                  │                                     │            │
                 │                            feature store (offline)              model registry      │
                 └──────────────────────────────────┼─────────────────────────────────────┼────────────┘
                                                    │ (same feature code)                 │ deploy (canary)
                 ┌──────────────────────────── ONLINE (per request, ms) ──────────────────▼────────────┐
 user request ─► │ API gateway ─► candidate retrieval ─► feature store (online) ─► model serving ─► rules │─► response
                 │                                                                         │ / re-rank   │
                 └─────────────────────────────────────────────────────────────────────────┼─────────────┘
                                                                                           ▼
                                         monitoring (latency, drift, business KPIs) ─► alerts / retrain trigger
                                         impressions + outcomes logged ─► back to the data lake (feedback loop)
```

### Building blocks glossary (name the block, say its job, name one tool)

| Block | Job | Common tools |
|---|---|---|
| Event log / message queue | Durable stream of events between services | Kafka, Kinesis, Pub/Sub, RabbitMQ |
| Stream processor | Real-time aggregates (counts per user in last 5 min) | Flink, Spark Structured Streaming, Kafka Streams |
| Data lake / warehouse | Store all raw history for training and analytics | S3/ADLS + Parquet, Snowflake, BigQuery, Delta Lake |
| Data validation | Catch broken or shifted data before training | Great Expectations, TFDV, custom checks |
| Feature store | Same feature definitions offline (training) and online (serving) | Feast, Tecton, Redis (online) + warehouse (offline) |
| Orchestrator | Schedule and retry pipeline steps | Airflow, Prefect, Dagster, Kubeflow |
| Experiment tracking + registry | Version models with their metrics and data | MLflow, Weights & Biases, SageMaker |
| Model serving | Run the model behind an API, batch or online | FastAPI, BentoML, KServe, Triton, vLLM (LLMs) |
| Candidate retrieval (ANN) | Pick ~1,000 out of millions fast | FAISS, vector DB, two-tower embeddings |
| Ranker | Score the candidates precisely | GBDT (XGBoost/LightGBM), deep ranking model |
| Rules / policy layer | Business rules, hard blocks, diversity | Rules engine, config service |
| Cache | Avoid recomputing hot results | Redis, CDN, in-process LRU |
| A/B testing platform | Prove a new model is better on real users | In-house, Optimizely, Statsig |
| Monitoring | System, data drift, model quality, cost | Prometheus/Grafana, Evidently, LangSmith (LLMs) |
| Human-in-the-loop | Review uncertain cases, create labels | Review queue UI, annotation tool |

### Numbers to remember (rough, for back-of-envelope maths)

| Quantity | Value |
|---|---|
| Seconds in a day | 86,400 ≈ 10⁵ → `QPS = daily requests / 86,400`; peak ≈ 2–10× average |
| Redis lookup | < 1 ms in the same data centre |
| Database indexed query | 1–10 ms |
| ANN vector search | 1–10 ms |
| GBDT model inference | < 1–5 ms per request |
| Small deep model on GPU | 5–20 ms |
| LLM time to first token | 0.2–1 s; then ~30–100 tokens/s *(illustrative, model-dependent)* |
| Cross-region network round trip | 50–150 ms |
| Concurrency (Little's law) | `in-flight requests = QPS × latency` |

**Suggested reading order:** [Q16](#q16) (end-to-end pipeline, the foundation) → [Q1](#q1) (recommender) → [Q4](#q4) (newsfeed) → [Q13](#q13) (fraud) → [Q14](#q14) (financial RAG, your strongest) → [Q10](#q10) (10× traffic) → the rest.

---

## Table of Contents

1. (Hard) [Design a recommender system.](#q1) — **LinkedIn**
2. (Medium) [How would you design a retrieval-based system for handling employee records?](#q2) — **LinkedIn**
3. (Hard) [Design an enterprise chatbot that answers questions from complex PDFs with tables, images, scanned pages and charts.](#q3) — General
4. (Hard) [Design a newsfeed system.](#q4) — **LinkedIn**
5. (Hard) [Design a real-time intrusion-detection pipeline.](#q5) — **LinkedIn**
6. (Hard) [Design a distributed A/B testing framework.](#q6) — **LinkedIn**
7. (Medium) [How would you design a resume-matching and ranking system?](#q7) — **EY**
8. (Hard) [Design an image-generation system (e.g. a Ghibli-style image generator), covering prompt ingestion, model selection, GPU inference, cost control and abuse prevention.](#q8) — **Microsoft**
9. (Hard) [Design a real-time serving path where an LLM call and a recommendation model both feed a single response within a tight latency budget. What would you cache and what would you never cache?](#q9) — **Netflix**
10. (Medium) [In a low-latency, high-throughput AI system, what breaks first at 10x traffic?](#q10) — General
11. (Medium) [Cloud vs on-device inference: how do you weigh the privacy, latency and power trade-offs?](#q11) — **Qualcomm**
12. (Hard) [Design a demand-forecasting system for dark stores.](#q12) — **Amazon**
13. (Hard) [Design a real-time fraud detection system that handles thousands of transactions per second.](#q13) — **JPMorgan Chase**
14. (Medium) [Design an AI-powered financial research assistant using RAG.](#q14) — **JPMorgan Chase**
15. (Hard) [Design a cashback system for Swiggy.](#q15) — **Swiggy**
16. (Medium) [Draw and explain an end-to-end ML pipeline, including its components and data flow.](#q16) — **Bain & Company**

## Skipped for now (specialist questions, rarely asked for a GenAI / full-stack AI role)

These sheet rows are recorded here so the daily sync doesn't add them again. Each has a short answer in case it comes up anyway.

- ⏭️ **Skipped:** "Design a real-time face recognition system." — LinkedIn (ML Engineer, via Prepfully) · 2026-11-27. **If asked anyway:** camera frames → face **detector** → **align** the crop → **embedding model** (ArcFace-style, 512-d) → **ANN search** against enrolled employee/user embeddings → match if cosine > a tuned threshold, else "unknown". Add **liveness / anti-spoofing** (photo or screen attacks), run detection on the edge and matching on a server, and cover consent, data retention and accuracy across demographic groups.
- ⏭️ **Skipped:** "You have 50 TB of training data: would one DGX H100 or a 4-node DGX H100 cluster finish training faster, and why?" — Interview (AI Infrastructure Architect; company not named) · 2026-11-28. **If asked anyway:** "It depends on the bottleneck." The 4-node cluster has 32 GPUs instead of 8, so compute-bound data-parallel training can be close to 4× faster **if** the interconnect (InfiniBand) handles gradient sync and the storage can stream 50 TB fast enough to feed all GPUs. If training is **I/O-bound** (slow shared storage) or the model is small (sync overhead dominates), the cluster gains little. Check GPU utilisation, data-loader throughput and scaling efficiency first.
- ⏭️ **Skipped:** "For an on-device OCR model, how would you handle dataset collection and annotation, architecture choice, and the latency vs accuracy trade-off on edge devices?" — Zomato (ML Engineer) · 2026-12-02. **If asked anyway:** **data:** real photos (menus, bills) annotated with boxes and transcriptions, plus synthetic rendered text for scale and rare fonts. **Architecture:** a light text **detector** (DBNet-style) plus a small **recogniser** (CRNN with CTC loss), quantised to INT8 for the phone's NPU. **Trade-off:** measure latency on the slowest target device, then pick the most accurate model under the budget (smaller input resolution, fewer layers, distillation from a big model). See also [Q11](#q11).

---

<a name="q1"></a>
## Q1. (Hard) Design a recommender system.
> 🏢 **Asked at:** **LinkedIn** (interview review on Glassdoor) · 📅 2026-11-27 · 🔗 **Master ref:** New (only here)

**Answer:** *(say this first)* "I'd build it as a **funnel**: from millions of items, **candidate generation** quickly picks about a thousand, a **ranking model** scores them precisely, and a **re-ranking layer** applies business rules like diversity and freshness before returning the top 20. Candidates come from several sources: a two-tower embedding model with ANN search, collaborative filtering, the user's network, and trending items. Every impression and click is logged, and that log becomes the training data, which closes the loop. I'd measure offline with recall@k and NDCG, and prove it online with an A/B test on clicks and long-term engagement."

**1. Clarify:** What items (jobs, posts, products, videos)? How many users and items? Where is it shown (home page, email)? What is the goal: clicks, applies, purchases, watch time? Is real-time freshness needed? How do we handle new users and new items?

**2. Requirements and numbers (example):** 100M users, 10M items, recommendations in **< 200 ms p99**. 50M daily active users × 5 loads = 250M requests/day ≈ **2,900 QPS average, ~15K peak**.

**3. High-level design:**
```text
                         OFFLINE                                              ONLINE (per request, < 200 ms)
impression + click logs ─► data lake ─► training ─► model registry      user opens page
         ▲                    │            │                                 │
         │                    │      item tower ─► item embeddings ─► ANN index
         │                    ▼                                              ▼
         │              feature pipeline ─► feature store ──────►  1. CANDIDATE GENERATION (~1,000)
         │                                     (online)               two-tower ANN · collaborative filtering
         │                                                            · network/followed · trending · recent
         │                                                                   ▼
         │                                                            2. FILTER: seen, blocked, out of stock
         │                                                                   ▼
         │                                                            3. RANKING (~1,000 → 100)
         │                                                               GBDT / deep model: p(click), p(apply)
         │                                                                   ▼
         │                                                            4. RE-RANK (100 → 20)
         │                                                               diversity, freshness, business rules
         └──────────────────────── log impressions & clicks ◄──────────── response
```

**4. Blocks you need:**

| Block | Job | Choice |
|---|---|---|
| Event logging | Record impressions, clicks, applies, dwell time | Kafka → data lake |
| Candidate generators | High recall, cheap: millions → ~1,000 | Two-tower model + ANN (FAISS / vector DB), co-occurrence CF, popularity |
| Feature store | User, item and user×item features, same offline and online | Redis (online) + warehouse (offline) |
| Ranker | High precision on ~1,000 items | LightGBM / deep model (multi-task: click + apply) |
| Re-ranker | Diversity, freshness, dedupe, fairness, sponsored slots | Rules + MMR-style diversity |
| Training pipeline | Daily retrain from logs | Airflow + MLflow |
| A/B platform | Prove online gains | Experimentation service ([Q6](#q6)) |

**5. Low-level design:**
- **Two-tower model:** user tower (profile + recent history) → user vector; item tower (title, category, text embedding) → item vector; score = dot product. Item vectors are precomputed into the ANN index; the user vector is computed at request time.
- **Ranker features:** user (country, seniority, activity level), item (age, popularity, category), **cross features** (has the user interacted with this author/company before? embedding similarity), context (time of day, device).
- **Labels:** positive = click/apply; negative = shown but not clicked. Weight applies higher than clicks.
- **Final score (multi-objective):** `score = 1.0·p(click) + 5.0·p(apply) − 2.0·p(hide)` *(weights illustrative, tuned by A/B test)*.
- **API:** `GET /recommendations?user_id=…&surface=home&limit=20` → `[{item_id, score, reason}]`.

**6. Metrics:**

| Type | Metrics |
|---|---|
| Offline | Retrieval recall@1000; ranking AUC, NDCG@10 |
| Online | CTR, apply/purchase rate, session length, 7-day retention |
| Guardrails | p99 latency, hide/report rate, catalogue coverage (are niche items ever shown?) |

**7. Trade-offs and follow-ups:**
- **Cold start:** new user → popular items + onboarding choices + content-based; new item → content embedding + a small exploration share (bandit).
- **Feedback loop:** the model only learns from what it showed → popularity bias. Keep ~5% exploration traffic.
- **Position bias:** items at the top get clicked more because they're at the top. Log position, use it as a feature in training, and set it to a fixed value at serving.
- **Batch vs real-time features:** real-time ("just viewed X") boosts relevance but needs a stream pipeline. Start with daily batch plus a few real-time counters.

**Gotcha:** Don't jump straight to "a deep learning model". Interviewers want the **funnel**, because no single model can score millions of items in 200 ms.

---

<a name="q2"></a>
## Q2. (Medium) How would you design a retrieval-based system for handling employee records?
> 🏢 **Asked at:** **LinkedIn** (interview review on Glassdoor) · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain RAG · Q18](../LangChain%20LangGraph/06_RAG.md#q18), [LangChain System Design · Q3](../LangChain%20LangGraph/14_System_Design.md#q3)

**Answer:** *(say this first)* "Employee records are **mostly structured** (name, title, department, location, join date) with **some free text** (skills, bio, project history), and they are **sensitive**. So I'd use **hybrid retrieval**: structured filters for exact fields, keyword search for names, and vector search for meaning ('people who know Kubernetes'). An optional LLM turns a natural-language question into those filters. The two things I'd design most carefully are **access control** (row-level and field-level: a manager can see their reports' ratings, others can't) and **freshness** (changes in the HR system appear within minutes through change data capture). Every query is audit-logged."

**1. Clarify:** Who searches (everyone, HR, managers)? Search only, or also Q&A ("how many engineers joined in Pune last quarter?")? How many employees (10K vs 500K)? Which fields are sensitive (salary, ratings, personal phone)? Source system (Workday, SAP, an in-house HRIS)?

**2. Requirements:** search p95 < 300 ms; updates visible in < 5 min; **no unauthorised field ever returned**; full audit trail; GDPR/DPDP delete within the legal deadline.

**3. High-level design:**
```text
HR system (HRIS) ──CDC / webhook──► ingestion worker ──► PII classifier: tag sensitive fields
                                          │
                          ┌───────────────┼─────────────────────┐
                          ▼               ▼                     ▼
                  search index      vector index           secure store
                  (OpenSearch:      (embeddings of         (salary, ratings:
                  fields + BM25)    skills / bio text)     separate, encrypted)

user ─► API (SSO token → role, org unit) ─► query understanding ─► hybrid search with ACL filter
          (Azure AD / Okta)                  (LLM or parser:          (filters + BM25 + vector, RRF)
                                              "Python devs in Pune      │
                                              joined after 2022")       ▼
                                                              field-level masking by role ─► results
                                                                        │
                                                                   audit log (who searched what)
```

**4. Blocks you need:**

| Block | Job | Choice |
|---|---|---|
| CDC ingestion | Keep the index in sync with HR data | Debezium / HRIS webhooks → queue → worker |
| PII classification | Know which fields are sensitive | Schema tags + a classifier for free text |
| Search index | Filters, fuzzy name search, BM25 | OpenSearch / Elasticsearch, or Postgres + pgvector |
| Vector index | Semantic search over skills and bios | Same engine (hybrid) or a vector DB |
| Query understanding | Natural language → filters + search text | LLM with structured output, or rules |
| Access control | Who may see which rows and fields | Role and org hierarchy from the identity provider |
| Audit log | Compliance | Append-only log |

**5. Low-level design:**
- **Record schema:** `employee_id, name, name_phonetic, title, department, location, manager_id, org_path, skills[], join_date, bio_embedding, visibility_level`. Sensitive fields live in a separate store and are joined only for authorised roles.
- **Query understanding (structured output):** `{"filters": {"location": "Pune", "join_date_gte": "2023-01-01"}, "semantic": "Python developer"}`.
- **ACL as a pre-filter:** every query carries `org_path` and role filters inside the search query, not after it.
- **Name search:** n-gram and phonetic matching for typos and spelling variants (Indian names: "Gaurav" / "Gourav").
- **API:** `POST /employees/search {query, page}` → only fields the caller's role allows.

**6. Metrics:** precision@10 on a labelled query set; zero-result rate; p95 latency; index lag; number of access-control violations found by automated tests (must be 0).

**7. Trade-offs and follow-ups:**
- **Aggregations** ("how many…?") → don't use RAG; route to SQL (text-to-SQL with a read-only, permission-scoped view).
- **Deleting a person** → remove from index, vectors, caches and logs per policy.
- **LLM on top** → only on already-authorised, masked results; never send sensitive fields to an external model.

**Gotcha:** Filtering *after* retrieval leaks data through counts, snippets and LLM summaries. Filter inside the query.

**Tie to your project (P4):** "PNI Hub uses Azure AD for auth; I'd drive the same role and group filters from it."

---

<a name="q3"></a>
## Q3. (Hard) Design an enterprise chatbot that answers questions from complex PDFs with tables, images, scanned pages and charts.
> 🏢 **Asked at:** General · 📅 2026-11-27 · 🔗 **Master ref:** [LinkedIn RAG · Q19](./04_RAG.md#q19), [LangChain System Design · Q6](../LangChain%20LangGraph/14_System_Design.md#q6), [LangChain System Design · Q1](../LangChain%20LangGraph/14_System_Design.md#q1)

**Answer:** *(say this first)* "The hard part is **ingestion**, not the chatbot. I'd route **each page** by its type: digital text goes to a layout-aware parser, scanned pages go to OCR, tables become Markdown with a short summary, and images and charts get a vision-LLM description plus extracted numbers. Every element is chunked by structure and keeps rich metadata (document, page, section, element type, access group). Querying is standard **advanced RAG**: hybrid search with an access filter, a reranker, and an LLM that answers only from context with **page-level citations**. I'd evaluate per element type, because table and chart questions fail differently from text questions."

**1. Clarify:** How many documents and pages? What languages? What share is scanned? Who can see what? Expected questions: lookups, comparisons, numbers from tables? Latency target? Can data leave the network (cloud OCR or LLM allowed)?

**2. Requirements (example):** 200K PDFs (~10M pages), 5,000 users, answers in < 5 s with the first token in < 1.5 s, citations to page, document-level access control.

**3. High-level design:**
```text
INGESTION (async, queue + workers)
upload / SharePoint sync ─► queue ─► page router ─┬─ digital text ─► layout parser (headings, paragraphs)
                                                  ├─ scanned page ─► OCR (+ confidence score)
                                                  ├─ table        ─► Markdown table + LLM summary
                                                  └─ image/chart  ─► vision-LLM description + data table
                                                          │
                                   structure-aware chunks + metadata (doc, page, section, type, ACL, bbox)
                                                          │
                                   embed ─► vector index + BM25 index;  raw tables/images ─► docstore

QUERY
user ─► SSO ─► query rewrite ─► hybrid search (ACL pre-filter) ─► rerank ─► context: text + tables
     ◄── answer + citations (page thumbnail) ◄── groundedness check ◄── LLM (multimodal if an image is needed)
```

**4. Blocks you need:**

| Block | Job | Choice |
|---|---|---|
| Page router | Decide the processing path per page | Text-layer check, image ratio |
| Layout parser | Text with structure | Docling, Unstructured, PyMuPDF |
| OCR | Scanned pages | Azure Document Intelligence, AWS Textract, Tesseract (self-hosted) |
| Table extractor | Keep rows and headers together | Parser table mode → Markdown/HTML |
| Vision LLM | Describe charts and images, extract values | Any vision model, run once at ingestion |
| Indexes | Hybrid retrieval | Qdrant / OpenSearch / pgvector + BM25 |
| Docstore | Return the raw table or image for a matched summary | Object storage + key-value store |
| Reranker | Precision | Cross-encoder |
| LLM + guardrails | Grounded, cited answers | Strict prompt, citation check |
| Review queue | Low-OCR-confidence pages | Human check before indexing |

**5. Low-level design:**
- **Element record:** `{element_id, doc_id, page, section_path, type: text|table|figure, text_for_search, raw_ref, ocr_confidence, acl_groups, doc_version}`.
- **Tables:** search on the summary, send the full Markdown table to the LLM (multi-vector retrieval).
- **Charts:** description + extracted data table; values marked "read from chart".
- **Citations:** `[doc_id, page, bbox]` → the UI shows the page crop.
- **Cost control:** vision LLM only on pages with images; OCR only on pages without a text layer.

**6. Metrics:** golden set sliced by type (text / table / chart / scanned): retrieval recall@k, answer correctness, faithfulness; OCR character error rate on a sample; ingestion throughput; p95 latency.

**7. Trade-offs:** captioning at ingestion (cheap per query, upfront cost) vs at query time (fresh, slow, expensive) → ingestion. Page-image retrieval (ColPali-style) skips parsing for slide-like documents but costs more storage.

**Gotcha:** LLMs do arithmetic over tables badly. Route "calculate growth %" questions to a Python tool over the extracted table.

---

<a name="q4"></a>
## Q4. (Hard) Design a newsfeed system.
> 🏢 **Asked at:** **LinkedIn** (ML Engineer, via Prepfully) · 📅 2026-11-27 · 🔗 **Master ref:** New (only here)

**Answer:** *(say this first)* "A feed has two halves. The **systems half** gets candidate posts to each user fast: **fan-out on write** (push a new post id into each follower's feed cache) for normal users, and **fan-out on read** for accounts with millions of followers, merged at read time. The **ML half** ranks those candidates: a model predicts the probability of like, comment, share, long dwell and hide, and combines them into one score. A re-ranker then enforces diversity and freshness. Out-of-network recommended posts are added as a second candidate source. I'd optimise for long-term engagement, not just clicks, with guardrails on hides and reports."

**1. Clarify:** Network feed only, or recommended posts too? Chronological or ranked? Daily active users? Media types? What does success mean: time spent, meaningful interactions, retention?

**2. Numbers (example):** 300M DAU × 10 feed loads = 3B requests/day ≈ **35K QPS average**. Average 300 connections; one post fans out to 300 feed caches. Feed load **< 300 ms p99**.

**3. High-level design:**
```text
WRITE PATH
author posts ─► post service ─► posts DB ─► integrity check (spam, toxicity) ─► fan-out workers
                                                                                 │
                         normal author: push post_id into each follower's feed cache (Redis sorted set)
                         celebrity (> 1M followers): skip fan-out; pulled at read time

READ PATH (per feed load)
user ─► feed service ─► candidates: feed cache (network) + celebrity posts + recommended (out-of-network)
                          │  (~500–1,000 posts)
                          ▼
                     feature lookup (author, post, user×author affinity, freshness)
                          ▼
                     ranking model: p(like), p(comment), p(share), p(dwell > 10 s), p(hide)
                          ▼
                     re-rank: max 2 posts per author, mix of media types, freshness boost
                          ▼
                     page of 20 + cursor ─► client ─► impressions + actions logged ─► training data
```

**4. Blocks you need:**

| Block | Job | Choice |
|---|---|---|
| Post service + DB | Store posts | Sharded DB (by post_id) + object storage for media |
| Social graph | Who follows whom | Graph store or sharded table |
| Fan-out workers | Push post ids to followers' caches | Queue + workers |
| Feed cache | Last ~500 candidate post ids per user | Redis sorted set (score = time) |
| Integrity classifiers | Remove spam and abuse before distribution | Text/image classifiers |
| Out-of-network source | Posts from people you don't follow | Two-tower embeddings + ANN |
| Ranker | Multi-task engagement prediction | Deep multi-task model or GBDT |
| Re-ranker | Diversity, dedupe, freshness | Rules |

**5. Low-level design:**
- **Tables:** `posts(post_id, author_id, created_at, type, text, media_url)`, `follows(follower_id, followee_id)`, feed cache key `feed:{user_id}` → sorted set of `post_id` by time.
- **Ranking score:** `score = w1·p(like) + w2·p(comment) + w3·p(share) + w4·p(dwell) − w5·p(hide)`. Comments and shares weigh more than likes because they signal real value *(weights tuned by A/B test)*.
- **Key features:** user–author affinity (past interactions), post age, post's early engagement velocity, content type preference, author quality.
- **API:** `GET /feed?cursor=…&limit=20`, `POST /posts`.
- **Pagination:** cursor-based (the last seen score + post id), not page numbers, because the feed changes while you scroll.

**6. Metrics:** offline AUC per task; online: meaningful interactions per user, dwell time, 7/28-day retention; guardrails: hide/report rate, creator diversity, p99 latency.

**7. Trade-offs:**
- **Fan-out on write:** fast reads, heavy writes for big accounts → hybrid with fan-out on read for celebrities.
- **Engagement bait:** optimising clicks rewards clickbait → down-weight with quality and hide-prediction terms.
- **Freshness vs relevance:** a strong old post vs a weak new one → a time-decay feature in the score.

**Gotcha:** Say "a ranked feed still needs a candidate cache". Ranking everything a user's network ever posted on each load is impossible at 35K QPS.

---

<a name="q5"></a>
## Q5. (Hard) Design a real-time intrusion-detection pipeline.
> 🏢 **Asked at:** **LinkedIn** (ML Engineer, via Prepfully) · 📅 2026-11-27 · 🔗 **Master ref:** New (only here; same pattern as [Q13](#q13) fraud)

**Answer:** *(say this first)* "Logs from network devices, servers and login systems stream into **Kafka**. A **stream processor** computes windowed features per entity (failed logins per IP per minute, ports touched, bytes sent out). Detection has **three layers**: **rules/signatures** for known attacks, an **anomaly model** that compares each user or host with its own normal baseline for unknown attacks, and a **supervised classifier** trained on labelled incidents. Scores go to a risk engine that raises alerts to the security team or takes automatic action, such as blocking an IP. Analyst verdicts flow back as labels for retraining. The key trade-off is **recall vs alert fatigue**."

**1. Clarify:** Which data sources (firewall, DNS, auth logs, endpoint)? Volume (events/sec)? Detect within seconds or minutes? Auto-block allowed, or alert only? Any labelled past incidents?

**2. Numbers (example):** 500K events/sec at peak; detection within **< 10 s**; analysts can handle ~50 alerts per person per day, so precision matters.

**3. High-level design:**
```text
firewall · DNS · auth · endpoint logs
          │ (collectors / agents)
          ▼
        Kafka ──► stream processor (Flink): parse, enrich (geo-IP, asset owner, threat intel)
          │                   │
          │                   ▼ windowed features per IP / user / host (1 min, 5 min, 1 h)
          │       ┌───────────┼──────────────────┬──────────────────────┐
          │       ▼           ▼                  ▼                      │
          │   rules /     anomaly model     supervised classifier       │
          │   signatures  (baseline per     (GBDT on labelled           │
          │               entity, Isolation  incidents)                 │
          │               Forest / autoencoder)                         │
          │       └───────────┬──────────────────┘                      │
          │                   ▼                                         │
          │             risk engine: combine scores, dedupe, group into incidents
          │                   ▼
          │      ┌────────────┴─────────────┐
          │   auto action (block IP,     alert to SIEM / SOC queue ─► analyst verdict
          │   disable account)                                          │
          ▼                                                             ▼
     data lake (raw history) ◄──────────────────────── labels for retraining
```

**4. Blocks you need:** collectors · Kafka · stream processor · enrichment (threat intel, asset inventory) · feature state store · rules engine · anomaly model · classifier · risk engine · SIEM / alert queue · data lake · labelling loop.

**5. Low-level design:**
- **Example features:** failed logins per IP in 1 min, distinct ports per source in 5 min, outbound bytes vs the host's 30-day average (z-score), login from a new country, logins at unusual hours for that user.
- **Baseline z-score:** `z = (x − mean_entity) / std_entity`; flag when `z > 4` *(threshold illustrative)*. Example: host normally sends 200 MB/h ± 50; now 600 MB/h → z = 8 → anomalous.
- **Alert record:** `{incident_id, entities, first_seen, score, contributing_signals, recommended_action, status}`.

**6. Metrics:** precision and recall on replayed known attacks, mean time to detect, alerts per analyst per day, false-positive rate after analyst review.

**7. Trade-offs:** rules are precise but miss new attacks; anomaly models catch new attacks but are noisy → combine them and group alerts into incidents. Attackers adapt (concept drift) → retrain often and red-team test.

**Gotcha:** Class imbalance is extreme (attacks are rare). Never report accuracy; use precision/recall at the operating threshold.

---

<a name="q6"></a>
## Q6. (Hard) Design a distributed A/B testing framework.
> 🏢 **Asked at:** **LinkedIn** (ML Engineer, via Prepfully) · 📅 2026-11-27 · 🔗 **Master ref:** [Python Data & AI · Q27](../Python/07_Data_and_AI.md#q27)

**Answer:** *(say this first)* "Five parts. A **config service** where teams define experiments (variants, traffic %, targeting, metrics). An **assignment SDK** that buckets users **deterministically by hashing** user id + experiment id, so every server agrees without a database lookup. **Exposure logging** records when a user actually saw the variant. A **metrics pipeline** joins exposures with business events. A **stats engine** computes the lift, confidence intervals and a sample-ratio check, and shows a decision dashboard. Overlapping experiments run in separate layers with different hash salts, and guardrail metrics can auto-stop a harmful test."

**1. Clarify:** How many concurrent experiments? Randomise by user, session or something else? Real-time results or daily? Who uses it (engineers, data scientists, product managers)?

**2. Requirements:** assignment in **< 1 ms** inside every service (local SDK, no network call); consistent assignment across devices for logged-in users; hundreds of concurrent experiments; trustworthy statistics.

**3. High-level design:**
```text
experiment config UI/API ─► config service (variants, %, targeting, metrics, layer) ─► pushed to SDK caches
                                                                                          │
user request ─► service with SDK: bucket = hash(salt + user_id) mod 10,000 ─► variant ─► feature shown
                                        │
                                        └─► exposure event {user, experiment, variant, time} ─► Kafka
app events (clicks, orders) ───────────────────────────────────────────────────────────────► Kafka
                                                                                              │
                                                    data lake ◄─────────────────────────────┘
                                                        │
                       metrics pipeline (daily batch + hourly guardrails): join exposures ⋈ events
                                                        │
                       stats engine: lift, CI, p-value, CUPED variance reduction, SRM check
                                                        │
                       dashboard + alerts (auto-stop on guardrail breach) ─► ship / kill decision
```

**4. Blocks you need:** config service · assignment SDK (in each language) · exposure logging · event pipeline · metrics definitions store · stats engine · dashboard · guardrail alerting.

**5. Low-level design:**
- **Deterministic assignment (code):**
```python
import hashlib

def assign(user_id: str, experiment: str, split=(("control", 50), ("treatment", 50))) -> str:
    bucket = int(hashlib.md5(f"{experiment}:{user_id}".encode()).hexdigest(), 16) % 100
    upto = 0
    for variant, pct in split:
        upto += pct
        if bucket < upto:
            return variant
    return "not_in_experiment"

print(assign("user_42", "new_ranker_v3"))   # same answer on every server, every time
```
- **Layers:** experiments in different layers use different salts, so assignments are independent and tests can overlap. Experiments touching the same feature go in the same layer (mutually exclusive).
- **Sample size per variant (80% power, 5% significance):**
```text
n ≈ 16 · σ² / δ²        σ² = p(1 − p) for a conversion rate, δ = smallest change worth detecting
Baseline CTR p = 5%, detect +0.25 points (5% relative):
σ² = 0.05 × 0.95 = 0.0475   →   n = 16 × 0.0475 / 0.0025² = 121,600 users per variant
```
- **SRM check (sample ratio mismatch):** with a 50/50 split, 50,000 vs 48,500 users is suspicious (chi-square test). It means assignment or logging is broken, so don't trust the result.

**6. Metrics of the platform:** SRM rate, time from launch to decision, share of experiments with pre-registered metrics.

**7. Pitfalls to mention:** **peeking** (checking p-values daily inflates false positives → use sequential testing or a fixed duration); **novelty effect** (run at least 1–2 weekly cycles); **network effects** (on a social network, treated users influence control users → randomise by clusters of connected users); **multiple metrics** (correct for many comparisons or pick one primary metric).

**Gotcha:** Log **exposure**, not assignment. Users assigned but never shown the feature dilute the effect.

---

<a name="q7"></a>
## Q7. (Medium) How would you design a resume-matching and ranking system?
> 🏢 **Asked at:** **EY** (Senior GenAI Engineer interview) · 📅 2026-11-27 · 🔗 **Master ref:** [LangChain Models · Q8](../LangChain%20LangGraph/04_Models_and_Structured_Output.md#q8)

**Answer:** *(say this first)* "First I turn both resumes and job descriptions into **structured profiles** with an LLM and structured output: skills, years of experience, titles, education, location. Skills are normalised to a taxonomy so 'ReactJS' and 'React' match. Matching is a funnel: **hard filters** (location, work authorisation, minimum years), then **hybrid retrieval** (keyword + embeddings), then a **scoring model** on must-have skill coverage, experience fit and semantic similarity, and finally an LLM that writes a short **explanation** for each top candidate. Recruiters make the decision; their shortlist and reject actions become training data. **Fairness** is a first-class requirement: personal attributes are removed before scoring and adverse impact is audited."

**1. Clarify:** Volume (resumes per job)? Rank resumes for a job, jobs for a candidate, or both? Is there historical recruiter feedback? Which regions (fairness and privacy laws)?

**2. Requirements:** ingest 100K resumes/day; rank 5,000 applicants for a job in < 2 s; every score explainable; no use of protected attributes.

**3. High-level design:**
```text
resume (PDF/DOCX) ─► parse (+OCR) ─► LLM structured extraction ─► skill normalisation ─► candidate profile
                                     {skills, years, titles,         (taxonomy)            + embeddings
                                      education, location}                                  │
job description ─► same extraction: must-have vs nice-to-have skills ─► job profile          │
                                                                          │                 │
             1. hard filters (location, authorisation, min years) ◄───────┴─────────────────┘
                                  ▼
             2. hybrid retrieval: BM25 on skills + embedding similarity (top 500)
                                  ▼
             3. scoring: must-have coverage, experience fit, title similarity, semantic score
                (weighted formula → later learning-to-rank on recruiter decisions)
                                  ▼
             4. LLM explanation for top 20: "Matches 4/5 must-haves; missing Kubernetes"
                                  ▼
             recruiter UI ─► shortlist / reject (feedback) ─► training data + fairness audit
```

**4. Blocks you need:** document parser · LLM extractor (structured output) · skill taxonomy · profile DB + vector index · filter + retrieval service · scorer · explanation generator · recruiter UI · feedback store · fairness audit job.

**5. Low-level design:**
- **Profile schema:** `{candidate_id, skills: [{name, years}], total_years, titles[], education[], location, embedding}`. Name, gender, age, photo and address are **not** passed to the scorer.
- **Score (start simple, explainable):**
```text
score = 0.5 · must_have_coverage + 0.2 · nice_to_have_coverage + 0.2 · semantic_similarity + 0.1 · experience_fit
Example: 4 of 5 must-haves (0.8), 1 of 4 nice-to-haves (0.25), similarity 0.7, experience fit 1.0
score = 0.40 + 0.05 + 0.14 + 0.10 = 0.69          (weights illustrative)
```
- **Later:** a learning-to-rank model (LightGBM ranker) trained on recruiter shortlists once enough feedback exists.

**6. Metrics:** recall of eventually-hired candidates in the top 20; precision@20 of shortlists; recruiter time per role; **adverse impact ratio** = selection rate of a group ÷ selection rate of the highest group (flag below 0.8, the "four-fifths rule").

**7. Trade-offs:** an LLM-only ranker is easy but slow, costly and hard to audit → use the LLM for extraction and explanations, and a transparent scorer for ranking. Learning from past hires can **copy past bias** → audit, constrain features, keep humans deciding.

**Gotcha:** Keyword stuffing games BM25 → cap the contribution of repeated terms and rely on extracted, normalised skills.

**Tie to your project (P1):** "Like my promotion workflow at Qualcomm: structured LLM evaluation against criteria, with a human making the final decision."

---

<a name="q8"></a>
## Q8. (Hard) Design an image-generation system (e.g. a Ghibli-style image generator), covering prompt ingestion, model selection, GPU inference, cost control and abuse prevention.
> 🏢 **Asked at:** **Microsoft** (Senior Engineer interview) · 📅 2026-11-28 · 🔗 **Master ref:** New (only here)

**Answer:** *(say this first)* "Generation takes seconds on a GPU, so the system is **asynchronous**: the API validates and safety-checks the prompt, puts a job on a **priority queue**, and **GPU workers** run a diffusion model with a style adapter. Each output image passes an **output safety classifier**, gets a **watermark and provenance metadata**, and is stored in object storage behind a CDN; the client is notified by WebSocket or polling. Cost is controlled by fast few-step models, batching, autoscaling on queue depth and per-user quotas. Abuse is controlled by safety checks on both input and output, rate limits, and a policy on real people's faces."

**1. Clarify:** Text-to-image only, or also photo → stylised image? Users and peak requests? Free and paid tiers? Latency expectation? Own model or a hosted API? Legal position on the art style (train on licensed data; "anime-inspired" rather than copying a studio)?

**2. Numbers (example):** 1M images/day ≈ 12/s average, ~60/s peak. At ~4 s per image per GPU, peak needs about `60 × 4 = 240` GPU-seconds per second → **~240 GPUs** without batching; batching 4 per pass at ~6 s → ~90 GPUs *(illustrative)*.

**3. High-level design:**
```text
client ─► API gateway (auth, rate limit, quota) ─► prompt service
                                                     ├─ text moderation (unsafe, hate, minors, real-person names)
                                                     ├─ input image check (NSFW, faces of real people → policy)
                                                     └─ prompt rewrite / style template
                                                              ▼
                                         job queue (priority: paid > free) ─► scheduler
                                                              ▼
                                  GPU worker pool (diffusion model + style LoRA, fp16, batching)
                                     autoscaled on queue depth · warm pool · spot GPUs for free tier
                                                              ▼
                                         output safety classifier ─► blocked? → message to user
                                                              ▼
                                         watermark + C2PA provenance ─► object storage + CDN
                                                              ▼
                                         notify client (WebSocket / poll) ─► user rates or regenerates
```

**4. Blocks you need:** gateway with quotas · moderation models (text and image) · prompt templating · job queue · GPU scheduler + autoscaler · model server · output safety classifier · watermarking · object storage + CDN · notification · abuse analytics.

**5. Low-level design:**
- **Model selection:** hosted API (fast to launch, per-image cost, less control) vs self-hosted open diffusion model plus a style LoRA (control, cheaper at scale, needs an ops team). Compare quality (human preference tests), latency, and cost per image.
- **GPU inference optimisation:** fp16/bf16; distilled few-step models (1–8 steps instead of 30–50); batch same-resolution jobs; compile the model (TensorRT / `torch.compile`); keep models loaded in warm workers to avoid cold starts.
- **Cost per image:**
```text
cost/image = GPU price per hour × seconds per image / 3,600 / batch size
Example: $2.00/h × 6 s / 3,600 / 4 images per batch = $0.00083 per image     (illustrative)
```
- **Job record:** `{job_id, user_id, tier, prompt_hash, status: queued|running|done|blocked, image_url, safety_scores, created_at}`.
- **Abuse prevention:** rate limits per user, IP and device; daily quotas; account reputation; hash matching against known illegal content with mandatory reporting; policy on generating real, identifiable people; keep only prompt hashes and safety decisions in long-term logs.

**6. Metrics:** p95 time to image, queue wait, GPU utilisation, cost per image, safety block rate (input and output), false block rate from appeals, regenerate rate (a quality proxy).

**7. Trade-offs:** quality vs steps vs cost; strict safety (false blocks annoy users) vs loose (harm, legal risk); spot GPUs are cheap but can be reclaimed → use them only for the retryable free tier.

**Gotcha:** Checking only the prompt isn't enough: harmless-looking prompts can still produce unsafe images. Check the output too.

---

<a name="q9"></a>
## Q9. (Hard) Design a real-time serving path where an LLM call and a recommendation model both feed a single response within a tight latency budget. What would you cache and what would you never cache?
> 🏢 **Asked at:** **Netflix** (AI Software Engineer L5 role) · 📅 2026-11-28 · 🔗 **Master ref:** [LinkedIn RAG · Q7](./04_RAG.md#q7), [LangChain Production · Q6](../LangChain%20LangGraph/13_Production_and_Django.md#q6)

**Answer:** *(say this first)* "Three rules. **One: never put a live LLM generation in series with the critical path** if the budget is tight; precompute what you can offline, and stream the rest. **Two: run independent work in parallel** with a per-stage timeout and a fallback, so the response is always on time. **Three: cache shared, slow-changing things, and never cache personal, permission-dependent or real-time things under a shared key.** Concretely: the recommender returns rows in ~50 ms; the LLM text (for example a 'why you'll like this' blurb) comes from a precomputed cache per item and audience segment, or is streamed in after the page renders. If the LLM misses its deadline, a template sentence is used."

**1. Clarify:** What is the LLM's job (an explanation per title, a conversational answer, a search query rewrite)? What is the budget: p99 < 300 ms? Is the response personalised per user?

**2. Latency budget (example, p99 300 ms):**
```text
gateway + auth                  20 ms
recommender (retrieve + rank)   60 ms   ┐ in parallel
LLM text from cache / fallback  40 ms   ┘
assemble + serialize            30 ms
network to client              100 ms
headroom                        50 ms
A live LLM generation (0.5–3 s) does not fit → precompute offline, or stream after first render
```

**3. High-level design:**
```text
request ─► gateway ─► orchestrator ──┬──► recommender: candidates (ANN) → ranker (GBDT) → top 20 titles
                       (deadline     │         (user features from online store, TTL ~minutes)
                        300 ms)      │
                                     └──► LLM text service ─► cache lookup: (title_id, segment, locale, prompt_v)
                                               hit → text          miss → template text now
                                                                         + enqueue async generation
                                     ◄── merge when both done or the deadline hits (fallbacks fill gaps)
                                     ─► response; optional streamed personalised text via SSE after render

OFFLINE: batch LLM job pre-generates blurbs per (title, segment, locale) ─► safety check ─► cache/KV store
```

**4. What to cache and what never to cache:**

| ✅ Cache | Why safe | Key / TTL |
|---|---|---|
| Item embeddings, metadata, artwork | Shared, slow-changing | item_id; until the catalogue changes |
| LLM text per item and segment (not per user) | Shared, expensive to make | item_id + segment + locale + prompt_version |
| User features | Slow-changing | user_id; minutes |
| Candidate sets for popular contexts | Shared | context; short TTL |
| Static prompt prefix (provider prompt caching) | Same for everyone | automatic |

| ❌ Never cache (or never under a shared key) | Why |
|---|---|
| A personalised LLM response under a key without user_id | Leaks one user's data to another |
| Entitlement / licensing / region availability beyond its validity | Showing content the user can't play is a legal and UX bug |
| Real-time context ("just finished episode 3", current session) | Stale instantly |
| Safety or moderation decisions on user-generated input | Each new input must be checked |
| Fallback or error responses stored as if they were real results | Turns a 1-second blip into hours of bad answers |
| Anything derived from PII past the user's deletion request | Privacy compliance |

**5. Low-level design:** an async orchestrator (`asyncio.gather` with `asyncio.wait_for` per branch); circuit breaker on the LLM service; cache keys include a version so a prompt change invalidates them; monitor the cache hit rate per segment.

**6. Metrics:** p50/p99 latency per stage, the share of responses using fallbacks, LLM cache hit rate, engagement with the generated text vs template (A/B test).

**Gotcha:** "Just call the LLM in parallel" doesn't solve it if the LLM alone takes longer than the budget. Say *precompute, stream or fall back*.

---

<a name="q10"></a>
## Q10. (Medium) In a low-latency, high-throughput AI system, what breaks first at 10x traffic?
> 🏢 **Asked at:** General · 📅 2026-11-28 · 🔗 **Master ref:** [LinkedIn RAG · Q6](./04_RAG.md#q6), [LangChain Production · Q11](../LangChain%20LangGraph/13_Production_and_Django.md#q11)

**Answer:** *(say this first)* "Almost never the stateless API servers; they scale horizontally. What breaks first is the **shared, stateful or scarce** part. In AI systems that is usually: **(1) GPU capacity or LLM provider rate limits**, because GPUs are scarce and slow to scale; **(2) the database or connection pool**; **(3) the cache**, through hot keys and stampedes when a popular key expires; and **(4) queues**, because latency grows non-linearly as utilisation approaches 100%. Then come **retry storms**, where timeouts trigger retries that multiply the load, and **cost**. I'd find the real answer with a capacity model and a load test, and fix it with autoscaling, caching, rate limiting, load shedding and backpressure."

**Why queues blow up (queueing theory):**
```text
Wait time in a simple queue (M/M/1):   W = 1 / (μ − λ)        μ = capacity/sec, λ = arrivals/sec
μ = 100 req/s:   λ = 50 → W = 20 ms    λ = 90 → W = 100 ms    λ = 99 → W = 1,000 ms
A system at 20% utilisation × 10 traffic = 200% → the queue grows without limit → timeouts everywhere
```

**What breaks, in typical order:**

| # | Component | Symptom at 10× | Fix |
|---|---|---|---|
| 1 | GPU pool / LLM rate limit (TPM) | 429 errors, queue wait explodes | Reserve quota, multiple regions, smaller models for easy requests, caching, batching |
| 2 | Database | Connection pool exhausted, slow queries | Read replicas, connection pooler (PgBouncer), cache hot reads |
| 3 | Cache | Hot key on one shard; stampede on expiry | Replicate hot keys, request coalescing, jittered TTLs |
| 4 | Queues / workers | Latency climbs non-linearly | Autoscale on queue depth, backpressure, priority queues |
| 5 | Retries | Load multiplies 3–5× | Exponential backoff with jitter, retry budgets, circuit breakers |
| 6 | Fan-out calls | Tail latency: one slow dependency slows all | Timeouts, hedged requests, fallbacks |
| 7 | Cost | Bill grows 10× (or more) | Caching, routing, quotas per tenant |
| 8 | Stateless API | Usually fine | Horizontal autoscaling |

**How to answer "how do you know?":** build a **capacity table** (max throughput per component, current peak, headroom) and run a load test at 2×, 5× and 10×. The component with the smallest headroom breaks first.

**Gotcha:** "Just add more servers" is the wrong answer: it adds more callers to the same database and GPU pool and can make things worse.

---

<a name="q11"></a>
## Q11. (Medium) Cloud vs on-device inference: how do you weigh the privacy, latency and power trade-offs?
> 🏢 **Asked at:** **Qualcomm** (AI Engineer interview) · 📅 2026-11-28 · 🔗 **Master ref:** New (only here)

**Answer:** *(say this first)* "**On-device** wins on **privacy** (the data never leaves the phone), **latency** (no network round trip, works offline) and **serving cost** (no server bill per request). Its limits are model size, memory, battery and heat. **Cloud** wins when you need a **large model**, **frequent updates** or support for **low-end devices**, at the cost of network latency, server cost and sending user data off the device. Power is subtle: on-device compute drains the battery, but sending large data (video, audio) over the radio also costs energy, so local inference on an efficient NPU can be cheaper overall. In practice I'd go **hybrid**: a small quantised model on-device handles most requests, and hard cases are sent to the cloud with the user's consent."

| Factor | On-device | Cloud |
|---|---|---|
| Privacy | Data stays local | Data leaves the device; needs encryption, consent, retention policy |
| Latency | ~10–50 ms, no network, works offline | 50–500 ms+, depends on the network |
| Power / heat | Uses battery; sustained load causes thermal throttling | Radio transmission energy; nothing heavy locally |
| Model size and quality | Must fit: quantised INT8/INT4, ~1–8B parameters for LLMs | Any size |
| Cost at scale | ~0 per request (the user's hardware) | GPU cost per request |
| Updates | App or model download; fragmented versions | Instant, one version |
| Model IP | Model shipped to devices (can be extracted) | Model stays on the server |

**Decision flow:**
```text
Is the data sensitive, or must it work offline / under ~50 ms?
     ├─ yes ─► Can a quantised model meet the quality bar on the target devices?
     │             ├─ yes ─► ON-DEVICE
     │             └─ no  ─► HYBRID: on-device first, cloud fallback for hard cases (with consent)
     └─ no  ─► Is request volume huge (server cost) or the model small?
                   ├─ yes ─► on-device or hybrid
                   └─ no  ─► CLOUD
```

**Making on-device work:** quantisation (INT8/INT4), pruning, distillation into a smaller model; run on the **NPU** (much more energy-efficient than CPU/GPU for neural networks) through runtimes such as Qualcomm AI Engine Direct / QNN, LiteRT (TensorFlow Lite), ONNX Runtime, or Core ML on Apple devices. Measure latency, memory and battery drain on the **slowest target device**.

**Examples:** keyboard next-word prediction and wake-word detection → on-device; summarising a 100-page PDF with a large model → cloud; voice assistant → wake word on-device, complex question in the cloud (hybrid).

**Gotcha:** "On-device is always private" isn't automatic: telemetry, crash logs and cloud fallbacks can still send data. Design those paths explicitly.

---

<a name="q12"></a>
## Q12. (Hard) Design a demand-forecasting system for dark stores.
> 🏢 **Asked at:** **Amazon** (Applied Scientist II interview) · 📅 2026-11-30 · 🔗 **Master ref:** [Python Data & AI · Q18](../Python/07_Data_and_AI.md#q18)

**Answer:** *(say this first)* "Dark stores are small delivery-only warehouses for 10–30 minute delivery, so the forecast drives **replenishment** (what to stock tomorrow) and **staffing** (riders and pickers per hour). I'd forecast demand per **SKU × store × day** (and per hour for staffing) with one **global gradient-boosting model** over all series, using lag and rolling features, price, promotions, holidays and weather. I'd produce **quantile forecasts**, not one number, because running out of stock costs more than slightly overstocking (except for perishables). A daily batch pipeline writes forecasts to the replenishment system. I'd evaluate with time-based backtests on WAPE and on business metrics: stockouts and waste."

**1. Clarify:** Horizon (next day? next week?) and granularity (day or hour)? Number of SKUs and stores? Perishables? What decision uses the forecast? How long are supplier lead times?

**2. Numbers (example):** 500 stores × 5,000 SKUs = **2.5M time series**; daily forecasts for 7 days ahead; the batch must finish by 2 a.m. for morning orders.

**3. High-level design:**
```text
orders · inventory · stockout flags · prices · promos · holidays · weather · store info
          │ (daily batch)
          ▼
data lake ─► data validation ─► "true demand" correction (sales during stockouts are censored)
          ▼
feature pipeline: lags (1, 7, 14 days), rolling means, day-of-week, promo flag, price change, weather
          ▼
training (weekly): global LightGBM, quantile loss (P50, P75, P90) ─► backtest gate ─► model registry
          ▼
prediction (daily): 2.5M series × 7 days ─► forecasts table ─► replenishment optimiser (order quantities)
          │                                                  └─► staffing plan (hourly forecast)
          ▼
monitoring: WAPE by store/category, bias, stockout rate, waste % ─► alerts, retrain
```

**4. Blocks you need:** data ingestion · data validation · demand correction · feature store · training pipeline · backtesting · model registry · batch prediction · replenishment optimiser · monitoring dashboard · planner override UI (for local events).

**5. Low-level design:**
- **Model choice:** start with a seasonal-naive baseline ("same day last week"); then one global LightGBM across all series (learns shared patterns and handles sparse SKUs); deep models (TFT, DeepAR) only if they beat it in backtests.
- **Censored demand:** if a SKU sold out at 6 p.m., true demand was higher than sales → mark stockout days, impute, or exclude them from training labels.
- **Cold start:** a new store borrows patterns from similar stores (cluster by area, size, demographics); a new SKU uses its category's averages.
- **How much to stock (newsvendor rule):**
```text
optimal service level q* = Cu / (Cu + Co)    Cu = cost of one unit short (lost margin), Co = cost of one unit extra (waste)
Example: Cu = ₹30, Co = ₹10 → q* = 30 / 40 = 0.75 → stock at the P75 forecast
Perishable milk with Co = ₹30, Cu = ₹10 → q* = 0.25 → stock lower
```
- **Accuracy metric (WAPE):**
```text
WAPE = Σ|actual − forecast| / Σ actual
Actual [10, 20, 30], forecast [12, 18, 25] → (2 + 2 + 5) / 60 = 15%
```

**6. Metrics:** WAPE, bias (systematic over- or under-forecasting), pinball loss for quantiles; business: fill rate, stockout rate, waste %, inventory days.

**7. Trade-offs:** global model (scales, shares learning) vs per-series models (2.5M models to manage); daily vs intraday re-forecasting (accuracy vs cost); forecast accuracy matters less than the **decision** quality (stockouts and waste).

**Gotcha:** Never use a random train/test split for time series; it leaks the future. Use rolling-origin backtests (train up to week N, test on week N+1, repeat).

---

<a name="q13"></a>
## Q13. (Hard) Design a real-time fraud detection system that handles thousands of transactions per second.
> 🏢 **Asked at:** **JPMorgan Chase** (AI/ML Engineer interview) · 📅 2026-12-02 · 🔗 **Master ref:** [Python Data & AI · Q24](../Python/07_Data_and_AI.md#q24), [Python Data & AI · Q18](../Python/07_Data_and_AI.md#q18)

**Answer:** *(say this first)* "Fraud scoring sits **inline with payment authorisation**, so it needs a decision in about **50–100 ms**. When a transaction arrives, the scoring service fetches precomputed and streaming **features** from an online feature store (spend in the last hour, distance from home, device risk). A **rules engine** applies hard limits, and a **gradient-boosting model** gives a fraud probability. A **decision layer** approves, asks for step-up authentication (OTP), declines or sends to manual review, using **cost-based thresholds**. All transactions stream to the data lake; chargebacks and analyst labels arrive weeks later and feed weekly retraining. New models run in shadow mode before going live."

**1. Clarify:** Card, UPI or account transfers? Volume and peak TPS? Latency budget inside authorisation? Can we add friction (OTP)? Regulatory needs (explainability, audit)?

**2. Numbers (example):** 5,000 TPS average, 20,000 peak; **p99 < 100 ms** for the whole fraud call; fraud rate ~0.1% (heavy class imbalance).

**3. High-level design:**
```text
payment request ─► authorisation service ─► FRAUD SCORING SERVICE (budget ~80 ms)
                                              │
                    ┌─────────────────────────┼──────────────────────────┐
                    ▼                         ▼                          ▼
            online feature store       rules engine                 ML model (GBDT)
            (Redis: velocity counts,   (sanctions, hard limits,     p(fraud) + top reasons
             avg amount 30d, device,    blocked devices)            (SHAP)
             merchant risk)                   │                          │
                    ▲                         └────────────┬─────────────┘
                    │                                      ▼
   stream processor (Flink) updates            decision: approve │ step-up OTP │ decline │ review queue
   counts per card/device in real time                     │
                    ▲                                      ▼
                    └──── Kafka ◄── every transaction + decision (async) ─► data lake
                                                                            │
                     chargebacks + analyst labels (arrive 30–90 days later) ┘
                                     ▼
                     weekly training ─► backtest ─► shadow mode ─► champion/challenger ─► deploy
```

**4. Blocks you need:**

| Block | Job | Choice |
|---|---|---|
| Scoring API | Low-latency decision | Stateless service, autoscaled, in-memory model |
| Online feature store | Feature lookups in ~5 ms | Redis / Aerospike |
| Stream processor | Real-time velocity features | Flink / Kafka Streams |
| Rules engine | Hard policy, instant updates by the fraud team | Config-driven rules |
| Model | Tabular fraud probability | XGBoost / LightGBM (fast, strong on tabular data, explainable) |
| Case management | Analyst review, labels | Review queue UI |
| Graph features (batch) | Fraud rings: shared devices, cards, addresses | Graph job → features |
| Training + registry | Retrain, compare, roll out | Airflow + MLflow |

**5. Low-level design:**
- **Features:** transactions per card in the last 1 min / 1 h / 24 h; amount ÷ the card's 30-day average; new device or new merchant; distance from the last transaction ÷ time ("impossible travel"); merchant category risk; device shared with flagged accounts.
- **Point-in-time correctness:** training features must be computed **as of the transaction time**, never using later data (leakage).
- **Cost-based threshold (the threshold depends on the amount):**
```text
Decline if  p × amount  >  (1 − p) × C_fp           C_fp = cost of wrongly declining a good customer
C_fp = ₹500:
  ₹20,000 transaction → decline if p > 500 / (20,000 + 500) ≈ 0.024
  ₹500 transaction    → decline if p > 500 / (500 + 500)    = 0.50
```
- **Fallback:** if the model or feature store times out → rules-only decision (never block all payments).

**6. Metrics:** recall and precision at the operating threshold, **PR-AUC** (not accuracy: 99.9% accuracy = "approve everything"), fraud amount caught (value-weighted recall), false decline rate, OTP challenge rate, p99 latency.

**7. Trade-offs:** fraud loss vs customer friction; model complexity vs latency and explainability; label delay means the model always learns from old fraud patterns → add fast rules for new attack patterns.

**Gotcha:** Training only on *approved* transactions creates selection bias: you never see the outcome of what you declined. Keep a tiny random holdout or use the review-queue outcomes.

---

<a name="q14"></a>
## Q14. (Medium) Design an AI-powered financial research assistant using RAG.
> 🏢 **Asked at:** **JPMorgan Chase** (AI/ML Engineer interview) · 📅 2026-12-02 · 🔗 **Master ref:** [LangChain RAG · Q12](../LangChain%20LangGraph/06_RAG.md#q12), [LangChain System Design · Q1](../LangChain%20LangGraph/14_System_Design.md#q1), [LinkedIn RAG · Q3](./04_RAG.md#q3)

**Answer:** *(say this first)* "Analysts ask three kinds of questions, and each needs a different path. **Text questions** ('what risks did the company flag?') go to **RAG** over filings and transcripts. **Number questions** ('revenue trend for 5 years') go to **structured data** through text-to-SQL or a market-data API. **Calculations** (growth %, ratios) go to a **Python tool**. A **router** (a LangGraph agent) picks the path and can decompose comparisons into sub-questions. Every answer has **page-level citations** and an 'as of' date. For a bank, compliance is central: access control by desk (no restricted research leaking), audit logs, no investment advice, and data that stays inside the bank's environment."

**1. Clarify:** Sources (SEC filings, earnings transcripts, internal research, market data)? Users (analysts, bankers)? Companies covered? Can data go to an external LLM? Freshness (filings available within minutes of release)?

**2. Requirements:** cited answers in < 10 s, first token < 2 s; numbers must be exact; filings indexed within 15 minutes of publication; full audit trail.

**3. High-level design:**
```text
INGESTION
SEC EDGAR / transcripts / internal research ─► fetch ─► layout + table parsing ─► chunks with metadata
                                               (ticker, form 10-K/10-Q/8-K, fiscal period, section, page, ACL)
                                               ─► embeddings + BM25 ─► vector DB
market data / fundamentals ──────────────────► warehouse (SQL)

QUERY (LangGraph)
analyst ─► SSO (desk, permissions) ─► router ─┬─ text question   ─► hybrid RAG (filters: ticker, year) ─► rerank
                                              ├─ number question ─► text-to-SQL on read-only views
                                              ├─ calculation     ─► Python tool on retrieved numbers
                                              └─ comparison      ─► decompose → run each branch → merge
                                                       ▼
                                 answer composer: cited [doc, page], "as of" date, disclaimer
                                                       ▼
                                 checks: citation ids valid, numbers match sources ─► analyst (+ feedback)
                                                       ▼
                                 audit log: user, question, sources used, answer
```

**4. Blocks you need:** EDGAR/transcript connectors · table-aware parser · metadata extraction (ticker, period) · hybrid index · warehouse + text-to-SQL · Python calculation tool · router/agent (LangGraph) · reranker · LLM (self-hosted or private endpoint) · citation and number verifier · audit log · evaluation set.

**5. Low-level design:**
- **Metadata filters are critical:** "Apple FY2023 capex" must filter `ticker=AAPL, fiscal_year=2023` before similarity search; otherwise boilerplate from other years competes.
- **Chunking:** section-aware (Item 1A Risk Factors, Item 7 MD&A), tables kept whole with headers.
- **Number check:** every number in the answer must appear in a cited chunk or come from a SQL/tool result.
- **Tool schema:** `get_financials(ticker, metric, start_year, end_year)` → JSON from the warehouse.

**6. Metrics:** a FinanceBench-style golden set: filing-level and page-level retrieval hit rate, numeric exact match, faithfulness, citation accuracy; latency; analyst feedback.

**7. Trade-offs:** agentic routing (flexible, slower) vs a fixed pipeline (fast, predictable) → a fixed router with a few branches first. Long-context models can read a whole 10-K but cost more per question and still need citations.

**Gotcha:** Fiscal years differ from calendar years (Apple's FY ends in September). Store and filter by fiscal period, not by filing date.

**Tie to your project (P2):** "This is FinSight: RAG over SEC filings with Qdrant, BM25, reranking and local models on Ollama. On FinanceBench it finds the right filing 99% of the time and the gold page in the top 10 for 61%, so my next step is page-level ranking, plus the SQL and calculation tools above."

---

<a name="q15"></a>
## Q15. (Hard) Design a cashback system for Swiggy.
> 🏢 **Asked at:** **Swiggy** (Data Scientist II interview) · 📅 2026-12-02 · 🔗 **Master ref:** [Python Data & AI · Q27](../Python/07_Data_and_AI.md#q27)

**Answer:** *(say this first)* "The goal is **incremental orders per rupee of cashback**, not just redemptions. Giving cashback to someone who would have ordered anyway is wasted money. So the core model is **uplift modelling**: predict how much a user's order probability *increases* because of the offer. An **optimiser** then gives offers to the users with the highest uplift × margin per rupee, within the daily budget and per-user caps. The platform side has an **offer service** for eligibility and assignment, a **wallet ledger** that credits cashback after delivery (idempotent, double-entry), **fraud checks** against multi-account abuse, and a permanent **control group** to measure true incremental ROI."

**1. Clarify:** Goal: new-user activation, retention of churning users, or more order frequency? Budget per day? Offer types (flat ₹50, 10% up to ₹100)? Credited instantly or after delivery? Restaurants or Instamart?

**2. Numbers (example):** 20M monthly users; daily budget ₹50 lakh; offers decided in a nightly batch, eligibility checked at checkout in < 50 ms.

**3. High-level design:**
```text
OFFLINE (nightly)
order history · app activity · past campaign results (treatment vs control)
        ▼
features: recency, frequency, order value, discount sensitivity, churn risk, city
        ▼
uplift model: p(order | offer) − p(order | no offer), per offer type
        ▼
optimiser: pick (user, offer) pairs maximising incremental margin within budget and caps
        ▼
offer table {user_id, offer_id, expiry}    + random 10% CONTROL group gets nothing

ONLINE
app open ─► offer service ─► show offer (push / banner)
checkout ─► eligibility check (valid, not used, min order) ─► order placed
delivered ─► cashback ledger: credit wallet (idempotency key = order_id) ─► notification
        │
fraud checks: same device / payment across many accounts, cancel-after-credit patterns
        ▼
measurement: treated vs control → incremental orders, ROI ─► next training data
```

**4. Blocks you need:** feature pipeline · uplift model · budget optimiser · offer service + eligibility rules · notification service · wallet ledger · fraud/abuse detector · experiment/control assignment · ROI dashboard.

**5. Low-level design:**
- **Four kinds of users (say this, it shows understanding):** *sure things* (order anyway → don't give), *persuadables* (order only with an offer → give), *lost causes* (won't order either way → don't give), *sleeping dogs* (offer annoys them → don't give).
- **Uplift with a T-learner:** train model A on users who got an offer in past randomised campaigns and model B on control users; `uplift = A(x) − B(x)`.
- **Who gets it (example):**
```text
User P: p(order | offer) = 0.60, p(order | none) = 0.55 → uplift 0.05
User Q: p(order | offer) = 0.30, p(order | none) = 0.10 → uplift 0.20
₹50 offer, ₹120 margin per order:
  P: 0.05 × 120 = ₹6 incremental margin for an expected cost of 0.60 × 50 = ₹30  → poor
  Q: 0.20 × 120 = ₹24 for an expected cost of 0.30 × 50 = ₹15                     → good
Rank users by incremental margin ÷ expected cost and fill the budget greedily.
```
- **Ledger:** `cashback_ledger(entry_id, user_id, order_id UNIQUE, amount, type: credit|reversal, status, created_at)`; a reversal if the order is cancelled or refunded.
- **ROI:** `ROI = (incremental orders × margin − cashback cost) / cashback cost`, always measured against the control group.

**6. Metrics:** incremental orders and GMV per ₹, ROI, retention of treated vs control, redemption rate, fraud loss rate, budget utilisation.

**7. Trade-offs:** personalised offers (efficient) vs simple flat offers (easy to explain, fewer fairness complaints); long-term effect: users trained to wait for cashback → cap frequency per user.

**Gotcha:** Measuring success by "redemptions" rewards giving cashback to people who would have ordered anyway. Always compare with a holdout.

---

<a name="q16"></a>
## Q16. (Medium) Draw and explain an end-to-end ML pipeline, including its components and data flow.
> 🏢 **Asked at:** **Bain & Company** (AI/ML Engineer interview) · 📅 2026-12-02 · 🔗 **Master ref:** [Python Data & AI · Q15](../Python/07_Data_and_AI.md#q15), [LangChain System Design · Q10](../LangChain%20LangGraph/14_System_Design.md#q10)

**Answer:** *(say this first)* "An ML pipeline is a loop, not a line. **Data** is ingested and **validated**, turned into **features** (stored once and reused for training and serving), a **model is trained** with experiment tracking, **evaluated** against the current model and a baseline, and registered in a **model registry**. It is then **deployed** (batch or online, rolled out with canary or shadow traffic) and **served**. **Monitoring** watches system health, data drift and model quality, and when quality drops or new labels arrive, it **triggers retraining**, which closes the loop. Each step produces a **versioned artifact**, so any prediction can be traced back to the data and code that made it."

**The flowchart:**
```text
 ┌──────────┐   ┌────────────┐   ┌──────────────┐   ┌───────────┐   ┌────────────┐   ┌───────────┐
 │ 1. Data  │──►│ 2. Validate│──►│ 3. Features  │──►│ 4. Train  │──►│ 5. Evaluate│──►│ 6. Registry│
 │ ingestion│   │ (schema,   │   │ (feature     │   │ (tracked  │   │ (vs current│   │ (versioned │
 │ DB, logs,│   │ nulls,     │   │  store:      │   │  runs,    │   │  model,    │   │  model +   │
 │ APIs     │   │ ranges)    │   │  offline +   │   │  tuning)  │   │  slices,   │   │  metrics)  │
 └──────────┘   └────────────┘   │  online)     │   └───────────┘   │  fairness) │   └─────┬─────┘
      ▲                          └──────┬───────┘                   └────────────┘         │
      │                                 │ same feature code                                ▼
      │                                 │                                  ┌───────────────────────────┐
      │                                 └─────────────────────────────────►│ 7. Deploy: batch job or   │
      │                                                                    │ online API; canary/shadow │
      │                                                                    └─────────────┬─────────────┘
      │                                                                                  ▼
      │          ┌──────────────────────────────┐                          ┌───────────────────────────┐
      └──────────│ 9. Retrain trigger           │◄─────────────────────────│ 8. Serve + MONITOR        │
   new data +    │ (schedule, drift alert,      │   drift, quality drop    │ latency, errors, data     │
   labels        │  performance drop)           │                          │ drift, prediction drift,  │
                 └──────────────────────────────┘                          │ business KPIs             │
                                                                           └───────────────────────────┘
```

**Blocks and what each produces:**

| Step | Job | Artifact it produces | Example tools |
|---|---|---|---|
| 1. Ingestion | Pull raw data from DBs, events, APIs | Raw dataset snapshot | Airflow, Kafka, Spark |
| 2. Validation | Check schema, nulls, ranges, distribution | Validation report; stop if bad | Great Expectations |
| 3. Features | Clean, transform, join; point-in-time correct | Feature tables + definitions | Feast, dbt, Spark |
| 4. Training | Fit models, tune hyperparameters | Model file + params + metrics | scikit-learn, XGBoost, PyTorch; MLflow |
| 5. Evaluation | Compare with baseline and current model, check slices and fairness | Evaluation report; go/no-go | MLflow, custom tests |
| 6. Registry | Store versioned models with lineage | Model version (staging → production) | MLflow Model Registry |
| 7. Deployment | Package and release safely | Container image, endpoint | Docker, Kubernetes, CI/CD |
| 8. Serving + monitoring | Predict; watch health, drift, quality | Predictions + logs + dashboards | FastAPI, KServe; Prometheus, Evidently |
| 9. Retraining | Re-run the pipeline on trigger | New candidate model | Orchestrator schedule or alert |

**Batch vs online serving:** batch = predict for everyone on a schedule and write to a table (churn scores every night); online = predict per request behind an API (fraud check at payment). Choose by how fresh the prediction must be.

**Drift check (PSI, population stability index):**
```text
PSI = Σ_bins (actual% − expected%) × ln(actual% / expected%)
< 0.1 stable · 0.1–0.25 moderate shift · > 0.25 significant shift → investigate / retrain
Example, 2 bins: expected [50%, 50%], now [70%, 30%]
PSI = (0.7 − 0.5)·ln(0.7/0.5) + (0.3 − 0.5)·ln(0.3/0.5) = 0.067 + 0.102 = 0.17 → moderate
```
```python
import numpy as np

def psi(expected, actual, bins=10):
    edges = np.quantile(expected, np.linspace(0, 1, bins + 1))
    e = np.histogram(expected, edges)[0] / len(expected)
    a = np.histogram(np.clip(actual, edges[0], edges[-1]), edges)[0] / len(actual)
    e, a = np.clip(e, 1e-6, None), np.clip(a, 1e-6, None)
    return float(np.sum((a - e) * np.log(a / e)))
```

**Follow-ups:**
- **Training–serving skew:** features computed differently in training (SQL) and serving (Python) → one shared feature definition (feature store).
- **Data leakage:** features that use information from after the prediction time → point-in-time joins, time-based splits.
- **Reproducibility:** version data, code, config and model together, so any prediction can be traced.

**Gotcha:** Monitoring "accuracy" in production is often impossible because labels arrive late (fraud: weeks). Monitor input drift and prediction drift as early signals, and accuracy when the labels arrive.
