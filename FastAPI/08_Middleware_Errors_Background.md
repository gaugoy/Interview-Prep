# Middleware, Errors, Lifespan & Background Tasks
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fifteen questions on the request lifecycle around your endpoints: middleware, exception handling, startup/shutdown, and running work after the response. Strong Django comparisons here: middleware, signals, `AppConfig.ready()`, Celery.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What is middleware in FastAPI?](#q1)
2. (Easy) [How do you handle errors in FastAPI?](#q2)
3. (Easy) [What are background tasks?](#q3)
4. (Medium) [BackgroundTasks vs Celery (or ARQ, RQ, Dramatiq): when to use which?](#q4)
5. (Medium) [What is the lifespan event and why did it replace `on_event`?](#q5)
6. (Medium) [`BaseHTTPMiddleware` vs pure ASGI middleware?](#q6)
7. (Medium) [How do you add a request id and structured logging?](#q7)
8. (Medium) [How do you return a consistent error format across the API?](#q8)
9. (Medium) [How do you serve static files and templates?](#q9)
10. (Medium) [What are event hooks equivalent to Django signals?](#q10)
11. (Hard) [In what order do middleware, dependencies, exception handlers and background tasks run?](#q11)
12. (Hard) [How do you handle exceptions inside a `StreamingResponse`?](#q12)
13. (Hard) [How would you implement a circuit breaker and retries for downstream calls?](#q13)
14. (Hard) [How do you add OpenTelemetry tracing and metrics?](#q14)
15. (Hard) [How do you implement idempotency for POST endpoints?](#q15)

---

<a name="q1"></a>
## Q1. (Easy) What is middleware in FastAPI?
**Answer:** Code that wraps every request and response. Simple form:

```python
@app.middleware("http")
async def add_timing(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{time.perf_counter() - start:.3f}"
    return response
```
Built-ins (from Starlette): `CORSMiddleware`, `GZipMiddleware`, `TrustedHostMiddleware`, `HTTPSRedirectMiddleware`, `SessionMiddleware`.

**Django comparison:** Same onion concept as Django `MIDDLEWARE` with `__call__(request)` / `get_response`. Order: in Django the list is top-down on the request; in FastAPI the **last added** middleware is the outermost.

---

<a name="q2"></a>
## Q2. (Easy) How do you handle errors in FastAPI?
**Answer:** Raise `HTTPException(status_code, detail, headers)` for expected HTTP errors. Define domain exceptions (`OrderNotFound`) and register handlers with `@app.exception_handler(OrderNotFound)` that return a `JSONResponse`. Override `RequestValidationError` for 422 format and `StarletteHTTPException` for all HTTP errors. Unhandled exceptions become 500 (add a catch-all handler or middleware to log them with a request id).

**Django comparison:** DRF's `EXCEPTION_HANDLER` setting and `APIException` subclasses (`NotFound`, `PermissionDenied`); Django's `handler404/500` views.

**How to say it:** "Services raise domain exceptions; one handler maps them to HTTP codes. Business code never imports `HTTPException`."

---

<a name="q3"></a>
## Q3. (Easy) What are background tasks?
**Answer:** `BackgroundTasks` runs a function **after** the response is sent, in the same process:

```python
@app.post("/signup")
async def signup(user: UserCreate, tasks: BackgroundTasks):
    new = await create_user(user)
    tasks.add_task(send_welcome_email, new.email)
    return new
```
Good for small, non-critical work: emails, logging, cache warm-up. Not durable: if the worker crashes or restarts, the task is lost; no retries, no monitoring.

**Django comparison:** Django has no built-in equivalent (Django 6.0 introduces a tasks framework); people use Celery. `BackgroundTasks` is lighter but not a Celery replacement.

---

<a name="q4"></a>
## Q4. (Medium) BackgroundTasks vs Celery (or ARQ, RQ, Dramatiq): when to use which?
**Answer:** **BackgroundTasks**: fire-and-forget, under a few seconds, OK to lose occasionally. **Task queue**: anything that must not be lost, needs retries, scheduling (beat/cron), runs long or CPU-heavy, must scale separately, or needs status tracking. ARQ is async-native (Redis); Celery is the mature standard (RabbitMQ/Redis).

**Tie to your project (P4):** "PNI Hub uses RabbitMQ for async jobs. From FastAPI I'd publish the same way and keep BackgroundTasks only for small things like audit logging."

---

<a name="q5"></a>
## Q5. (Medium) What is the lifespan event and why did it replace `on_event`?
**Answer:** `lifespan` is an async context manager passed to `FastAPI(lifespan=...)`: code before `yield` runs at startup (open DB pool, load ML model, create HTTP client), code after `yield` at shutdown (close them). It replaced `@app.on_event("startup"/"shutdown")` (deprecated) because one function keeps setup and teardown together and shares variables.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = load_embedding_model()
    app.state.redis = redis.asyncio.from_url(settings.redis_url)
    yield
    await app.state.redis.aclose()
```

**Django comparison:** `AppConfig.ready()` for startup; Django has no clean shutdown hook.

---

<a name="q6"></a>
## Q6. (Medium) `BaseHTTPMiddleware` vs pure ASGI middleware?
**Answer:** `@app.middleware("http")` / `BaseHTTPMiddleware` is easy but has overhead and historically had issues with streaming responses, background tasks and contextvars. Pure ASGI middleware (a class with `async def __call__(self, scope, receive, send)`) is faster and streaming-safe; prefer it for high-traffic or streaming services (SSE/LLM tokens).

---

<a name="q7"></a>
## Q7. (Medium) How do you add a request id and structured logging?
**Answer:** Middleware reads `X-Request-ID` or generates a UUID, stores it in a `contextvars.ContextVar`, adds it to the response header; a logging filter (or `structlog`) adds it to every log line. Libraries: `asgi-correlation-id`. Pass it to downstream calls and LLM traces (LangSmith metadata) to correlate.

**Django comparison:** Same idea with `django-guid` or custom middleware + `threading.local`; in async code you must use `contextvars`, not thread locals.

---

<a name="q8"></a>
## Q8. (Medium) How do you return a consistent error format across the API?
**Answer:** Define an `ErrorResponse` model (`code`, `message`, `details`, `request_id`), register handlers for `HTTPException`, `RequestValidationError`, your `AppError` base class and `Exception`, and document it with `responses={404: {"model": ErrorResponse}}`. Consider RFC 9457 "Problem Details" (`application/problem+json`).

---

<a name="q9"></a>
## Q9. (Medium) How do you serve static files and templates?
**Answer:** `app.mount("/static", StaticFiles(directory="static"), name="static")` and `Jinja2Templates(directory="templates")` returning `templates.TemplateResponse(request, "page.html", {...})`. In production, serve static files from Nginx or a CDN.

**Django comparison:** `django.contrib.staticfiles` + `collectstatic` and Django templates are much more complete. For a server-rendered site, Django wins; FastAPI is API-first.

---

<a name="q10"></a>
## Q10. (Medium) What are event hooks equivalent to Django signals?
**Answer:** FastAPI has no signals. Options: call functions explicitly in the service layer (clearer), SQLAlchemy ORM events (`@event.listens_for(User, "after_insert")`) for model-level hooks, or publish domain events to a queue (RabbitMQ, Redis streams) for decoupled consumers.

**Django comparison:** `post_save`, `pre_delete` signals. **How to say it:** "Signals hide control flow; in FastAPI I prefer explicit calls or a message bus."

---

<a name="q11"></a>
## Q11. (Hard) In what order do middleware, dependencies, exception handlers and background tasks run?
**Answer:** Request: outer middleware → inner middleware → `ExceptionMiddleware` → router → dependencies (setup part) → endpoint. Response: dependency `yield` exits → response sent → background tasks run → middleware sees the response on the way out (the response object is returned before the body finishes for streaming). Exceptions raised in endpoints/dependencies are caught by exception handlers (inside middleware); 500 errors are handled by `ServerErrorMiddleware` at the outermost layer.

---

<a name="q12"></a>
## Q12. (Hard) How do you handle exceptions inside a `StreamingResponse`?
**Answer:** Once headers (status 200) are sent, you can't change the status code. Catch errors inside the generator and send an error event in the stream (`event: error` in SSE, or a JSON line with `{"error": ...}`), then close. Log with the request id. Clients must handle in-stream errors.

**Tie to your project (P1):** "When streaming agent output, a failed tool call is sent as an error event, not an HTTP 500."

---

<a name="q13"></a>
## Q13. (Hard) How would you implement a circuit breaker and retries for downstream calls?
**Answer:** Retries with exponential backoff and jitter (`tenacity`) only for idempotent calls and retryable errors (timeouts, 429, 502/503). A circuit breaker (`purgatory`, `aiobreaker` or custom with Redis) stops calling a failing dependency for a cool-down, returning a fallback (cached answer, smaller model) or a fast 503. Always combine with timeouts.

---

<a name="q14"></a>
## Q14. (Hard) How do you add OpenTelemetry tracing and metrics?
**Answer:** `opentelemetry-instrumentation-fastapi` (`FastAPIInstrumentor.instrument_app(app)`) plus instrumentations for SQLAlchemy, httpx, Redis; export to Jaeger/Tempo/Datadog/Azure Monitor. Metrics with `prometheus-fastapi-instrumentator` (`/metrics` endpoint: latency histograms, request counts, in-progress). Add LLM-specific spans (tokens, cost, model) or use LangSmith for the LLM layer.

**Django comparison:** `opentelemetry-instrumentation-django`, `django-prometheus`. **Tie (Techbulls):** "I set up Grafana monitoring before; the same dashboards apply."

---

<a name="q15"></a>
## Q15. (Hard) How do you implement idempotency for POST endpoints?
**Answer:** Client sends `Idempotency-Key`; a dependency checks Redis/DB: if the key was seen, return the stored response; if in progress, return 409; otherwise run, store result with TTL. Essential for payments and for LLM/agent job submission where clients retry on timeouts.
