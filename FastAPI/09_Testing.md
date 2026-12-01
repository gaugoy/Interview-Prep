# Testing
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fourteen questions on testing FastAPI apps: TestClient, async tests, dependency overrides, database isolation, mocking LLMs. Compare with Django's `TestCase` and DRF's `APIClient`.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [How do you test a FastAPI endpoint?](#q1)
2. (Easy) [How do you test async code and async endpoints?](#q2)
3. (Easy) [How do you mock authentication in tests?](#q3)
4. (Medium) [What are pytest fixtures and how do you structure them for FastAPI?](#q4)
5. (Medium) [How do you isolate the database between tests?](#q5)
6. (Medium) [How do you mock external HTTP calls?](#q6)
7. (Medium) [How do you test an LLM-powered endpoint?](#q7)
8. (Medium) [How do you test WebSocket endpoints?](#q8)
9. (Medium) [How do you test streaming (SSE) responses?](#q9)
10. (Medium) [What do you test at each level (test pyramid)?](#q10)
11. (Hard) [How do you test background tasks and lifespan logic?](#q11)
12. (Hard) [How do you measure and enforce coverage and quality in CI?](#q12)
13. (Hard) [Django TestCase vs pytest + FastAPI: what do you miss and what do you gain?](#q13)
14. (Hard) [How would you load test a FastAPI LLM endpoint?](#q14)

---

<a name="q1"></a>
## Q1. (Easy) How do you test a FastAPI endpoint?
**Answer:** With `TestClient` (built on httpx) and pytest:

```python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_item():
    r = client.post("/items", json={"name": "pen", "price": 10})
    assert r.status_code == 201
    assert r.json()["name"] == "pen"
```
No server needed; it calls the ASGI app in-process. Use `with TestClient(app) as client:` to run lifespan startup/shutdown.

**Django comparison:** DRF `APIClient` / Django `Client` in `TestCase`: `self.client.post(url, data, format="json")`.

---

<a name="q2"></a>
## Q2. (Easy) How do you test async code and async endpoints?
**Answer:** `TestClient` works fine for async endpoints (it runs the loop for you). When the test itself needs `await` (async DB fixtures), use `pytest-asyncio` or AnyIO's pytest plugin with `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`.

```python
@pytest.mark.anyio
async def test_root():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        r = await ac.get("/")
    assert r.status_code == 200
```

---

<a name="q3"></a>
## Q3. (Easy) How do you mock authentication in tests?
**Answer:** `app.dependency_overrides[get_current_user] = lambda: User(id=1, role="admin")`. Test both: endpoints with overridden auth for business logic, and the real auth dependency separately with valid, expired and tampered tokens.

**Django comparison:** `self.client.force_authenticate(user)` in DRF.

---

<a name="q4"></a>
## Q4. (Medium) What are pytest fixtures and how do you structure them for FastAPI?
**Answer:** Fixtures provide setup with scopes (`function`, `module`, `session`). Typical `conftest.py`: `engine` (session scope, runs migrations), `db_session` (function scope, wrapped in a transaction that rolls back), `client` (overrides `get_db` with `db_session`), `user_factory` (factory_boy or polyfactory), `auth_headers`.

**Django comparison:** `pytest-django` gives `db`, `client`, `admin_client` fixtures; Django's `TestCase.setUpTestData` is similar to module-scoped fixtures.

---

<a name="q5"></a>
## Q5. (Medium) How do you isolate the database between tests?
**Answer:** Best: real Postgres (Docker or Testcontainers); per test, open a connection, begin a transaction, bind the session (`join_transaction_mode="create_savepoint"` in SQLAlchemy 2.0) and roll back afterwards. Alternative: truncate tables after each test (slower). Avoid SQLite for Postgres apps: JSONB, constraints and type behaviour differ.

**Django comparison:** Django `TestCase` does transaction rollback automatically; `TransactionTestCase` truncates. In FastAPI you build the fixture once.

---

<a name="q6"></a>
## Q6. (Medium) How do you mock external HTTP calls?
**Answer:** `respx` (for httpx) or `pytest-httpx` to stub responses; `unittest.mock.AsyncMock` for async clients; override the dependency that provides the client with a fake. Prefer faking at the boundary (client object) over patching deep internals.

---

<a name="q7"></a>
## Q7. (Medium) How do you test an LLM-powered endpoint?
**Answer:** Unit/API tests: override the LLM dependency with a fake (LangChain's `FakeListChatModel` / `GenericFakeChatModel`) to test routing, validation, streaming format and error handling deterministically. Separately, **evaluation tests** on a dataset with real models (LangSmith experiments, LLM-as-judge, exact-match on structured fields), run nightly or on prompt changes, not on every commit.

**Tie to your project (P2):** "FinSight has pytest for the pipeline and separate retrieval evaluation on FinanceBench; same split for an API: deterministic tests in CI, quality evals on a schedule."

---

<a name="q8"></a>
## Q8. (Medium) How do you test WebSocket endpoints?
**Answer:**
```python
with client.websocket_connect("/ws/chat") as ws:
    ws.send_json({"msg": "hi"})
    assert ws.receive_json()["type"] == "token"
```

---

<a name="q9"></a>
## Q9. (Medium) How do you test streaming (SSE) responses?
**Answer:** `with client.stream("GET", "/stream") as r:` then iterate `r.iter_lines()` and assert on events; check headers (`text/event-stream`), order of events and the final `[DONE]`/end event.

---

<a name="q10"></a>
## Q10. (Medium) What do you test at each level (test pyramid)?
**Answer:** **Unit**: services, validators, pure functions (fast, many). **Integration/API**: endpoints with real DB and overridden external services. **Contract**: OpenAPI schema diff in CI to catch breaking changes (`oasdiff`). **E2E**: a few critical flows against a deployed environment. Plus load tests (Locust, k6) before launch.

---

<a name="q11"></a>
## Q11. (Hard) How do you test background tasks and lifespan logic?
**Answer:** BackgroundTasks run after the response inside `TestClient`, so you can assert their effects right after the call, or patch the task function and assert it was added with the right args. For lifespan, use `with TestClient(app)` and override what it creates (or make lifespan read from settings that tests override).

---

<a name="q12"></a>
## Q12. (Hard) How do you measure and enforce coverage and quality in CI?
**Answer:** `pytest --cov=app --cov-fail-under=85`, `ruff` (lint + format), `mypy`/`pyright` (FastAPI's types make static checks valuable), `pip-audit`/`safety`, schema diff, and running Alembic `upgrade head` + `downgrade` on a fresh DB in CI.

**Tie (Techbulls):** "I built CI/CD pipelines before; for FastAPI the extra step is type checking, since types drive runtime behaviour."

---

<a name="q13"></a>
## Q13. (Hard) Django TestCase vs pytest + FastAPI: what do you miss and what do you gain?
**Answer:** You miss: automatic test DB creation, transaction rollback per test, `force_authenticate`, fixtures loading, `override_settings`. You gain: dependency overrides (no monkey-patching), true async tests, faster in-process client, and explicit fixtures you fully control. One-time cost: build a good `conftest.py`.

---

<a name="q14"></a>
## Q14. (Hard) How would you load test a FastAPI LLM endpoint?
**Answer:** Use Locust or k6 with realistic prompts; mock the LLM with a fake server that sleeps for realistic latency (to test your service, not the provider's limits); measure p50/p95, time-to-first-token for streams, error rate, worker CPU and memory, DB pool usage. Then a smaller run against the real provider to find rate-limit ceilings.
