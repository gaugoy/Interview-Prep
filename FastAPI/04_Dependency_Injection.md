# Dependency Injection
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fifteen questions on `Depends`, FastAPI's most-asked "senior" topic. Django has no direct equivalent, so the comparison you give (middleware, decorators, mixins, permission classes) is what makes your answer stand out.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What is dependency injection in FastAPI?](#q1)
2. (Easy) [What are common uses of dependencies?](#q2)
3. (Easy) [What is a dependency with `yield` and why is it useful?](#q3)
4. (Easy) [Can dependencies depend on other dependencies?](#q4)
5. (Medium) [What are path-operation, router and global dependencies?](#q5)
6. (Medium) [How do you write a parameterised dependency (e.g. role check)?](#q6)
7. (Medium) [Can a class be a dependency?](#q7)
8. (Medium) [How do you override dependencies in tests?](#q8)
9. (Medium) [Dependencies vs middleware: when to use which?](#q9)
10. (Medium) [What is `Security()` and scopes?](#q10)
11. (Hard) [How does dependency caching and execution order work with `yield`?](#q11)
12. (Hard) [How do you share app-wide objects (HTTP client, model, Redis pool)?](#q12)
13. (Hard) [What are the drawbacks of FastAPI's DI?](#q13)
14. (Hard) [How do you implement multi-tenancy with dependencies?](#q14)
15. (Hard) [Explain DI to someone who has only used Django.](#q15)

---

<a name="q1"></a>
## Q1. (Easy) What is dependency injection in FastAPI?
**Answer:** Dependency injection (DI) means a function declares what it needs, and the framework provides it. In FastAPI you write a "dependency" (any callable) and declare it with `Depends()`. FastAPI calls it before the endpoint, passes the result in, and can chain dependencies into a tree.

```python
async def get_db():
    async with SessionLocal() as session:
        yield session

DB = Annotated[AsyncSession, Depends(get_db)]

@app.get("/users/{id}")
async def get_user(id: int, db: DB):
    return await db.get(User, id)
```

**Simple version:** The endpoint says "I need a database session and the current user"; FastAPI hands them over, ready to use.

**Django comparison:** Django has no DI system. You get the same effects from `request.user` (set by middleware), decorators (`@login_required`), DRF `permission_classes`, `get_queryset()` and mixins. FastAPI makes all of those explicit function parameters.

**How to say it:** "`Depends` replaces most of what I did with middleware, decorators and mixins in Django, but each endpoint shows exactly what it depends on."

---

<a name="q2"></a>
## Q2. (Easy) What are common uses of dependencies?
**Answer:** Database sessions; current user / auth (`get_current_user`); permission checks (`require_role("admin")`); shared query params (pagination, filters); settings (`get_settings`); external clients (Redis, HTTP client, LLM client); rate limiting; feature flags; request-scoped context like tenant id.

**Tie to your project (P4):** "In PNI Hub, auth and multi-DB routing live in middleware and DB routers. In FastAPI I'd model 'current user from Azure AD token' and 'which database for this request' as dependencies."

---

<a name="q3"></a>
## Q3. (Easy) What is a dependency with `yield` and why is it useful?
**Answer:** Code before `yield` runs before the endpoint (setup); the yielded value is injected; code after `yield` runs after the response (cleanup). Perfect for DB sessions, transactions, locks and temporary files.

```python
async def get_db():
    session = SessionLocal()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```

**Django comparison:** Django manages connections per request automatically, and `ATOMIC_REQUESTS=True` wraps each request in a transaction. In FastAPI you build that behaviour yourself with a `yield` dependency.

---

<a name="q4"></a>
## Q4. (Easy) Can dependencies depend on other dependencies?
**Answer:** Yes; FastAPI resolves a graph (sub-dependencies). Example: `get_current_admin` depends on `get_current_user`, which depends on `get_token` and `get_db`. Each dependency is **cached per request** by default, so if `get_db` is used by three dependencies it runs once and they share the same session. Use `Depends(fn, use_cache=False)` to force a fresh call.

**How to say it:** "Dependencies compose like Lego and are cached within one request, so the user and DB session are shared, not created twice."

---

<a name="q5"></a>
## Q5. (Medium) What are path-operation, router and global dependencies?
**Answer:** Dependencies that guard but don't return a value you need:
- Per route: `@app.get("/x", dependencies=[Depends(verify_api_key)])`.
- Per router: `APIRouter(dependencies=[Depends(get_current_user)])` protects every route in it.
- Global: `FastAPI(dependencies=[Depends(log_request)])`.

**Django comparison:** Like DRF `DEFAULT_PERMISSION_CLASSES` globally and `permission_classes` per view, or applying a decorator to every view in an app.

---

<a name="q6"></a>
## Q6. (Medium) How do you write a parameterised dependency (e.g. role check)?
**Answer:** Use a factory function or a class with `__call__`:

```python
def require_role(*roles: str):
    async def checker(user: CurrentUser):
        if user.role not in roles:
            raise HTTPException(403, "Forbidden")
        return user
    return checker

@app.delete("/users/{id}", dependencies=[Depends(require_role("admin"))])
async def delete_user(id: int): ...
```

**Django comparison:** Equivalent to a custom DRF `BasePermission` with `has_permission`, or `@permission_required("app.delete_user")`.

---

<a name="q7"></a>
## Q7. (Medium) Can a class be a dependency?
**Answer:** Yes; any callable. `Depends(Pagination)` calls the class with query params and injects an instance. A class with `__init__` storing config and `__call__` doing the work is a clean way to make configurable dependencies (`RateLimiter(times=10, seconds=60)`).

---

<a name="q8"></a>
## Q8. (Medium) How do you override dependencies in tests?
**Answer:** `app.dependency_overrides[get_db] = get_test_db` and `app.dependency_overrides[get_current_user] = lambda: fake_user`. FastAPI calls the override instead everywhere. Clear with `app.dependency_overrides.clear()` after the test.

**Django comparison:** In Django you use `force_authenticate`, `override_settings`, the test database and `mock.patch`. FastAPI's override is cleaner because dependencies are explicit.

**How to say it:** "Overrides are the biggest testing win of DI: no monkey-patching, I just swap the provider."

---

<a name="q9"></a>
## Q9. (Medium) Dependencies vs middleware: when to use which?
**Answer:** **Middleware** runs for every request, before routing, and sees raw requests and responses; use it for cross-cutting concerns: CORS, GZip, request id, timing, logging, security headers. **Dependencies** run only for the routes that declare them, after routing, have access to parsed and validated parameters, can return values to the endpoint, appear in OpenAPI (security schemes) and are easy to override in tests. Use them for auth, DB sessions, permissions, pagination.

**How to say it:** "If every request needs it and the endpoint doesn't need its result, middleware. If the endpoint needs the result or only some routes need it, a dependency."

---

<a name="q10"></a>
## Q10. (Medium) What is `Security()` and scopes?
**Answer:** `Security(dep, scopes=["items:read"])` is `Depends` plus OAuth2 scopes. A dependency can accept `SecurityScopes` to see which scopes the route requires and check them against the token. Scopes appear in OpenAPI so Swagger's "Authorize" button asks for them.

**Django comparison:** Similar to DRF `TokenHasScope` from django-oauth-toolkit.

---

<a name="q11"></a>
## Q11. (Hard) How does dependency caching and execution order work with `yield`?
**Answer:** FastAPI builds the dependency graph at startup, resolves it per request, runs each dependency once (cached by function identity) and runs `yield` cleanups in reverse order. The exact moment the code after `yield` runs, relative to sending the response and running background tasks, has changed between FastAPI versions, so never rely on a request's DB session inside a background task; pass plain data and open a new session there. If the endpoint raises, the exception is re-raised inside the dependency at the `yield`, so `try/except` there can roll back.

**How to say it:** "Never hand a request-scoped session to a background task; open a new session there."

---

<a name="q12"></a>
## Q12. (Hard) How do you share app-wide objects (HTTP client, model, Redis pool)?
**Answer:** Create them once in the **lifespan** handler and store them on `app.state`; a small dependency reads `request.app.state.client`. Don't create an `httpx.AsyncClient` or load an ML model per request.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=10)
    yield
    await app.state.http.aclose()

def get_http(request: Request) -> httpx.AsyncClient:
    return request.app.state.http
```

**Django comparison:** Django has no lifespan hook; people use module globals or `AppConfig.ready()`. FastAPI's lifespan is explicit and supports async cleanup.

---

<a name="q13"></a>
## Q13. (Hard) What are the drawbacks of FastAPI's DI?
**Answer:** It only works for endpoint functions (not plain service code called deep inside your app), so business logic shouldn't depend on `Depends`. Deep dependency trees can hide expensive work. Request-scoped only: no singleton scope apart from lifespan or `lru_cache`. For large apps some teams add a container library (`dependency-injector`, `svcs`) or keep a service layer that receives dependencies as normal arguments.

**How to say it:** "I use `Depends` at the edge to build services, then pass them into plain Python service classes that are easy to unit test without FastAPI."

---

<a name="q14"></a>
## Q14. (Hard) How do you implement multi-tenancy with dependencies?
**Answer:** A `get_tenant` dependency reads the tenant from the subdomain, a header or the JWT claim, validates it and returns a `Tenant`. The `get_db` dependency then picks the schema or database for that tenant (Postgres `SET search_path`, or a session bound to a tenant-specific engine), and every query filters by tenant id. Put it on the router so no endpoint can forget it.

**Django comparison:** In Django this is `django-tenants` middleware or custom DB routers. **Tie to your project (P4):** "PNI Hub's custom routers choose between Postgres and MSSQL; the FastAPI version is a dependency returning the right session."

---

<a name="q15"></a>
## Q15. (Hard) Explain DI to someone who has only used Django.
**Answer:** "In Django, things show up on `request` because middleware put them there, and you add behaviour with decorators or mixins. You have to know which middleware ran. In FastAPI, the view's signature lists everything it needs: `db`, `user`, `settings`. FastAPI builds them, caches them for the request and cleans them up. It's like Django's middleware + decorators + `get_queryset` collapsed into function parameters that are typed, documented and swappable in tests."
