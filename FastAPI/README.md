# ⚡ FastAPI — Interview Preparation (with Django comparisons)

All common FastAPI interview questions, split by topic, from basics to system design (FastAPI 0.115+, Pydantic v2, SQLAlchemy 2.0). Written for a Django engineer: most answers include a **Django comparison** so you can answer the inevitable "how is this different from Django?" follow-up. Difficulty: **(Easy)** · **(Medium)** · **(Hard)**.

- **[Question_Bank.md](./Question_Bank.md)** — every question in one list (fastest way to revise).
- Related: [LangChain & LangGraph](../LangChain%20LangGraph/README.md) · Python Coding Round (hands-on rounds, separate folder).

## Topic files

| File | What's inside | Questions |
|---|---|---|
| [FastAPI Fundamentals](./01_FastAPI_Fundamentals.md) | What FastAPI is, ASGI vs WSGI, Starlette, sync vs async, FastAPI vs Django vs Flask | 16 |
| [Routing, Parameters & Responses](./02_Routing_and_Parameters.md) | Path/query/body params, response_model, status codes, APIRouter, pagination, versioning | 15 |
| [Pydantic & Validation](./03_Pydantic_and_Validation.md) | Pydantic v2, Field, validators, Create/Update/Read schemas, settings, 422 errors | 16 |
| [Dependency Injection](./04_Dependency_Injection.md) | Depends, yield dependencies, caching, role checks, overrides, DI vs Django middleware | 15 |
| [Async & Concurrency](./05_Async_and_Concurrency.md) | Event loop, blocking calls, threadpool, gather/TaskGroup, CPU work, Django async | 16 |
| [Database, SQLAlchemy & Migrations](./06_Database_and_SQLAlchemy.md) | SQLAlchemy 2.0 vs Django ORM, Alembic, N+1, transactions, pooling, multiple DBs | 16 |
| [Authentication & Security](./07_Auth_and_Security.md) | OAuth2, JWT, refresh tokens, Azure AD, permissions, CORS, CSRF, rate limits | 16 |
| [Middleware, Errors, Lifespan & Background Tasks](./08_Middleware_Errors_Background.md) | Middleware, exception handlers, lifespan, BackgroundTasks vs Celery, tracing | 15 |
| [Testing](./09_Testing.md) | TestClient, async tests, dependency overrides, DB isolation, testing LLM endpoints | 14 |
| [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) | WebSockets, SSE, StreamingResponse, Channels comparison, streaming agents | 14 |
| [Deployment & Performance](./11_Deployment_and_Performance.md) | Uvicorn vs Gunicorn, workers, Docker, Nginx, caching, scaling, zero downtime | 15 |
| [Project Structure & API Design](./12_Project_Structure_and_API_Design.md) | Folder layout, service layer, REST design, docs, versioning, project template | 14 |
| [FastAPI for LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) | Serving LangChain/LangGraph, token streaming, HITL over HTTP, MCP, RAG API | 16 |
| [Django vs FastAPI & Scenario Questions](./14_Django_vs_FastAPI_and_Scenarios.md) | Concept map, Django Ninja, migration plan, scenario and design questions | 15 |

## Suggested reading order

1. **Fundamentals** ([01](./01_FastAPI_Fundamentals.md)), **Pydantic** ([03](./03_Pydantic_and_Validation.md)), **Dependency Injection** ([04](./04_Dependency_Injection.md)) and **Async** ([05](./05_Async_and_Concurrency.md)): asked in almost every FastAPI interview.
2. **Database** ([06](./06_Database_and_SQLAlchemy.md)) and **Auth** ([07](./07_Auth_and_Security.md)): where Django gives you everything and FastAPI doesn't, so interviewers probe them.
3. **LLM & AI Apps** ([13](./13_FastAPI_for_LLM_and_AI_Apps.md)) and **Streaming** ([10](./10_WebSockets_and_Streaming.md)) for GenAI roles.
4. **Django vs FastAPI** ([14](./14_Django_vs_FastAPI_and_Scenarios.md)) the day before the interview.

## How to use this guide

213 questions across 14 topic files. Each answer follows the same frame: **the answer → a simple version → the Django comparison → how to say it → how to tie it to your project**. Read one or two files a day, say the "How to say it" lines out loud, and write a small endpoint by hand for each code sample.

**Answer framework for every question (60 to 90 seconds):**

1. Definition in one sentence.
2. How it works, in two or three steps (a tiny code example if they let you).
3. "In Django, the equivalent is …" (one line; this is your unfair advantage).
4. A trade-off or failure mode (this is what sounds senior).
5. "In my project …" with one concrete detail.

