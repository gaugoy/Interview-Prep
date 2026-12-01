# Async & Concurrency
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Sixteen questions on async/await, the event loop and the thread pool. This is where interviewers separate people who used FastAPI from people who understand it. Practise explaining the event loop with a simple picture.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What are `async` and `await`?](#q1)
2. (Easy) [Concurrency vs parallelism?](#q2)
3. (Easy) [What is the event loop?](#q3)
4. (Easy) [What happens if you call a blocking function inside `async def`?](#q4)
5. (Medium) [How does FastAPI run plain `def` endpoints and dependencies?](#q5)
6. (Medium) [How do you run several I/O calls concurrently?](#q6)
7. (Medium) [How do you handle CPU-bound work in FastAPI?](#q7)
8. (Medium) [What is the GIL and does it matter for FastAPI?](#q8)
9. (Medium) [Which libraries should you use for async I/O?](#q9)
10. (Medium) [How do you add timeouts and cancellation?](#q10)
11. (Medium) [Is Django async the same as FastAPI async?](#q11)
12. (Hard) [What are common async pitfalls?](#q12)
13. (Hard) [How do you limit concurrency to an external API (e.g. an LLM provider)?](#q13)
14. (Hard) [How do async and sync workers compare under load?](#q14)
15. (Hard) [What is structured concurrency and why does `TaskGroup` matter?](#q15)
16. (Hard) [How would you debug a FastAPI service that is slow under load?](#q16)

---

<a name="q1"></a>
## Q1. (Easy) What are `async` and `await`?
**Answer:** `async def` defines a coroutine: a function that can pause. `await` pauses it until an awaitable (another coroutine, a task, a future) finishes, and gives control back to the **event loop**, which runs other coroutines meanwhile. Nothing runs in parallel on CPU; concurrency comes from switching while waiting on I/O.

**Simple version:** A chef who puts rice on to boil and chops vegetables instead of staring at the pot.

**How to say it:** "Async is cooperative multitasking for I/O: one thread, many tasks, each one politely giving way at every `await`."

---

<a name="q2"></a>
## Q2. (Easy) Concurrency vs parallelism?
**Answer:** **Concurrency** = handling many tasks by interleaving them (async, threads). **Parallelism** = running tasks at the exact same time on multiple CPU cores (multiprocessing, multiple Uvicorn workers). Async gives concurrency for I/O-bound work; multiple processes give parallelism for CPU-bound work.

---

<a name="q3"></a>
## Q3. (Easy) What is the event loop?
**Answer:** A loop that keeps a queue of ready tasks and a list of tasks waiting on I/O. It runs a task until it hits `await`, then switches to another ready task; when I/O completes (socket readable), the waiting task becomes ready again. Uvicorn uses `uvloop` (a fast libuv-based loop) when installed. There is one loop per worker process.

**How to say it:** "If any code holds the loop without awaiting, for a CPU loop or a blocking call, every other request on that worker waits."

---

<a name="q4"></a>
## Q4. (Easy) What happens if you call a blocking function inside `async def`?
**Answer:** It blocks the whole event loop: all concurrent requests on that worker freeze until it returns. Examples: `time.sleep`, `requests.get`, sync DB drivers (psycopg2, pyodbc), reading big files, CPU-heavy pandas or tokenization. Fixes: use the async library (`asyncio.sleep`, `httpx.AsyncClient`, `asyncpg`), declare the endpoint as plain `def` so FastAPI runs it in the threadpool, or offload with `await run_in_threadpool(fn, ...)` / `asyncio.to_thread(fn)`.

**How to say it:** "This is the number one FastAPI production bug I'd look for in a code review."

---

<a name="q5"></a>
## Q5. (Medium) How does FastAPI run plain `def` endpoints and dependencies?
**Answer:** In AnyIO's worker thread pool (default limit 40 tokens). So sync code doesn't block the loop, but concurrency is capped at the pool size; with 40 slow sync requests the 41st waits. You can raise the limit via `anyio.to_thread.current_default_thread_limiter().total_tokens = 100` at startup. Sync dependencies also run in the threadpool.

**Django comparison:** Gunicorn sync workers give one thread per request too; Django's `sync_to_async` uses a thread executor in the same way.

---

<a name="q6"></a>
## Q6. (Medium) How do you run several I/O calls concurrently?
**Answer:** `asyncio.gather` or `asyncio.TaskGroup` (Python 3.11+):

```python
async with asyncio.TaskGroup() as tg:
    user_t = tg.create_task(get_user(uid))
    orders_t = tg.create_task(get_orders(uid))
    recs_t = tg.create_task(get_recommendations(uid))
return {"user": user_t.result(), "orders": orders_t.result(), "recs": recs_t.result()}
```
Three calls of 300 ms each take about 300 ms instead of 900 ms. `TaskGroup` cancels the others if one fails. Note: one SQLAlchemy `AsyncSession` cannot run concurrent queries; use separate sessions.

**Tie to your project (P2/P3):** "Hybrid retrieval does dense and BM25 search at the same time and fuses the results; in async code that's a `gather`."

---

<a name="q7"></a>
## Q7. (Medium) How do you handle CPU-bound work in FastAPI?
**Answer:** Don't do it on the event loop. Options: (1) plain `def` endpoint (threads help only if the library releases the GIL, like NumPy); (2) `ProcessPoolExecutor` via `loop.run_in_executor` for true parallelism; (3) a task queue (Celery, ARQ, Dramatiq) with separate workers and return a job id; (4) a separate inference server (Triton, vLLM, TorchServe) for models.

**How to say it:** "FastAPI should be the traffic cop, not the factory. Heavy work goes to workers or a model server."

---

<a name="q8"></a>
## Q8. (Medium) What is the GIL and does it matter for FastAPI?
**Answer:** The Global Interpreter Lock lets only one thread execute Python bytecode at a time in CPython. For I/O it doesn't matter (the GIL is released while waiting). For CPU work, threads don't run in parallel, so you scale with multiple processes (Uvicorn/Gunicorn workers). Python 3.13+ offers an experimental free-threaded build without the GIL, but most production stacks still assume it.

---

<a name="q9"></a>
## Q9. (Medium) Which libraries should you use for async I/O?
**Answer:** HTTP: `httpx.AsyncClient` or `aiohttp` (not `requests`). Postgres: `asyncpg` or `psycopg` 3 async, via SQLAlchemy 2.0 async. Redis: `redis.asyncio`. MongoDB: `motor`/PyMongo async. Files: `aiofiles` or `anyio`. AWS: `aioboto3`. LLMs: `AsyncOpenAI`, `AsyncAnthropic`, LangChain `ainvoke`/`astream`. MSSQL has weaker async support (`aioodbc`), so often run pyodbc in threads.

**Tie to your project (P4):** "PNI Hub talks to MSSQL through pyodbc; in a FastAPI service I'd keep those calls in sync `def` endpoints or `to_thread` rather than fake async."

---

<a name="q10"></a>
## Q10. (Medium) How do you add timeouts and cancellation?
**Answer:** `asyncio.timeout(5)` (3.11+) or `asyncio.wait_for(coro, 5)`; client timeouts (`httpx.AsyncClient(timeout=10)`). When a client disconnects, Starlette may cancel the task; check `await request.is_disconnected()` in long streams. Always set timeouts on external calls, or one slow provider will exhaust your workers.

---

<a name="q11"></a>
## Q11. (Medium) Is Django async the same as FastAPI async?
**Answer:** No. Django supports `async def` views on ASGI, async middleware and async ORM methods (`aget`, `acreate`, `async for`). But the ORM still runs queries through a thread executor (`sync_to_async`) for most backends, transactions in async mode are limited, and many third-party packages are sync. So you get async views but less true end-to-end async. FastAPI with SQLAlchemy async + asyncpg is async down to the socket.

**How to say it:** "Django is async-capable; FastAPI is async-native. For mostly CRUD that difference rarely matters; for streaming and fan-out to many services it does."

---

<a name="q12"></a>
## Q12. (Hard) What are common async pitfalls?
**Answer:**
- Forgetting `await` (you get a coroutine object, and a "never awaited" warning).
- Blocking calls in `async def`.
- Creating a new client per request (losing connection pooling).
- Sharing one DB session across concurrent tasks.
- Fire-and-forget `asyncio.create_task` without keeping a reference (the task can be garbage collected; exceptions get lost).
- Unbounded `gather` over thousands of items (use a `Semaphore` to limit concurrency and respect rate limits).
- Mixing event loops (calling `asyncio.run` inside a running loop).

---

<a name="q13"></a>
## Q13. (Hard) How do you limit concurrency to an external API (e.g. an LLM provider)?
**Answer:** An `asyncio.Semaphore(10)` shared app-wide; `async with sem:` around each call. Add retries with exponential backoff and jitter (`tenacity`) on 429/5xx, and respect `Retry-After`. For multiple workers, use a distributed limiter in Redis.

**Tie to your project (P1):** "Evaluating many promotion cases fans out LLM calls; a semaphore plus backoff keeps us inside provider rate limits."

---

<a name="q14"></a>
## Q14. (Hard) How do async and sync workers compare under load?
**Answer:** Sync (Django on Gunicorn): concurrency = workers × threads; each slow I/O call holds a thread, so 100 concurrent requests that each wait 2 s on an LLM need about 100 threads. Async (FastAPI on Uvicorn): one worker can hold thousands of waiting requests with little memory. Under CPU load they behave the same. Async also suffers more from a single bad blocking call.

**How to say it:** "For LLM endpoints that spend 95% of their time waiting on the model, async is a big win in memory and cost."

---

<a name="q15"></a>
## Q15. (Hard) What is structured concurrency and why does `TaskGroup` matter?
**Answer:** Structured concurrency means child tasks never outlive the block that started them: if one fails, the others are cancelled and the error propagates. `asyncio.TaskGroup` (and AnyIO task groups, which Starlette uses) give this; bare `create_task` does not. It prevents orphan tasks and lost exceptions.

---

<a name="q16"></a>
## Q16. (Hard) How would you debug a FastAPI service that is slow under load?
**Answer:** (1) Check if the event loop is blocked: enable asyncio debug mode (`PYTHONASYNCIODEBUG=1` logs slow callbacks over 100 ms) or use `py-spy dump` / `py-spy top` on the worker. (2) Look at p95 latency per endpoint and DB/HTTP spans in tracing (OpenTelemetry). (3) Check threadpool saturation (many sync endpoints). (4) Check DB pool exhaustion (`QueuePool limit reached`). (5) Check CPU per worker; scale workers or move CPU work out.

**How to say it:** "Slow FastAPI under load is usually one of three things: a blocked loop, an exhausted connection pool, or a slow downstream call without a timeout."
