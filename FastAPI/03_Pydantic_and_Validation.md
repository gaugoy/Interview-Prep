# Pydantic & Validation
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Sixteen questions on Pydantic v2, the heart of FastAPI. You already know Pydantic from LangChain structured output, so connect the two: the same models validate API requests and LLM outputs.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What is a Pydantic `BaseModel`?](#q1)
2. (Easy) [What changed from Pydantic v1 to v2?](#q2)
3. (Easy) [What is `Field` and what can you configure with it?](#q3)
4. (Easy) [How do you write custom validators?](#q4)
5. (Easy) [Why use separate schemas like `UserCreate`, `UserUpdate`, `UserRead`?](#q5)
6. (Medium) [How do you convert ORM objects to Pydantic models?](#q6)
7. (Medium) [What is the difference between lax and strict mode?](#q7)
8. (Medium) [How do you handle partial updates (PATCH)?](#q8)
9. (Medium) [What are computed fields and field serializers?](#q9)
10. (Medium) [How do you handle nested models and lists?](#q10)
11. (Medium) [What is pydantic-settings and how do you manage configuration?](#q11)
12. (Medium) [What does a 422 error look like and can you customise it?](#q12)
13. (Hard) [What is `TypeAdapter` and discriminated unions?](#q13)
14. (Hard) [How does Pydantic connect FastAPI with LLM structured output?](#q14)
15. (Hard) [How do you validate untrusted data safely (size limits, extra fields)?](#q15)
16. (Hard) [Pydantic vs dataclasses vs TypedDict: when to use which?](#q16)

---

<a name="q1"></a>
## Q1. (Easy) What is a Pydantic `BaseModel`?
**Answer:** A class whose attributes are declared with type hints. When you create an instance, Pydantic validates and coerces the input (in "lax" mode, `"5"` becomes `5`), raises `ValidationError` with all errors if invalid, and gives you methods: `model_dump()` (to dict), `model_dump_json()`, `model_validate(obj)`, `model_validate_json(str)`, `model_json_schema()`, `model_copy(update=...)`.

```python
class Item(BaseModel):
    name: str
    price: float = Field(gt=0)
    tags: list[str] = []
```

**Django comparison:** Close to a DRF `Serializer`: declares fields, validates, converts to and from Python. But it does not know about the database or `save()`.

---

<a name="q2"></a>
## Q2. (Easy) What changed from Pydantic v1 to v2?
**Answer:** v2 (2023) rewrote the core in Rust (`pydantic-core`): validation is roughly 5 to 50 times faster. API renames: `.dict()` → `model_dump()`, `.json()` → `model_dump_json()`, `parse_obj` → `model_validate`, `orm_mode` → `from_attributes`, `class Config` → `model_config = ConfigDict(...)`, `@validator` → `@field_validator`, `@root_validator` → `@model_validator`. Added strict mode, `TypeAdapter`, computed fields, better serialization control. FastAPI supports v2 fully (v1 support was dropped in recent versions).

**How to say it:** "If I see `.dict()` and `orm_mode` in a codebase, I know it's v1-era and plan a migration with `bump-pydantic`."

---

<a name="q3"></a>
## Q3. (Easy) What is `Field` and what can you configure with it?
**Answer:** `Field()` adds constraints and metadata to a model attribute: `default`, `default_factory=list`, `gt/ge/lt/le`, `min_length/max_length`, `pattern`, `alias` (accept `userName` but store `user_name`), `description`, `examples`, `exclude=True`, `frozen=True`. Descriptions and examples appear in the OpenAPI docs and, for LLM structured output, help the model fill fields correctly.

**Django comparison:** Like DRF field arguments (`max_length`, `required`, `source=`, `help_text`). `alias` is similar to DRF's `source`.

---

<a name="q4"></a>
## Q4. (Easy) How do you write custom validators?
**Answer:**
```python
from pydantic import BaseModel, field_validator, model_validator

class SignUp(BaseModel):
    username: str
    password: str
    confirm: str

    @field_validator("username")
    @classmethod
    def no_spaces(cls, v: str) -> str:
        if " " in v:
            raise ValueError("no spaces allowed")
        return v.lower()

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.confirm:
            raise ValueError("passwords do not match")
        return self
```
`field_validator` checks one field (`mode="before"` runs before type coercion). `model_validator` checks across fields. Raising `ValueError` becomes a 422 response in FastAPI.

**Django comparison:** DRF `validate_<field>(self, value)` and `validate(self, attrs)`. Exactly the same idea.

---

<a name="q5"></a>
## Q5. (Easy) Why use separate schemas like `UserCreate`, `UserUpdate`, `UserRead`?
**Answer:** Each operation needs a different shape. `UserCreate` has the password and required fields. `UserUpdate` has every field optional (for PATCH). `UserRead` has `id` and timestamps but never the password. `UserInDB` has `hashed_password`. Share common fields through a `UserBase` parent class.

**Django comparison:** In DRF you often use one `ModelSerializer` with `read_only_fields` and `extra_kwargs={"password": {"write_only": True}}`. FastAPI makes it explicit with separate classes, which is more code but safer and clearer in the docs.

**How to say it:** "Input models describe what the client may send; output models describe what we promise to return. Mixing them is how passwords leak."

---

<a name="q6"></a>
## Q6. (Medium) How do you convert ORM objects to Pydantic models?
**Answer:** Set `model_config = ConfigDict(from_attributes=True)` and either return the ORM object with a `response_model`, or call `UserRead.model_validate(orm_user)`. Pydantic reads attributes instead of dict keys. Watch out for lazy-loaded relationships: with async SQLAlchemy, accessing an unloaded relationship during serialization raises `MissingGreenlet`, so eager-load with `selectinload`.

**Django comparison:** A DRF `ModelSerializer(instance)` does the same; `select_related`/`prefetch_related` solve the same N+1 problem that `selectinload`/`joinedload` solve in SQLAlchemy.

---

<a name="q7"></a>
## Q7. (Medium) What is the difference between lax and strict mode?
**Answer:** By default Pydantic is **lax**: it coerces compatible types (`"42"` → `42`, `"true"` → `True`). **Strict** mode (`Field(strict=True)`, `StrictInt`, or `ConfigDict(strict=True)`) rejects anything that isn't already the exact type. Use strict for money, IDs, or internal service-to-service contracts where silent coercion could hide bugs.

---

<a name="q8"></a>
## Q8. (Medium) How do you handle partial updates (PATCH)?
**Answer:** Make all fields optional in an update model, then use only the fields the client actually sent:

```python
class ItemUpdate(BaseModel):
    name: str | None = None
    price: float | None = None

@app.patch("/items/{id}")
async def patch_item(id: int, data: ItemUpdate, db: DB):
    item = await get_or_404(db, id)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
```
`exclude_unset=True` is the key: it separates "client sent null" from "client didn't send it".

**Django comparison:** DRF `serializer = S(instance, data=request.data, partial=True)`.

---

<a name="q9"></a>
## Q9. (Medium) What are computed fields and field serializers?
**Answer:** `@computed_field` adds a derived value to the output (`full_name` from first and last name) and includes it in the schema. `@field_serializer("created_at")` customises how one field is serialised (format a date, round a decimal). `@model_serializer` controls the whole output.

**Django comparison:** Like DRF `SerializerMethodField` and overriding `to_representation`.

---

<a name="q10"></a>
## Q10. (Medium) How do you handle nested models and lists?
**Answer:** Just nest types: `class Order(BaseModel): items: list[OrderItem]; address: Address`. Pydantic validates recursively and error locations show the full path (`["body", "items", 2, "price"]`). Self-referencing models (trees, comments with replies) work with forward references.

**Django comparison:** DRF nested serializers, but writable nested serializers in DRF need custom `create()`/`update()`. In FastAPI you validate the nested input easily; saving it to the DB is still your code.

---

<a name="q11"></a>
## Q11. (Medium) What is pydantic-settings and how do you manage configuration?
**Answer:** `pydantic-settings` provides `BaseSettings`: a model that reads values from environment variables and `.env` files, validates them and fails at startup if something is missing.

```python
class Settings(BaseSettings):
    database_url: PostgresDsn
    jwt_secret: SecretStr
    debug: bool = False
    model_config = SettingsConfigDict(env_file=".env")

@lru_cache
def get_settings() -> Settings:
    return Settings()
```
Inject with `Depends(get_settings)` and override it in tests.

**Django comparison:** Replaces `settings.py` + `django-environ`/`os.environ`. Advantage: typed and validated, so a wrong `DATABASE_URL` fails at boot, not at the first query. `SecretStr` hides secrets in logs.

---

<a name="q12"></a>
## Q12. (Medium) What does a 422 error look like and can you customise it?
**Answer:** When validation fails FastAPI returns `422 Unprocessable Entity` with `{"detail": [{"type": "int_parsing", "loc": ["query", "page"], "msg": "...", "input": "abc"}]}`. Customise by registering a handler for `RequestValidationError`:

```python
@app.exception_handler(RequestValidationError)
async def handler(request, exc):
    return JSONResponse(status_code=400, content={"errors": exc.errors()})
```
Note: a validation error in your **response** model is a server bug and returns 500, not 422.

**Django comparison:** DRF returns 400 with `{"field": ["error"]}`. If your frontend expects DRF-style errors, a custom handler can reformat them.

---

<a name="q13"></a>
## Q13. (Hard) What is `TypeAdapter` and discriminated unions?
**Answer:** `TypeAdapter(list[Item])` validates types that aren't models (lists, unions, dicts) with the same engine. A **discriminated union** picks the right model by a tag field, which is faster and gives clearer errors:

```python
class Card(BaseModel): kind: Literal["card"]; number: str
class UPI(BaseModel):  kind: Literal["upi"];  vpa: str
Payment = Annotated[Card | UPI, Field(discriminator="kind")]
```

**Tie to your project (P1):** "Different evaluation result types or tool-call payloads from an LLM map naturally to a discriminated union."

---

<a name="q14"></a>
## Q14. (Hard) How does Pydantic connect FastAPI with LLM structured output?
**Answer:** The same `BaseModel` can define the API request, the LLM's expected output (`llm.with_structured_output(Evaluation)` in LangChain) and the API response. Its JSON Schema (`model_json_schema()`) is what both OpenAPI and tool-calling LLMs consume. One model, three uses: validate the client, constrain the model, document the API.

**How to say it:** "Pydantic is the contract layer of my AI services: the LLM fills the model, Pydantic validates it, FastAPI returns it."

**Tie to your project (P1/P3):** "In the promotion workflow, the evaluation output is a Pydantic model; exposed via FastAPI, the same model would be the response schema."

---

<a name="q15"></a>
## Q15. (Hard) How do you validate untrusted data safely (size limits, extra fields)?
**Answer:** `ConfigDict(extra="forbid")` rejects unknown fields (catches typos and mass-assignment attempts); `max_length` on strings and lists stops huge payloads; limit request body size at the proxy (Nginx `client_max_body_size`) because FastAPI reads the body before validating; never put `is_admin` or `owner_id` in a create model the client controls.

**Django comparison:** DRF ignores unknown fields by default; mass assignment is prevented by `fields`/`read_only_fields`. In FastAPI, the input model is your allow-list.

---

<a name="q16"></a>
## Q16. (Hard) Pydantic vs dataclasses vs TypedDict: when to use which?
**Answer:** `BaseModel`: runtime validation and serialization; use at boundaries (API, LLM output, config). `dataclasses`: lightweight internal data, no validation (Pydantic dataclasses add it). `TypedDict`: type hints for dicts with zero runtime cost; LangGraph state often uses it. FastAPI accepts all three for bodies, but `BaseModel` gives the most control.

**How to say it:** "Validate at the edges with Pydantic; inside the system, cheaper structures are fine."