**Your anchor projects** (same codes as the LangChain guide):

| Code | Project | FastAPI angle |
| --- | --- | --- |
| P1 | Promotion workflow automation at Qualcomm (LangChain + LangGraph) | Serving an agent over HTTP: streaming, `thread_id`, human approval via a resume endpoint |
| P2 | FinSight RAG over SEC filings (Qdrant, BM25, rerank, Ollama) | A RAG `/ask` API: models loaded in lifespan, parallel retrieval with `gather`, evaluation |
| P3 | MCP server over PNI Hub data | Typed, permission-scoped tool APIs; Pydantic schemas as tool contracts |
| P4 | PNI Hub platform (Django, DRF, Postgres + MSSQL, Redis, RabbitMQ, Azure AD) | Your Django baseline for every comparison: 40+ APIs, multi-DB routers, Azure AD, queues |
| — | Dashakrit video analytics (WebSockets, Redis) | Real-time WebSocket experience for the streaming questions |

**Guesses I made** (correct me and I'll update the answers):

- I assumed you haven't shipped a production FastAPI service yet, so the "tie to project" lines describe how you *would* build things in FastAPI based on your Django and AI work. If you have used FastAPI (for example in FinSight or an internal tool), replace those lines with what you actually did.
- Version details assume FastAPI 0.115+ with Pydantic v2 and SQLAlchemy 2.0 (late 2025 / 2026). Small APIs (CLI commands, SSE helpers) change often, so check the docs if an interviewer pushes on a specific name.

## The 60-second "FastAPI vs Django" answer

"Both are great; they solve different problems. Django is batteries-included: ORM, migrations, admin, auth, sessions, CSRF, all integrated, which is why I built PNI Hub on Django and DRF. FastAPI is API-first and async-native: type hints drive validation through Pydantic, dependency injection replaces middleware-and-decorator tricks, and OpenAPI docs come for free. It shines for microservices, streaming and LLM serving, where requests spend most of their time waiting. In a real system I'd often use both: Django as the system of record, FastAPI for the AI and real-time services, sharing Azure AD tokens and a message queue."

## Rapid-fire round (one-line answers)

| Question | One-line answer |
| --- | --- |
| FastAPI is built on? | Starlette (web/ASGI) + Pydantic (validation). |
| ASGI vs WSGI? | Async, many connections per worker, WebSockets vs sync, one request per thread. |
| Default docs URLs? | `/docs` (Swagger UI), `/redoc`, `/openapi.json`. |
| Validation error status code? | 422 Unprocessable Entity. |
| Where does a plain `def` endpoint run? | In a threadpool (AnyIO, ~40 threads). |
| Biggest async mistake? | Blocking calls (`time.sleep`, `requests`, sync DB) inside `async def`. |
| What does `response_model` do? | Validates, filters and documents the output. |
| Partial update trick? | `model_dump(exclude_unset=True)`. |
| ORM mode in Pydantic v2? | `ConfigDict(from_attributes=True)`. |
| `.dict()` in v2? | `model_dump()`. |
| Dependency with cleanup? | A `yield` dependency. |
| Are dependencies cached? | Yes, once per request (`use_cache=False` to disable). |
| Mock auth in tests? | `app.dependency_overrides[get_current_user] = ...`. |
| Startup/shutdown hook? | `lifespan` async context manager (replaces `on_event`). |
| BackgroundTasks vs Celery? | In-process, after response, not durable vs durable queue with retries. |
| Migration tool? | Alembic. |
| `select_related` in SQLAlchemy? | `joinedload`; `prefetch_related` ≈ `selectinload`. |
| Password hashing? | Argon2 or bcrypt (e.g. `pwdlib`). |
| 401 vs 403? | Not authenticated vs authenticated but not allowed. |
| CSRF built in? | No (Django has it); needed only for cookie auth. |
| Stream LLM tokens? | `StreamingResponse`/SSE over `astream()`. |
| WebSockets in Django? | Needs Channels; FastAPI has them natively. |
| Production server? | Uvicorn (workers) or Gunicorn with Uvicorn workers; one process per container in K8s. |
| Config management? | `pydantic-settings` `BaseSettings`. |
| FastAPI-style API inside Django? | Django Ninja. |

## Your closing question

When asked "Any questions for us?": "Do your FastAPI services run async end to end, and how do they sit alongside your Django or other core systems for auth and data?"
