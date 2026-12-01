# Project Structure & API Design
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fourteen questions on organising a real FastAPI codebase and designing clean REST APIs. Senior interviews often ask "how would you structure a large FastAPI project?" Your 40+ DRF APIs give you plenty of design opinions.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [How would you structure a medium-to-large FastAPI project?](#q1)
2. (Easy) [What is the app factory pattern?](#q2)
3. (Easy) [What makes a good REST API design?](#q3)
4. (Medium) [Where should business logic live?](#q4)
5. (Medium) [How do you handle camelCase JSON for a JS frontend with snake_case Python?](#q5)
6. (Medium) [How do you design filtering, sorting and search?](#q6)
7. (Medium) [How do you handle long-running operations in an API?](#q7)
8. (Medium) [How do you document APIs well in FastAPI?](#q8)
9. (Medium) [How do you share code between FastAPI services?](#q9)
10. (Medium) [What is HATEOAS / should you use it?](#q10)
11. (Hard) [REST vs GraphQL vs gRPC with FastAPI?](#q11)
12. (Hard) [How do you handle backward compatibility and breaking changes?](#q12)
13. (Hard) [How would you design a public API that external teams use?](#q13)
14. (Hard) [If you were starting a new service today, how would you set up the FastAPI project template?](#q14)

---

<a name="q1"></a>
## Q1. (Easy) How would you structure a medium-to-large FastAPI project?
**Answer:** Two common layouts. **By layer** (fine for small apps): `routers/`, `schemas/`, `models/`, `services/`, `crud/`. **By domain/feature** (better for large apps, like Django apps):

```
app/
  main.py            # create_app(), include routers, middleware, lifespan
  core/              # config.py (settings), security.py, logging.py
  db/                # base.py, session.py
  users/             # router.py, schemas.py, models.py, service.py, dependencies.py, exceptions.py
  orders/
  ai/                # LLM clients, chains, graphs
tests/
alembic/
```

**Django comparison:** The domain layout mirrors Django apps (`users/models.py`, `serializers.py`, `views.py`, `urls.py`). **How to say it:** "I organise FastAPI by domain, the way Django organises apps, because that scales with the team."

---

<a name="q2"></a>
## Q2. (Easy) What is the app factory pattern?
**Answer:** A `create_app(settings) -> FastAPI` function that builds the app (middleware, routers, handlers, lifespan). Benefits: different configs for tests and production, no import-time side effects, multiple app instances in tests.

**Django comparison:** Django builds the app from `settings.py` + `get_wsgi_application()`; the factory is FastAPI's explicit version.

---

<a name="q3"></a>
## Q3. (Easy) What makes a good REST API design?
**Answer:** Nouns for resources (`/users/{id}/orders`), HTTP methods for actions, correct status codes (201 + `Location` for create, 204 for delete, 404, 409 conflict, 422 validation), consistent naming (snake_case or camelCase, choose one), pagination/filtering/sorting conventions, versioning, consistent error body, idempotent PUT/DELETE, idempotency keys for POST where needed, and clear docs.

---

<a name="q4"></a>
## Q4. (Medium) Where should business logic live?
**Answer:** In a **service layer**, not in route functions. Routes: parse input, call service, map result to response. Services: rules, transactions, calls to repositories and external clients; they raise domain exceptions and don't know about HTTP. This keeps logic reusable from CLI, workers and tests.

**Django comparison:** Django often puts logic in models/managers or serializers' `create()`; many large Django teams also adopt a `services.py` layer.

---

<a name="q5"></a>
## Q5. (Medium) How do you handle camelCase JSON for a JS frontend with snake_case Python?
**Answer:** Base schema with `model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)`; FastAPI routes use `response_model_by_alias=True` (default), so output is camelCase and input accepts both.

**Django comparison:** `djangorestframework-camel-case` parser/renderer.

---

<a name="q6"></a>
## Q6. (Medium) How do you design filtering, sorting and search?
**Answer:** A `Query` model with explicit allowed filters (`status`, `created_after`), `sort` as a `Literal` or validated list (`-created_at`), and `q` for text search. Map to SQLAlchemy clauses through an allow-list (never pass raw column names into SQL). Libraries: `fastapi-filter`.

**Django comparison:** `django-filter` + DRF `SearchFilter`/`OrderingFilter`. FastAPI needs this built by hand or via a library.

---

<a name="q7"></a>
## Q7. (Medium) How do you handle long-running operations in an API?
**Answer:** Asynchronous request-reply: `POST /jobs` returns `202 Accepted` with `{"job_id": ..., "status_url": "/jobs/123"}`; a worker processes it; the client polls `GET /jobs/123`, or receives SSE/WebSocket updates, or a webhook callback. Store status, progress and result reference.

**Tie to your project (P1):** "A promotion evaluation run is a job: create it, stream or poll its status, and resume it after human approval."

---

<a name="q8"></a>
## Q8. (Medium) How do you document APIs well in FastAPI?
**Answer:** Tags with descriptions, `summary` + docstring per route, `Field(description=, examples=)` on schemas, `responses=` for error codes, `openapi_examples` for multiple body examples, stable `operation_id`s for client generation, and a changelog. Generate TypeScript clients (`openapi-typescript`, `orval`) so frontend types match the backend.

---

<a name="q9"></a>
## Q9. (Medium) How do you share code between FastAPI services?
**Answer:** An internal Python package (versioned, private index) for auth dependencies, logging, error handling and base schemas; a project template (cookiecutter/copier) for new services. Avoid sharing ORM models across services that own different databases.

---

<a name="q10"></a>
## Q10. (Medium) What is HATEOAS / should you use it?
**Answer:** Including links to related actions in responses. Rarely required in interviews; mention that most teams use OpenAPI docs + consistent URL conventions instead, and add `links` only for pagination (`next`, `prev`).

---

<a name="q11"></a>
## Q11. (Hard) REST vs GraphQL vs gRPC with FastAPI?
**Answer:** **REST** (default): simple, cacheable, great tooling. **GraphQL** (Strawberry integrates with FastAPI): clients choose fields, good for many frontends with varying needs, but caching and N+1 (DataLoader) are harder. **gRPC**: fast binary service-to-service calls with strict contracts; runs alongside, not inside FastAPI. Pick by consumer: public/web → REST, complex UI aggregation → GraphQL, internal high-throughput → gRPC.

---

<a name="q12"></a>
## Q12. (Hard) How do you handle backward compatibility and breaking changes?
**Answer:** Additive changes only within a version (new optional fields, new endpoints); never rename/remove fields or change types in place; new version (`/v2`) for breaking changes; deprecate with `deprecated=True`, `Deprecation`/`Sunset` headers and a date; contract tests and OpenAPI diff in CI (`oasdiff breaking`).

---

<a name="q13"></a>
## Q13. (Hard) How would you design a public API that external teams use?
**Answer:** API keys or OAuth client credentials per consumer, scopes, rate limits and quotas per key, versioning with long deprecation windows, consistent errors with request ids, OpenAPI docs + SDK, usage analytics, sandbox environment, webhooks with signed payloads (HMAC) and retries.

**Tie to your project (P4):** "PNI Hub's APIs serve 7+ teams and 5+ integrations (Jira, Perforce, Workfront, AD, ODS), so I've had to keep contracts stable while shipping 52+ features."

---

<a name="q14"></a>
## Q14. (Hard) If you were starting a new service today, how would you set up the FastAPI project template?
**Answer:** `uv` + `pyproject.toml`; `app/` by domain; `pydantic-settings`; SQLAlchemy 2.0 async + Alembic; auth dependency with IdP JWT validation; global error handler + request-id middleware + structlog; OpenTelemetry + Prometheus; health endpoints; Dockerfile + compose (Postgres, Redis); pytest with Testcontainers, dependency overrides, coverage; ruff + mypy + pre-commit; CI with schema diff and migration check. Mention the official "Full Stack FastAPI Template" as a reference.
