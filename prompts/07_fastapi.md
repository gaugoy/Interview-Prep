# 07 — FastAPI (with Django comparisons) · say **"FastAPI"**

Inherits [`00_shared_rules.md`](./00_shared_rules.md).

| | |
|---|---|
| **Folder** | `FastAPI/` (14 topic files, `01_…` to `14_…`) |
| **Index to read first** | `FastAPI/Question_Bank.md` · `FastAPI/README.md` (topic table, counts, concept map, rapid-fire) |
| **Don't touch** | Other stacks' folders, and the README project table unless I ask |
| **Versions** | FastAPI 0.115+, Starlette, Pydantic v2, SQLAlchemy 2.0, Alembic, Uvicorn |

## Answer frame (in this order; skip a part only when it adds nothing)

1. **Answer:** plain English first: what it is, how it works, the trade-off. Code only when it is the syntax interviewers expect.
2. **Simple version:** one-line analogy.
3. **Django comparison:** the Django / DRF equivalent and the real difference. This is the point of this stack: I am a Django engineer.
4. **How to say it:** one or two sentences to say out loud.
5. **Tie to your project (Pn):** P1 promotion workflow (LangGraph), P2 FinSight RAG, P3 MCP server, P4 PNI Hub (Django/DRF). Never invent metrics; unknown numbers stay `\[Fill: …\]`.

Depth by level: **(Easy)** Answer + 1–2 parts · **(Medium)** full frame · **(Hard)** full frame plus production concerns.

## Correctness rules

- Pydantic v2 names only (`model_dump`, `model_validate`, `field_validator`, `ConfigDict(from_attributes=True)`); mention v1 names only to explain migration.
- `lifespan`, not `@app.on_event`. `Annotated[..., Depends(...)]` style. SQLAlchemy 2.0 `select()` + `Mapped[...]` style.
- Mark version-specific behaviour explicitly; check docs instead of guessing.

## Format

Same as other stacks: `<a name="qN"></a>` + `## QN. (Easy|Medium|Hard) Title` + `**Answer:**`, `---` between questions, TOC at the top, continuous numbering. Changing a title means updating the same line in `FastAPI/Question_Bank.md`.

## Workflow

1. Find the question with `python3 tools/find.py <words> --stack FastAPI` and open only that block.
2. New question: gap-check `Question_Bank.md`, append to the right topic file, update its TOC, the bank and the README counts.
3. Validate: `python3 tools/validate.py --file "FastAPI/<file>.md"` → 0 errors, then `python3 tools/build_index.py`.
