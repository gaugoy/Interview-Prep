# WebSockets & Streaming
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fourteen questions on real-time features: WebSockets, Server-Sent Events and streaming responses. Very likely in GenAI interviews ("how do you stream LLM tokens to the UI?"). Your WebSocket experience from the Dashakrit video analytics work is useful here.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [How do you create a WebSocket endpoint?](#q1)
2. (Easy) [WebSocket vs SSE vs long polling: which to use?](#q2)
3. (Easy) [What is `StreamingResponse`?](#q3)
4. (Medium) [How do you implement Server-Sent Events?](#q4)
5. (Medium) [How do you manage many WebSocket connections (a connection manager)?](#q5)
6. (Medium) [How do you authenticate WebSockets?](#q6)
7. (Medium) [How do you detect client disconnects during streaming?](#q7)
8. (Medium) [What infrastructure changes do WebSockets/SSE need?](#q8)
9. (Medium) [How do you stream a large file download or CSV export?](#q9)
10. (Hard) [How would you stream LangGraph agent progress (not just tokens)?](#q10)
11. (Hard) [How do you make streams resumable after a disconnect?](#q11)
12. (Hard) [What are WebSocket scaling limits?](#q12)
13. (Hard) [Django Channels vs FastAPI WebSockets: how would you compare them?](#q13)
14. (Hard) [How do you implement a "stop generating" button?](#q14)

---

<a name="q1"></a>
## Q1. (Easy) How do you create a WebSocket endpoint?
**Answer:**
```python
@app.websocket("/ws/{room}")
async def ws_endpoint(websocket: WebSocket, room: str):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"echo: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```
Dependencies work on WebSocket routes too (for auth). Methods: `receive_text/json/bytes`, `send_text/json/bytes`, `close(code)`.

**Django comparison:** Django needs **Django Channels** (consumers, routing, channel layers with Redis) for WebSockets. FastAPI supports them natively through Starlette, with much less setup.

**Tie to your project (Dashakrit):** "I used WebSockets with Redis for live video analytics events; the FastAPI version is a native endpoint plus Redis pub/sub."

---

<a name="q2"></a>
## Q2. (Easy) WebSocket vs SSE vs long polling: which to use?
**Answer:**

| | WebSocket | Server-Sent Events (SSE) | Polling |
|---|---|---|---|
| Direction | Two-way | Server → client only | Client asks repeatedly |
| Protocol | Upgrade to `ws://` | Plain HTTP, `text/event-stream` | Plain HTTP |
| Reconnect | Manual | Built into browser `EventSource` | n/a |
| Proxies/LB | Need upgrade support, sticky sessions | Works with normal HTTP infra | Easy |
| Use for | Chat with interruptions, collaboration, games | LLM token streaming, notifications, progress | Simple status checks |

**How to say it:** "For LLM token streaming I default to SSE: one-way, simple, auto-reconnect, works through normal load balancers. WebSockets when the client also sends messages mid-stream, like 'stop generating' or live collaboration."

---

<a name="q3"></a>
## Q3. (Easy) What is `StreamingResponse`?
**Answer:** A response that sends the body in chunks from a generator (sync or async) instead of building it in memory:

```python
async def gen():
    for i in range(10):
        yield f"chunk {i}\n"
        await asyncio.sleep(0.1)

@app.get("/stream")
async def stream():
    return StreamingResponse(gen(), media_type="text/plain")
```
Use for large files, CSV exports, LLM tokens. `FileResponse` streams files from disk efficiently.

**Django comparison:** `StreamingHttpResponse`; works best in Django under ASGI with an async iterator.

---

<a name="q4"></a>
## Q4. (Medium) How do you implement Server-Sent Events?
**Answer:** Send lines in SSE format: `event: <name>\ndata: <json>\n\n`. Use `sse-starlette`'s `EventSourceResponse` (handles pings, disconnects) or a `StreamingResponse` with `media_type="text/event-stream"`, plus headers `Cache-Control: no-cache` and `X-Accel-Buffering: no` (stops Nginx buffering).

```python
async def events(q: str):
    async for chunk in llm.astream(q):
        yield {"event": "token", "data": chunk.content}
    yield {"event": "done", "data": ""}

@app.get("/chat/stream")
async def chat_stream(q: str):
    return EventSourceResponse(events(q))
```
Browser `EventSource` only does GET; for POST bodies use `fetch` with a stream reader (or `@microsoft/fetch-event-source`).

---

<a name="q5"></a>
## Q5. (Medium) How do you manage many WebSocket connections (a connection manager)?
**Answer:** Keep a dict of `room → set[WebSocket]` in a manager; `connect`, `disconnect`, `broadcast`. This only works within one process. With multiple workers or servers, each holds different sockets, so broadcast through **Redis pub/sub** (or NATS/Kafka): each worker subscribes and forwards to its local sockets. The `broadcaster` library wraps this.

**Django comparison:** This is exactly what Channels' **channel layer** (Redis) provides out of the box.

---

<a name="q6"></a>
## Q6. (Medium) How do you authenticate WebSockets?
**Answer:** Browsers can't set custom headers on WebSocket connections. Options: token in a query parameter (short-lived, one-time ticket from a REST call, because URLs get logged), cookie-based session (check Origin to prevent cross-site WebSocket hijacking), or a first message containing the token before accepting other messages. Validate in a dependency and `close(code=1008)` on failure.

---

<a name="q7"></a>
## Q7. (Medium) How do you detect client disconnects during streaming?
**Answer:** WebSockets raise `WebSocketDisconnect`. For HTTP streams, check `await request.is_disconnected()` inside the generator loop, or rely on cancellation (`asyncio.CancelledError` is raised in the generator when the client leaves); use `try/finally` to stop the LLM call and release resources. This saves tokens and money.

**How to say it:** "If the user closes the tab, I cancel the LLM stream; otherwise we pay for tokens nobody reads."

---

<a name="q8"></a>
## Q8. (Medium) What infrastructure changes do WebSockets/SSE need?
**Answer:** Nginx: `proxy_http_version 1.1`, `Upgrade`/`Connection` headers for WS, `proxy_buffering off` for SSE, longer `proxy_read_timeout`. Load balancers: enable WS, idle timeouts above your heartbeat interval, sticky sessions if state lives in memory. Send heartbeats (ping every 15 to 30 s) to keep connections alive through proxies. Gunicorn/Uvicorn: graceful shutdown timeouts for long connections.

---

<a name="q9"></a>
## Q9. (Medium) How do you stream a large file download or CSV export?
**Answer:** `FileResponse(path)` for files on disk (uses efficient sendfile). For generated CSV, an async generator that queries in batches (`stream_scalars` / `yield_per`) and yields CSV rows, wrapped in `StreamingResponse(media_type="text/csv", headers={"Content-Disposition": "attachment; filename=report.csv"})`. Memory stays flat regardless of size.

---

<a name="q10"></a>
## Q10. (Hard) How would you stream LangGraph agent progress (not just tokens)?
**Answer:** Use `graph.astream(input, config, stream_mode=["updates", "messages", "custom"])` and translate each part into typed SSE events: `node_started`, `tool_call`, `token`, `interrupt` (needs approval), `final`, `error`. The frontend renders a timeline. Include `thread_id` so the client can resume or reconnect.

**Tie to your project (P1):** "For the promotion workflow, the UI could show 'collecting evidence → evaluating → waiting for manager' live, with tokens only for the narrative part."

---

<a name="q11"></a>
## Q11. (Hard) How do you make streams resumable after a disconnect?
**Answer:** Give each event an `id:`; the browser's `EventSource` resends `Last-Event-ID` on reconnect. Store events in Redis Streams (or the LangGraph checkpointer for agent runs) keyed by run id, and replay from that id. Run the generation in a background worker, not tied to the HTTP connection, so a disconnect doesn't kill the run.

---

<a name="q12"></a>
## Q12. (Hard) What are WebSocket scaling limits?
**Answer:** Each connection holds memory and a file descriptor; one Uvicorn worker can hold thousands of idle connections, but broadcasts and per-message work cost CPU. Raise `ulimit -n`, use multiple workers plus a pub/sub backplane, and consider a managed service (Azure Web PubSub, AWS API Gateway WebSockets, Pusher) for very large fan-out.

---

<a name="q13"></a>
## Q13. (Hard) Django Channels vs FastAPI WebSockets: how would you compare them?
**Answer:** Channels gives a full framework: consumers, groups, channel layer, auth middleware integrated with Django sessions, works with the ORM (via `database_sync_to_async`). FastAPI gives a lighter primitive: native endpoints, you add Redis pub/sub and auth yourself, but it's simpler, faster and fully async. If the product is Django-heavy, Channels keeps one stack; for an AI streaming service, FastAPI is simpler.

---

<a name="q14"></a>
## Q14. (Hard) How do you implement a "stop generating" button?
**Answer:** With WebSockets: the client sends `{"type": "stop"}`; the server cancels the asyncio task running the LLM stream. With SSE: the client aborts the fetch (`AbortController`) and the server sees disconnect/cancellation; or call a `POST /runs/{id}/cancel` endpoint that sets a cancel flag in Redis checked by the worker.
