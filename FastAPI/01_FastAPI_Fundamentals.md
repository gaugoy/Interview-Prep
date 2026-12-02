# FastAPI Fundamentals
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Sixteen opening questions: what FastAPI is, what it is built on, and how it differs from Django and Flask. Almost every FastAPI interview starts here, and as a Django engineer your best move is to compare calmly, not to pick a side.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What is FastAPI and why has it become so popular?](#q1)
2. (Easy) [What are ASGI and WSGI? Why does it matter for FastAPI?](#q2)
3. (Easy) [FastAPI vs Django vs Flask: when would you choose each?](#q3)
4. (Easy) [What is Starlette and what does FastAPI add on top of it?](#q4)
5. (Easy) [What is Pydantic's role in FastAPI?](#q5)
6. (Easy) [How do you run a FastAPI app?](#q6)
7. (Easy) [What does "automatic documentation" mean in FastAPI?](#q7)
8. (Easy) [What are the main HTTP methods and how do you declare them?](#q8)
9. (Medium) [Is FastAPI really "fast"? What does the speed claim mean?](#q9)
10. (Medium) [What are FastAPI's disadvantages or limitations?](#q10)
11. (Medium) [What is type hinting and why does FastAPI depend on it?](#q11)
12. (Medium) [What is OpenAPI and how can you customise FastAPI's schema?](#q12)
13. (Medium) [Sync `def` vs `async def` endpoints: what is the difference?](#q13)
14. (Medium) [What happens step by step when a request hits a FastAPI app?](#q14)
15. (Hard) [When would you NOT use FastAPI?](#q15)
16. (Hard) [Can you use FastAPI and Django together?](#q16)

---

<a name="q1"></a>
## Q1. (Easy) What is FastAPI and why has it become so popular?
**Answer:** FastAPI is a modern Python web framework for building APIs. It is built on **Starlette** (the ASGI web toolkit that handles requests, routing, WebSockets) and **Pydantic** (data validation using type hints). You write normal Python functions with type hints, and FastAPI uses those hints to parse and validate the request, convert types, generate an OpenAPI schema and serve interactive docs at `/docs` (Swagger UI) and `/redoc`.

Why popular: (1) speed of development, because type hints replace serializers and manual parsing; (2) runtime performance close to Node and Go for I/O-bound work thanks to async; (3) automatic, always-correct API docs; (4) excellent editor autocompletion; (5) it became the default choice for ML and LLM serving.

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/items/{item_id}")
async def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}
```

**Simple version:** You write a function with types; FastAPI turns it into a validated, documented API endpoint.

**Django comparison:** In Django + DRF you write a model, a serializer, a view or viewset and a URL route. In FastAPI one function with type hints plus a Pydantic model does the job of the serializer, view and URL entry.

**How to say it:** "FastAPI is Starlette for the web layer plus Pydantic for validation, glued together by type hints. The hints are the contract: they drive validation, conversion and the OpenAPI docs."

---

<a name="q2"></a>
## Q2. (Easy) What are ASGI and WSGI? Why does it matter for FastAPI?
**Answer:** **WSGI** (Web Server Gateway Interface) is the old synchronous standard between a Python app and a web server: one request occupies one worker thread until it finishes. **ASGI** (Asynchronous Server Gateway Interface) is its async successor: the app is an `async` callable, so one process can handle many connections concurrently while they wait on I/O, and it supports long-lived connections such as WebSockets and streaming.

FastAPI is an ASGI framework, so it runs on ASGI servers like **Uvicorn**, **Hypercorn** or **Granian**. Classic Django runs on WSGI (Gunicorn), though Django has supported ASGI since 3.0.

**Simple version:** WSGI is one waiter per table who stands there until you finish eating. ASGI is one waiter serving many tables, moving on while the kitchen cooks.

**Django comparison:** Django ships both `wsgi.py` and `asgi.py`. Most Django projects still deploy on WSGI with Gunicorn. Django's ORM is still largely synchronous under the hood (async ORM methods like `aget()` and `afilter` iteration wrap sync code in threads), so async Django gives less benefit than FastAPI with a truly async DB driver.

**How to say it:** "ASGI lets one worker juggle thousands of waiting connections, which is exactly the shape of LLM and microservice traffic: lots of waiting on other services."

---

<a name="q3"></a>
## Q3. (Easy) FastAPI vs Django vs Flask: when would you choose each?
**Answer:**

| | Django (+ DRF) | FastAPI | Flask |
|---|---|---|---|
| Style | Batteries included | API-first, minimal | Micro, minimal |
| Protocol | WSGI (ASGI possible) | ASGI, async native | WSGI (async limited) |
| ORM | Built-in Django ORM | None; bring SQLAlchemy / SQLModel / Tortoise | None; usually SQLAlchemy |
| Admin | Built-in admin | None (SQLAdmin, third party) | None (Flask-Admin) |
| Validation | DRF serializers / forms | Pydantic via type hints | Manual or Marshmallow |
| Docs | drf-spectacular add-on | Automatic OpenAPI | Add-on |
| Auth | Built-in users, sessions, permissions | You build it (OAuth2/JWT helpers) | Flask-Login etc. |

Choose **Django** for a full product with admin, users, ORM, migrations and many CRUD screens (an internal platform like PNI Hub). Choose **FastAPI** for API-only services, microservices, high-concurrency I/O, ML/LLM model serving, streaming and WebSockets. Choose **Flask** for small, simple sync apps or legacy code.

**How to say it:** "I don't see them as rivals. Django is my choice for a data-heavy product with admin and auth; FastAPI is my choice for a fast, typed, async API or an AI service sitting next to it."

**Tie to your project (P4):** "PNI Hub is Django + DRF because it needed admin, ORM, multi-database routers and Azure AD auth across 7+ teams. If I added a separate streaming LLM service next to it, I'd build that in FastAPI."

---

<a name="q4"></a>
## Q4. (Easy) What is Starlette and what does FastAPI add on top of it?
**Answer:** Starlette is a lightweight ASGI toolkit: routing, requests/responses, middleware, WebSockets, background tasks, static files, test client. FastAPI subclasses Starlette's application and adds: type-hint driven parameter parsing, Pydantic validation and serialization, dependency injection, security utilities (OAuth2, API keys), automatic OpenAPI schema and interactive docs.

**Simple version:** Starlette is the engine; FastAPI is the car built around it with the dashboard, seat belts and GPS.

**How to say it:** "Anything Starlette can do, FastAPI can do, because `FastAPI` is a `Starlette` subclass. That's why `Request`, `Response`, middleware and `TestClient` come from Starlette."

---

<a name="q5"></a>
## Q5. (Easy) What is Pydantic's role in FastAPI?
**Answer:** Pydantic defines data shapes as classes with type hints (`BaseModel`). FastAPI uses them to: validate and parse request bodies (and query/headers when declared), convert types (string "5" to int 5), return clear 422 errors when data is wrong, filter and serialize responses via `response_model`, and generate JSON Schema for the docs. Pydantic v2 has a core written in Rust (`pydantic-core`), which made validation many times faster than v1.

**Django comparison:** A Pydantic model plays the role of a DRF `Serializer` (validation + representation) but is not tied to the database. In DRF, `ModelSerializer` is generated from a model; in FastAPI you typically write separate Pydantic schemas (`UserCreate`, `UserRead`) and map from ORM objects.

**How to say it:** "Pydantic is to FastAPI what serializers are to DRF, but it is plain typed Python and much faster."

---

<a name="q6"></a>
## Q6. (Easy) How do you run a FastAPI app?
**Answer:** With an ASGI server:

```bash
fastapi dev main.py            # development, auto-reload (FastAPI CLI)
fastapi run main.py            # production mode
uvicorn main:app --reload      # same thing with Uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Interactive docs are at `http://localhost:8000/docs`, ReDoc at `/redoc`, raw schema at `/openapi.json`.

**Django comparison:** Like `python manage.py runserver` for development and `gunicorn project.wsgi` in production. FastAPI has no `manage.py`; there are no built-in management commands, so you write scripts or use Typer for CLIs.

---

<a name="q7"></a>
## Q7. (Easy) What does "automatic documentation" mean in FastAPI?
**Answer:** FastAPI builds an OpenAPI 3 schema from your routes, parameters, Pydantic models, status codes and security schemes. Swagger UI (`/docs`) and ReDoc (`/redoc`) render it. You can try requests in the browser. You enrich it with `summary`, `description`, `tags`, `response_model`, `responses={404: {...}}`, `Field(examples=...)` and docstrings. Frontend teams can generate typed clients from `/openapi.json`.

**Django comparison:** DRF needs `drf-spectacular` or `drf-yasg`, and the schema can drift from real behaviour because serializers and views are separate. In FastAPI, the same type hints that validate the request also produce the docs, so they cannot drift.

**How to say it:** "The docs are a by-product of the code, not a second artifact to maintain."

---

<a name="q8"></a>
## Q8. (Easy) What are the main HTTP methods and how do you declare them?
**Answer:** Decorators per method: `@app.get`, `@app.post`, `@app.put`, `@app.patch`, `@app.delete`, plus `options`, `head`, `trace`. GET reads, POST creates, PUT replaces, PATCH partially updates, DELETE removes. Set the success code with `status_code=201` (use `fastapi.status.HTTP_201_CREATED`).

**Django comparison:** In DRF a `ModelViewSet` maps methods to `list`, `create`, `retrieve`, `update`, `partial_update`, `destroy` automatically through a router. FastAPI has no viewsets; you declare each operation explicitly, which is more code for CRUD but very clear.

---

<a name="q9"></a>
## Q9. (Medium) Is FastAPI really "fast"? What does the speed claim mean?
**Answer:** Two meanings. (1) **Runtime:** it is among the fastest Python frameworks in benchmarks because of ASGI, Uvicorn (uvloop, httptools) and Pydantic v2's Rust core. But the gain is for **I/O-bound** work done with async libraries. CPU-heavy work (pandas, model inference on CPU) is not faster just because the framework is async. (2) **Development speed:** less boilerplate, autocompletion, fewer bugs from type checking.

**Trade-off:** If you call a blocking library (sync `requests`, sync DB driver) inside an `async def` endpoint, you block the event loop and FastAPI becomes slower than Django.

**How to say it:** "FastAPI is fast when the work is waiting on I/O and you use async clients all the way down. Your database and external calls are usually the real bottleneck, not the framework."

---

<a name="q10"></a>
## Q10. (Medium) What are FastAPI's disadvantages or limitations?
**Answer:**
- No built-in ORM, admin, migrations, auth system, sessions or templates workflow like Django. You assemble these yourself (SQLAlchemy, Alembic, your own auth), so architecture decisions fall on the team.
- Easy to misuse async (blocking calls in `async def`).
- Fewer conventions, so large codebases need discipline about structure.
- Background tasks are in-process only; you still need Celery/ARQ/RQ for reliable jobs.
- Smaller ecosystem of reusable "apps" compared with Django packages.

**How to say it:** "FastAPI's freedom is also its cost: in Django, structure and security defaults are decided for you; in FastAPI the team must decide and document them."

---

<a name="q11"></a>
## Q11. (Medium) What is type hinting and why does FastAPI depend on it?
**Answer:** Type hints (`def f(x: int) -> str`) annotate expected types. Python ignores them at runtime, but FastAPI inspects them with `inspect`/`typing` to decide: where a parameter comes from (path, query, body), how to convert and validate it, and how to document it. `Annotated[int, Query(gt=0)]` attaches extra metadata without changing the type.

**How to say it:** "In FastAPI, type hints are not just for mypy; they are executable configuration."

---

<a name="q12"></a>
## Q12. (Medium) What is OpenAPI and how can you customise FastAPI's schema?
**Answer:** OpenAPI is a standard JSON/YAML description of an HTTP API. Customise with: `FastAPI(title=, version=, description=, openapi_tags=)`, per route `tags`, `summary`, `operation_id`, `include_in_schema=False` to hide, `responses=` for extra status codes, `openapi_url=None` or `docs_url=None` to disable docs in production, or override `app.openapi()` to post-process the schema.

**How to say it:** "I usually hide docs behind auth or disable them in production, and set stable `operation_id`s so generated clients have clean method names."

---

<a name="q13"></a>
## Q13. (Medium) Sync `def` vs `async def` endpoints: what is the difference?
**Answer:** FastAPI runs an `async def` endpoint directly on the event loop. It runs a plain `def` endpoint in a **thread pool** (via AnyIO, default about 40 threads) so it does not block the loop. Rules: use `async def` when everything you await is async (httpx.AsyncClient, asyncpg, async SQLAlchemy). Use plain `def` when you must call blocking code (sync ORM, `requests`, boto3). Never call blocking code inside `async def`.

**Simple version:** `async def` = you promise not to block. `def` = FastAPI puts you on a separate thread just in case.

**Django comparison:** Django views are sync by default; `async def` views are supported, and the ORM's async methods internally use `sync_to_async`. FastAPI is the reverse: async-first, with sync supported through threads.

**How to say it:** "The worst thing you can do in FastAPI is `time.sleep` or a sync DB call inside `async def`; it freezes every request on that worker."

---

<a name="q14"></a>
## Q14. (Medium) What happens step by step when a request hits a FastAPI app?
**Answer:**
1. Uvicorn accepts the TCP connection, parses HTTP and calls the ASGI app with `scope`, `receive`, `send`.
2. Middleware runs (outermost first): CORS, GZip, custom timing/auth middleware.
3. The router matches path and method to an endpoint.
4. FastAPI resolves dependencies (recursively, cached per request) and extracts path, query, header, cookie and body parameters.
5. Pydantic validates inputs; on failure it returns 422 with error details.
6. The endpoint runs (on the loop if `async def`, in the threadpool if `def`).
7. The return value is filtered and validated by `response_model`, converted with `jsonable_encoder`, wrapped in a `JSONResponse`.
8. Middleware runs on the way out; dependencies with `yield` run their cleanup; background tasks run after the response is sent.

**Django comparison:** Django: WSGI handler, middleware chain, URL resolver, view, serializer, response, middleware back out. The same onion shape; FastAPI adds the dependency and validation steps automatically.

---

<a name="q15"></a>
## Q15. (Hard) When would you NOT use FastAPI?
**Answer:** When the product needs Django's batteries: admin screens for non-developers, complex relational data with many CRUD pages, built-in auth/permissions/sessions, server-rendered templates, a mature plugin ecosystem, or when the team is all Django and the app is mostly sync DB work. Also not when the bottleneck is CPU, where the framework choice does not matter.

**How to say it:** "If I'd spend the first month rebuilding Django admin, auth and migrations in FastAPI, I picked the wrong tool."

**Tie to your project (P4):** "PNI Hub needed admin, multi-DB routing, auth and lots of CRUD, so Django was the right call. FastAPI fits the AI side: model serving, streaming, MCP-style tool APIs."

---

<a name="q16"></a>
## Q16. (Hard) Can you use FastAPI and Django together?
**Answer:** Yes, three common patterns:
1. **Side by side services:** Django owns the main product and database; a FastAPI service handles AI, streaming or high-concurrency endpoints, sharing auth via JWT or the same identity provider (Azure AD).
2. **Mount one in the other:** an ASGI router (Starlette `Mount`) sends `/api/v2` to FastAPI and the rest to Django's ASGI app. Possible, but two frameworks in one process complicates settings and DB connections.
3. **Use the Django ORM inside FastAPI** by calling `django.setup()`. Works, but the ORM is sync, so endpoints must be `def` or use `sync_to_async`.

Also note **Django Ninja**: a FastAPI-style (type hints + Pydantic) API layer inside Django, a good middle ground.

**How to say it:** "My default is pattern 1: keep Django as the system of record and put the AI/streaming service in FastAPI, connected by shared JWT auth and a queue."
