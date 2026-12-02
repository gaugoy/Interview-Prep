# FastAPI for LLM & AI Apps
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Sixteen questions where FastAPI meets your LangChain and LangGraph work. For a GenAI role this is the most important file: it connects your current focus to the API layer. See also [LangChain & LangGraph · Production](../LangChain%20LangGraph/13_Production_and_Django.md).

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [Why is FastAPI the default choice for serving ML and LLM apps?](#q1)
2. (Easy) [How do you expose a LangChain chain as a FastAPI endpoint?](#q2)
3. (Easy) [How do you stream LLM tokens with FastAPI?](#q3)
4. (Medium) [What is LangServe and is it still recommended?](#q4)
5. (Medium) [How do you serve a LangGraph agent with FastAPI (with memory)?](#q5)
6. (Medium) [How do you handle human-in-the-loop approvals over HTTP?](#q6)
7. (Medium) [Where do you put the LLM client, vector store and embedding model?](#q7)
8. (Medium) [How do you protect an LLM endpoint from abuse and cost blow-ups?](#q8)
9. (Medium) [How do you return structured output from an LLM through FastAPI?](#q9)
10. (Medium) [How would you build an MCP server or tool API with FastAPI?](#q10)
11. (Hard) [How do you run long agent jobs without timing out HTTP requests?](#q11)
12. (Hard) [How do you observe and debug LLM endpoints in production?](#q12)
13. (Hard) [How do you handle multiple LLM providers and fallbacks?](#q13)
14. (Hard) [Design an API for a RAG document Q&A system using FastAPI.](#q14)
15. (Hard) [How would you add an AI feature to an existing Django product using FastAPI?](#q15)
16. (Hard) [What are the cost and latency optimisations for an LLM API?](#q16)

---

<a name="q1"></a>
## Q1. (Easy) Why is FastAPI the default choice for serving ML and LLM apps?
**Answer:** (1) Async: LLM calls are slow I/O (seconds), and async lets one worker hold many waiting requests. (2) Streaming (SSE/WebSockets) for tokens is native. (3) Pydantic models match LLM structured output and tool schemas. (4) Automatic docs for quick internal adoption. (5) Lightweight to containerise next to models. LangServe, many vector DB examples, vLLM's OpenAI-compatible server and most AI tutorials use it.

**How to say it:** "LLM APIs spend most of their time waiting and streaming; FastAPI's async and streaming support fit that shape exactly."

---

<a name="q2"></a>
## Q2. (Easy) How do you expose a LangChain chain as a FastAPI endpoint?
**Answer:**
```python
class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    session_id: str

class AskOut(BaseModel):
    answer: str
    sources: list[str]

@app.post("/ask", response_model=AskOut)
async def ask(body: AskIn, chain: Annotated[Runnable, Depends(get_chain)]):
    result = await chain.ainvoke({"question": body.question},
                                 config={"metadata": {"session_id": body.session_id}})
    return AskOut(answer=result["answer"], sources=result["sources"])
```
Build the chain once (lifespan) and inject it; use `ainvoke`/`astream` in async endpoints.

**Tie to your project (P2):** "FinSight's hybrid retrieval pipeline behind a `/ask` endpoint returns the answer plus cited pages."

---

<a name="q3"></a>
## Q3. (Easy) How do you stream LLM tokens with FastAPI?
**Answer:** Async generator over `chain.astream()` or `llm.astream()`, wrapped in SSE:

```python
@app.post("/chat/stream")
async def chat_stream(body: ChatIn):
    async def gen():
        async for chunk in llm.astream(body.messages):
            yield f"data: {json.dumps({'token': chunk.content})}\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
```
Measure time-to-first-token (TTFT), handle disconnects (cancel the stream), send errors as events.

**Django comparison:** Possible in Django with `StreamingHttpResponse` under ASGI, but FastAPI's async stack makes it simpler and cheaper per connection.

---

<a name="q4"></a>
## Q4. (Medium) What is LangServe and is it still recommended?
**Answer:** LangServe added `add_routes(app, chain, path="/chain")` to FastAPI, generating `/invoke`, `/batch`, `/stream`, `/stream_events` and a playground. LangChain now recommends **LangGraph Platform/Server** (LangGraph deployment) for new agent projects, and LangServe is in maintenance mode. Many teams simply write their own FastAPI endpoints for full control over auth, schemas and errors.

**How to say it:** "I prefer explicit FastAPI endpoints for production: my own auth, Pydantic contracts and error format; LangServe was handy for prototypes."

---

<a name="q5"></a>
## Q5. (Medium) How do you serve a LangGraph agent with FastAPI (with memory)?
**Answer:** Compile the graph once in lifespan with an async Postgres checkpointer (`AsyncPostgresSaver`); each request passes `config={"configurable": {"thread_id": conversation_id}}` so state persists per conversation. Endpoints: `POST /threads` (create), `POST /threads/{id}/runs` (invoke or stream), `GET /threads/{id}/state`, `POST /threads/{id}/resume` (human-in-the-loop with `Command(resume=...)`). Check the user owns the thread before every call.

**Tie to your project (P1):** "The promotion workflow pauses for manager approval with `interrupt()`; the API exposes `GET` pending approvals and `POST /resume` with the decision."

---

<a name="q6"></a>
## Q6. (Medium) How do you handle human-in-the-loop approvals over HTTP?
**Answer:** The run streams until LangGraph raises an interrupt; the API returns/streams an `interrupt` event with the payload (what needs approval) and stores status `waiting_for_approval`. The approver later calls `POST /threads/{id}/resume` with `{"decision": "approve", "comment": ...}`; the endpoint invokes the graph with `Command(resume=decision)` and the same `thread_id`. Authorize that only the right role can resume.

---

<a name="q7"></a>
## Q7. (Medium) Where do you put the LLM client, vector store and embedding model?
**Answer:** Create them once in lifespan (`app.state`) and inject via dependencies: they hold connection pools and, for local embeddings (bge-small), model weights in memory. Per-request creation wastes time and memory. For GPU models, run a separate inference server (vLLM, TGI, Ollama, Triton) and call it over HTTP.

**Tie to your project (P2):** "FinSight runs Ollama locally and bge-small embeddings; in an API, the embedding model loads once at startup and Qdrant's client is shared."

---

<a name="q8"></a>
## Q8. (Medium) How do you protect an LLM endpoint from abuse and cost blow-ups?
**Answer:** Auth on every route; per-user rate limits and daily token budgets (Redis counters); input length limits in the Pydantic model; `max_tokens` on outputs; timeouts; prompt-injection and PII guardrails; caching of repeated questions; model routing (small model first); logging cost per request with user id; alerts on spikes.

---

<a name="q9"></a>
## Q9. (Medium) How do you return structured output from an LLM through FastAPI?
**Answer:** Define a Pydantic schema, call `llm.with_structured_output(Schema)`, and use the same schema (or a public subset) as `response_model`. Validate again at the API boundary; on validation failure, retry once with the error message or return a clear 502 "model returned invalid output". Never trust raw LLM JSON.

**Tie to your project (P1/P3):** "Evaluation results and MCP tool outputs are typed models; the API just returns them."

---

<a name="q10"></a>
## Q10. (Medium) How would you build an MCP server or tool API with FastAPI?
**Answer:** Two options: expose regular REST endpoints with strict Pydantic schemas (an agent can call them as tools via OpenAPI), or use the MCP Python SDK (`FastMCP`), which can be mounted into a FastAPI/Starlette app over streamable HTTP; libraries like `fastapi-mcp` turn existing FastAPI endpoints into MCP tools. Either way: scoped auth per tool, read-only by default, input validation, audit log of every call.

**Tie to your project (P3):** "My MCP server over PNI Hub data exposes typed, permission-scoped tools; the same design applies whether the transport is MCP or REST."

---

<a name="q11"></a>
## Q11. (Hard) How do you run long agent jobs without timing out HTTP requests?
**Answer:** Decouple: `POST /runs` enqueues (Celery/ARQ/RabbitMQ) and returns `202` + run id; the worker runs the graph with a checkpointer and publishes events to Redis; `GET /runs/{id}/events` streams SSE from Redis; reconnect with `Last-Event-ID`. Gateways often cut connections at 60 to 100 s, so long work can't live in the request.

---

<a name="q12"></a>
## Q12. (Hard) How do you observe and debug LLM endpoints in production?
**Answer:** LangSmith (or Langfuse/OpenTelemetry GenAI spans) for traces of chains and graphs with the request id, user id and route in metadata; Prometheus metrics for latency, TTFT, tokens and cost per route/model; structured logs; user feedback endpoint (`POST /feedback` linked to trace id) feeding evaluation datasets.

---

<a name="q13"></a>
## Q13. (Hard) How do you handle multiple LLM providers and fallbacks?
**Answer:** A provider-agnostic client layer (LangChain `init_chat_model` or your own interface), `with_fallbacks([backup_llm])`, timeouts and retries per provider, a circuit breaker per provider, and config-driven routing (cheap model for simple queries, strong model for hard ones). Expose the chosen model in response metadata for debugging.

---

<a name="q14"></a>
## Q14. (Hard) Design an API for a RAG document Q&A system using FastAPI.
**Answer:** `POST /documents` (upload, returns 202 + ingestion job; worker parses, chunks, embeds, upserts into the vector DB with tenant metadata), `GET /documents/{id}` (status), `POST /ask` and `POST /ask/stream` (hybrid retrieval → rerank → LLM with citations), `POST /feedback`. Concerns: tenant isolation via metadata filters, auth, rate limits, caching, evaluation dataset from feedback, cost tracking.

**Tie to your project (P2):** "This is FinSight as a service: Qdrant + BM25 hybrid with rerank, with the 99% filing / 61% top-10 page metrics as my regression evaluation."

---

<a name="q15"></a>
## Q15. (Hard) How would you add an AI feature to an existing Django product using FastAPI?
**Answer:** Keep Django as the system of record (users, permissions, data). Build a FastAPI AI service that validates the same Azure AD/JWT tokens, reads data through Django APIs or a read replica, streams responses to the frontend over SSE, and writes results/audit back through a Django API or a queue (RabbitMQ). Deploy and scale it separately (it's I/O heavy and has different dependencies like LangChain and model clients).

**Tie to your project (P4 + P1):** "This is how I'd put the promotion agent next to PNI Hub: Django stays the platform, the agent service is FastAPI, connected by shared identity and RabbitMQ."

**How to say it:** "Separate the AI service: different scaling, dependencies and release cadence, but the same identity and audit trail."

---

<a name="q16"></a>
## Q16. (Hard) What are the cost and latency optimisations for an LLM API?
**Answer:** Streaming (perceived latency), prompt caching (provider-level), response caching (exact or semantic), smaller models via routing, batching for offline jobs, parallel retrieval with `gather`, trimming context/chat history, limiting `max_tokens`, reusing HTTP connections, and placing the service close to the model provider's region.
