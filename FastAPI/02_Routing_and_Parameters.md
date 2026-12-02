# Routing, Parameters & Responses
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fifteen questions on how a request reaches your function and how data leaves it: path, query, body, headers, response models and status codes. Interviewers often ask you to write a small endpoint live here.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What is the difference between path parameters and query parameters?](#q1)
2. (Easy) [How does FastAPI decide where a parameter comes from?](#q2)
3. (Easy) [How do you add validation to parameters (min, max, regex)?](#q3)
4. (Easy) [How do you accept a JSON request body?](#q4)
5. (Easy) [What is `response_model` and why is it important?](#q5)
6. (Easy) [How do you return different status codes and custom responses?](#q6)
7. (Easy) [What is `APIRouter` and how do you organise routes?](#q7)
8. (Medium) [Does route order matter?](#q8)
9. (Medium) [How do you use Enums and `Literal` for parameters?](#q9)
10. (Medium) [How do you handle headers, cookies, forms and file uploads?](#q10)
11. (Medium) [How do you accept query parameters as a list or as a Pydantic model?](#q11)
12. (Medium) [How do you implement pagination?](#q12)
13. (Medium) [How do you version an API in FastAPI?](#q13)
14. (Hard) [What is the difference between `include_router` and `mount`?](#q14)
15. (Hard) [How does FastAPI serialise return values like datetimes, UUIDs, ORM objects?](#q15)

---

<a name="q1"></a>
## Q1. (Easy) What is the difference between path parameters and query parameters?
**Answer:** A **path parameter** is part of the URL path and identifies a resource: `/users/{user_id}`. A **query parameter** comes after `?` and usually filters, sorts or paginates: `/users?active=true&limit=10`. In FastAPI, a function argument whose name appears in the path is a path parameter; a simple-typed argument not in the path is a query parameter; a Pydantic model argument is the request body.

```python
@app.get("/users/{user_id}/orders")
async def user_orders(user_id: int, status: str | None = None, limit: int = 20):
    ...
```

**Django comparison:** Django: `path("users/<int:user_id>/orders/", view)` and `request.GET.get("status")`. In FastAPI the type hint does the converter's job and validates it too.

---

<a name="q2"></a>
## Q2. (Easy) How does FastAPI decide where a parameter comes from?
**Answer:** Rules in order: (1) name matches a `{placeholder}` in the path → path; (2) type is a Pydantic model (or declared with `Body()`) → JSON body; (3) a singular type like `int`, `str`, `bool`, `list[str]` with `Query()` → query string; (4) explicit markers override: `Header()`, `Cookie()`, `Form()`, `File()`, `Body()`, `Path()`, `Query()`. Special types (`Request`, `Response`, `BackgroundTasks`, `WebSocket`) are injected directly.

**How to say it:** "Path if it's in the URL template, body if it's a model, query otherwise, and explicit markers when I want headers, cookies or forms."

---

<a name="q3"></a>
## Q3. (Easy) How do you add validation to parameters (min, max, regex)?
**Answer:** Use `Query`, `Path`, `Body`, `Header` with constraints, preferably via `Annotated`:

```python
from typing import Annotated
from fastapi import Query, Path

@app.get("/items/{item_id}")
async def get_item(
    item_id: Annotated[int, Path(ge=1)],
    q: Annotated[str | None, Query(min_length=3, max_length=50, pattern="^[a-z]+$")] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
):
    ...
```

Constraints: `gt, ge, lt, le` for numbers; `min_length, max_length, pattern` for strings; `alias`, `deprecated`, `description`, `include_in_schema`.

**Django comparison:** In DRF: `serializers.IntegerField(min_value=1)` or `RegexValidator`. Query params in DRF are often validated manually or with django-filter.

---

<a name="q4"></a>
## Q4. (Easy) How do you accept a JSON request body?
**Answer:** Declare a Pydantic model as a parameter:

```python
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: int | None = None

@app.post("/users", status_code=201)
async def create_user(user: UserCreate):
    return {"id": 1, **user.model_dump()}
```

Multiple models become nested keys (`{"user": {...}, "item": {...}}`). `Body(embed=True)` wraps a single model under its name. `Body()` on a scalar puts it in the body instead of the query.

**Django comparison:** DRF: `serializer = UserSerializer(data=request.data); serializer.is_valid(raise_exception=True)`. FastAPI does that call for you before your function runs.

---

<a name="q5"></a>
## Q5. (Easy) What is `response_model` and why is it important?
**Answer:** `response_model` (or the return type annotation) declares the shape of the response. FastAPI validates the output against it, **filters out fields not in the model** (security: never leak `hashed_password`), converts it to JSON and documents it.

```python
class UserRead(BaseModel):
    id: int
    name: str
    email: str

@app.get("/users/{id}", response_model=UserRead)
async def get_user(id: int):
    return db_user  # has hashed_password, but it is filtered out
```

Options: `response_model_exclude_unset=True` (return only fields that were set, useful for PATCH-style data), `response_model_exclude_none`, `response_model_include/exclude`.

**Django comparison:** Like choosing `fields = ["id", "name", "email"]` on a DRF serializer so only those are returned.

**How to say it:** "I always use separate input and output models: `UserCreate` has the password, `UserRead` never does."

---

<a name="q6"></a>
## Q6. (Easy) How do you return different status codes and custom responses?
**Answer:** Set the default with `status_code=201` on the decorator. Raise `HTTPException(status_code=404, detail="Not found")` for errors. Change it dynamically by accepting `response: Response` and setting `response.status_code`. Return a `Response` subclass directly for full control: `JSONResponse`, `HTMLResponse`, `PlainTextResponse`, `RedirectResponse`, `StreamingResponse`, `FileResponse`. Use `ORJSONResponse` (or the default class `default_response_class`) for faster JSON.

**Django comparison:** DRF `Response(data, status=status.HTTP_201_CREATED)` and `raise NotFound()`; Django's `JsonResponse`, `HttpResponseRedirect`, `FileResponse`, `StreamingHttpResponse` map almost one to one.

---

<a name="q7"></a>
## Q7. (Easy) What is `APIRouter` and how do you organise routes?
**Answer:** `APIRouter` groups related routes in their own module, like a mini app. You include it in the main app with a prefix, tags and shared dependencies:

```python
# routers/users.py
router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(get_current_user)])

@router.get("/{id}")
async def get_user(id: int): ...

# main.py
app.include_router(users.router, prefix="/api/v1")
```

**Django comparison:** It is the equivalent of a Django app's `urls.py` included with `path("api/v1/", include("users.urls"))`, or a DRF `DefaultRouter` per app.

**How to say it:** "One router per domain, same as one Django app per domain."

---

<a name="q8"></a>
## Q8. (Medium) Does route order matter?
**Answer:** Yes. Routes are matched in the order they are declared. `/users/me` must be declared **before** `/users/{user_id}`, otherwise "me" is captured as `user_id` and fails int validation with 422. Same rule as Django URL patterns, which also match top to bottom.

---

<a name="q9"></a>
## Q9. (Medium) How do you use Enums and `Literal` for parameters?
**Answer:** Use a `str` Enum or `Literal` to restrict allowed values; FastAPI validates and shows a dropdown in the docs.

```python
class Model(str, Enum):
    gpt = "gpt"
    claude = "claude"

@app.get("/models/{name}")
async def get_model(name: Model): ...

@app.get("/search")
async def search(sort: Literal["asc", "desc"] = "asc"): ...
```

**Django comparison:** Like `choices=` on a model field or a `ChoiceField` in DRF.

---

<a name="q10"></a>
## Q10. (Medium) How do you handle headers, cookies, forms and file uploads?
**Answer:**
```python
@app.post("/upload")
async def upload(
    file: UploadFile,
    title: Annotated[str, Form()],
    x_request_id: Annotated[str | None, Header()] = None,   # reads X-Request-Id
    session: Annotated[str | None, Cookie()] = None,
):
    content = await file.read()
```
`UploadFile` spools large files to disk, exposes `filename`, `content_type`, async `read/seek/close`. Forms and files need `python-multipart` installed. You cannot mix a JSON body and form data in one request (the request is either JSON or multipart).

**Django comparison:** `request.FILES["file"]`, `request.POST`, `request.headers`, `request.COOKIES`. DRF uses `MultiPartParser`.

---

<a name="q11"></a>
## Q11. (Medium) How do you accept query parameters as a list or as a Pydantic model?
**Answer:** A list needs `Query` explicitly: `tags: Annotated[list[str], Query()] = []` accepts `?tags=a&tags=b`. Since FastAPI 0.115 you can group query parameters into a Pydantic model: `filters: Annotated[ItemFilter, Query()]`, with `model_config = {"extra": "forbid"}` to reject unknown params. Same for headers and cookies.

**How to say it:** "For list endpoints I put pagination and filters in one `Query` model so it's reusable and documented once."

---

<a name="q12"></a>
## Q12. (Medium) How do you implement pagination?
**Answer:** Offset/limit: `skip: int = 0, limit: int = Query(20, le=100)`; simple but slow for deep pages and inconsistent when rows change. Cursor/keyset: `?after=<last_id>` with `WHERE id > :after ORDER BY id LIMIT n`; fast and stable for large tables and feeds. Return a page model: `{items, total, next_cursor}`. The `fastapi-pagination` library adds helpers.

**Django comparison:** DRF has `PageNumberPagination`, `LimitOffsetPagination`, `CursorPagination` built in and configured in settings. In FastAPI you write it or use a library.

**Tie to your project (P4):** "Large report tables in PNI Hub use DRF pagination; in FastAPI I'd reuse a dependency that returns a `Page` object."

---

<a name="q13"></a>
## Q13. (Medium) How do you version an API in FastAPI?
**Answer:** Most common: **URL prefix** via routers (`/api/v1`, `/api/v2`), each router in its own package; easy to route, cache and document. Alternatives: header version (`Accept: application/vnd.app.v2+json`) via a dependency, or mounting separate sub-apps (`app.mount("/v2", v2_app)`) for completely separate docs. Keep v1 alive with a deprecation date; mark old routes `deprecated=True` in the schema.

**Django comparison:** DRF has `URLPathVersioning`, `NamespaceVersioning`, `AcceptHeaderVersioning` and `request.version`.

---

<a name="q14"></a>
## Q14. (Hard) What is the difference between `include_router` and `mount`?
**Answer:** `include_router` merges a router's routes into the **same** app: shared middleware, shared exception handlers, one OpenAPI schema. `mount("/path", sub_app)` attaches a **separate** ASGI app at a path: it has its own docs, middleware and handlers, and could be any ASGI app (StaticFiles, a second FastAPI app, a Django ASGI app, a Gradio UI).

**How to say it:** "Routers for organising one API; mount for plugging in a different application."

---

<a name="q15"></a>
## Q15. (Hard) How does FastAPI serialise return values like datetimes, UUIDs, ORM objects?
**Answer:** If there is a `response_model`, Pydantic validates and serialises the object (`from_attributes=True` lets it read ORM object attributes). Without one, FastAPI uses `jsonable_encoder`, which converts datetimes to ISO strings, UUID and Decimal to strings, Pydantic models to dicts, then `JSONResponse` dumps it. Returning a `Response` directly skips all this, which is faster but unvalidated. Custom types need a Pydantic serializer (`@field_serializer`) or custom encoder.

**How to say it:** "Return Pydantic or ORM objects with a `response_model`; FastAPI's encoder handles dates, UUIDs and decimals, and the model guarantees the shape."
