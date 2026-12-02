# Django vs FastAPI & Scenario Questions
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fifteen comparison, migration and design questions, plus a concept map from Django to FastAPI. Read this file last, the day before the interview: it is the one that lets you answer every "how is this different from Django?" follow-up.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [Map Django/DRF concepts to their FastAPI equivalents.](#q1)
2. (Easy) [Why would a company move from Django to FastAPI, or not?](#q2)
3. (Easy) [You know Django well. How quickly can you be productive in FastAPI, and why?](#q3)
4. (Medium) [Compare Django ORM QuerySets and SQLAlchemy queries with an example.](#q4)
5. (Medium) [Compare DRF serializers and Pydantic models in depth.](#q5)
6. (Medium) [Compare authentication in Django and FastAPI.](#q6)
7. (Medium) [Compare performance: is FastAPI always faster than Django?](#q7)
8. (Medium) [Django Ninja vs FastAPI?](#q8)
9. (Medium) [Scenario: design a FastAPI CRUD service for "projects" with auth, pagination and tests. Walk me through it.](#q9)
10. (Medium) [Scenario: an endpoint is slow only under concurrent load. What do you check?](#q10)
11. (Hard) [Scenario: design a notification system that pushes real-time updates to users.](#q11)
12. (Hard) [Scenario: migrate a Django REST API to FastAPI gradually. What's your plan?](#q12)
13. (Hard) [Scenario: design a high-traffic URL shortener API in FastAPI.](#q13)
14. (Hard) [Scenario: you must expose an LLM agent to 5,000 internal users. Design the API layer.](#q14)
15. (Hard) [What questions should you ask the interviewer about their FastAPI stack?](#q15)

---

<a name="q1"></a>
## Q1. (Easy) Map Django/DRF concepts to their FastAPI equivalents.
**Answer:**

| Django / DRF | FastAPI |
|---|---|
| `urls.py`, `path()`, `include()` | `@app.get`, `APIRouter`, `include_router` |
| Views / ViewSets | Path operation functions |
| Serializers / ModelSerializer | Pydantic models (`BaseModel`) |
| `serializer.is_valid()` | Automatic validation (422) |
| `request.user` + auth middleware | `get_current_user` dependency |
| `permission_classes` | Dependencies (`require_role`), `Security` scopes |
| Middleware | Middleware (Starlette / ASGI) |
| Django ORM | SQLAlchemy / SQLModel / Tortoise |
| `makemigrations` / `migrate` | Alembic `revision --autogenerate` / `upgrade head` |
| `settings.py` | `pydantic-settings` `BaseSettings` |
| `AppConfig.ready()` | `lifespan` |
| Signals | Explicit service calls, SQLAlchemy events, message bus |
| `transaction.atomic`, `ATOMIC_REQUESTS` | `session.begin()`, `yield` dependency |
| DRF throttling | `slowapi` / Redis limiter |
| DRF pagination classes | Query params + custom/library pagination |
| drf-spectacular | Built-in OpenAPI `/docs` |
| Django Channels | Native WebSockets |
| Django admin | SQLAdmin / starlette-admin (third party) |
| `TestCase`, `APIClient`, `force_authenticate` | pytest, `TestClient`, `dependency_overrides` |
| `manage.py` commands | Typer CLI scripts |
| Celery | Celery / ARQ (BackgroundTasks for tiny jobs) |

**How to say it:** "Most Django concepts have a FastAPI equivalent; the difference is Django gives them to you integrated, FastAPI lets you choose and wire them."

---

<a name="q2"></a>
## Q2. (Easy) Why would a company move from Django to FastAPI, or not?
**Answer:** **Reasons to move (or add FastAPI):** new API-only microservices, high concurrency/streaming, ML/LLM serving, need for typed contracts and auto docs, async integrations. **Reasons not to:** big existing Django codebase, heavy reliance on admin, ORM, auth and the Django ecosystem; team expertise; mostly CRUD where async gives little benefit. A rewrite rarely pays off; adding FastAPI services beside Django usually does.

---

<a name="q3"></a>
## Q3. (Easy) You know Django well. How quickly can you be productive in FastAPI, and why?
**Answer:** "Quickly, because the concepts are the same: routing, validation, auth, ORM, migrations, middleware, testing. What changes is the wiring: Pydantic instead of serializers, `Depends` instead of `request.user` and permission classes, SQLAlchemy + Alembic instead of the Django ORM, and an async-first mindset. I've also used Pydantic heavily in LangChain structured output, so the validation layer is already familiar."

**How to say it:** Keep it confident and concrete; name two or three mappings, not all of them.

---

<a name="q4"></a>
## Q4. (Medium) Compare Django ORM QuerySets and SQLAlchemy queries with an example.
**Answer:**
```python
# Django
User.objects.filter(is_active=True, orders__total__gt=100) \
    .select_related("profile").order_by("-created_at")[:10]

# SQLAlchemy 2.0
stmt = (select(User).join(User.orders).where(User.is_active, Order.total > 100)
        .options(joinedload(User.profile)).order_by(User.created_at.desc()).limit(10))
users = (await db.scalars(stmt)).unique().all()
```
Django QuerySets are lazy and chainable with `__` lookups; SQLAlchemy uses Python expressions that look like SQL. Both are lazy until executed.

---

<a name="q5"></a>
## Q5. (Medium) Compare DRF serializers and Pydantic models in depth.
**Answer:** Both validate and transform data. DRF serializers are coupled to Django models (`ModelSerializer`), handle `create()`/`update()` saving, nested writes, and are slower (pure Python). Pydantic models are framework-agnostic, typed (editor and mypy support), much faster (Rust core), generate JSON Schema, and used beyond APIs (settings, LLM outputs). Pydantic doesn't save anything; persistence is in the service/repository layer.

**How to say it:** "Serializers are a Django-integrated validation+persistence tool; Pydantic is a pure typed data contract."

---

<a name="q6"></a>
## Q6. (Medium) Compare authentication in Django and FastAPI.
**Answer:** Django: user model, password hashing, sessions, login/logout views, permissions, groups, admin, CSRF, all built in; DRF adds token/JWT auth classes. FastAPI: security schemes that extract credentials plus your own dependency to validate them; user model, hashing, refresh tokens, permissions and CSRF are yours to add (or use `fastapi-users`, or an external IdP). With an enterprise IdP like Azure AD, the gap shrinks: both just validate tokens.

**Tie to your project (P4):** "Because PNI Hub uses Azure AD, moving auth logic to FastAPI is mostly JWT validation and role mapping."

---

<a name="q7"></a>
## Q7. (Medium) Compare performance: is FastAPI always faster than Django?
**Answer:** For raw framework overhead and high-concurrency I/O, FastAPI is faster and uses less memory per connection. For typical CRUD, the database dominates latency, so a well-tuned Django app (indexes, `select_related`, caching) performs similarly. FastAPI with blocking calls can be slower than Django. Real wins come from async I/O fan-out, streaming and many concurrent slow requests.

**How to say it:** "Framework speed rarely matters as much as query design and caching; FastAPI matters most when requests spend their time waiting."

---

<a name="q8"></a>
## Q8. (Medium) Django Ninja vs FastAPI?
**Answer:** Django Ninja brings FastAPI's style (type hints, Pydantic schemas, auto OpenAPI, async views) into Django, keeping the Django ORM, admin and auth. Good for Django teams wanting typed APIs without leaving Django. FastAPI is independent of Django, with a fuller async stack and DI system.

**How to say it:** "If I'm inside a Django codebase and want FastAPI ergonomics, Ninja is a great option; for a standalone async service, FastAPI."

---

<a name="q9"></a>
## Q9. (Medium) Scenario: design a FastAPI CRUD service for "projects" with auth, pagination and tests. Walk me through it.
**Answer:** (1) Models: SQLAlchemy `Project` (id, name, owner_id, timestamps) + Alembic migration. (2) Schemas: `ProjectCreate`, `ProjectUpdate` (all optional), `ProjectRead` (`from_attributes`), `Page[ProjectRead]`. (3) Dependencies: `get_db` (yield session), `get_current_user` (JWT from IdP), `Pagination`. (4) Router `/api/v1/projects` with list (filter by owner, pagination), get (404 or ownership check), create (201), patch (`exclude_unset`), delete (204). (5) Service layer with domain exceptions mapped to HTTP. (6) Tests: conftest with Postgres testcontainer, rollback per test, `dependency_overrides` for auth; tests for 401/403/404/422 and happy paths. (7) Docs, Docker, CI.

---

<a name="q10"></a>
## Q10. (Medium) Scenario: an endpoint is slow only under concurrent load. What do you check?
**Answer:** Blocking call in `async def` (most likely), threadpool saturation from sync endpoints, DB pool exhaustion (`pool_size` too small for concurrency), missing timeouts on an external API, N+1 queries, CPU-heavy work (JSON of huge payloads, embeddings) on the loop, too few workers. Tools: tracing, `py-spy`, asyncio debug, DB metrics.

---

<a name="q11"></a>
## Q11. (Hard) Scenario: design a notification system that pushes real-time updates to users.
**Answer:** Events produced by services into a broker (RabbitMQ/Kafka/Redis Streams); a FastAPI "realtime" service holds WebSocket or SSE connections, authenticates them, subscribes to a Redis pub/sub channel per user/room, and forwards messages to local sockets; persist notifications in Postgres for history and unread counts (`GET /notifications`); fall back to polling if WS fails; heartbeats; scale horizontally with the pub/sub backplane.

**Tie (Dashakrit + P4):** "I've built WebSocket + Redis real-time features and RabbitMQ-based async flows; this combines both."

---

<a name="q12"></a>
## Q12. (Hard) Scenario: migrate a Django REST API to FastAPI gradually. What's your plan?
**Answer:** Strangler fig pattern: put a gateway/ingress in front; build new or high-value endpoints (e.g. AI or streaming) in FastAPI; route those paths to FastAPI and the rest to Django; share auth (same IdP/JWT); keep one owner of the DB schema (Django migrations) until a domain fully moves; contract tests comparing old and new responses; move domain by domain; decommission Django routes when traffic is zero. Ask first whether migration is needed at all.

---

<a name="q13"></a>
## Q13. (Hard) Scenario: design a high-traffic URL shortener API in FastAPI.
**Answer:** `POST /links` (validate URL, generate base62 id from a counter or random with collision check, store in Postgres), `GET /{code}` → 307 redirect, served from Redis cache (read-heavy, ~100:1), fallback to DB; analytics events pushed to a queue, not written synchronously; rate limiting for creation; async endpoints; horizontal scaling behind a CDN; custom aliases with uniqueness constraint.

---

<a name="q14"></a>
## Q14. (Hard) Scenario: you must expose an LLM agent to 5,000 internal users. Design the API layer.
**Answer:** FastAPI service with Azure AD token validation and role mapping; SSE streaming endpoints; LangGraph with Postgres checkpointer for conversation state; Redis for rate limits, token budgets and caching; jobs on a queue for long runs; human approval endpoints for risky actions; audit log of inputs, tool calls and outputs; LangSmith tracing with user and request ids; HPA on in-flight requests; provider fallbacks; evaluation dataset from user feedback.

**Tie to your project (P1/P3/P4):** "This is the production version of my promotion workflow and MCP server, using the PNI Hub operating experience: 7+ teams, Azure AD, RabbitMQ, Redis."

---

<a name="q15"></a>
## Q15. (Hard) What questions should you ask the interviewer about their FastAPI stack?
**Answer:** "Do you run FastAPI async end to end, or mostly sync endpoints in the threadpool?", "Which ORM and migration tool do you use?", "How do you handle background and long-running jobs?", "How do you stream LLM responses and observe quality and cost?", "Do FastAPI services sit beside a Django monolith, and how do they share auth?". These show production experience.
