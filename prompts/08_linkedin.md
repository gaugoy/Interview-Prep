# 08 — LinkedIn interview questions · say **"LinkedIn"**

Inherits [`00_shared_rules.md`](./00_shared_rules.md).

| | |
|---|---|
| **Folder** | `LinkedIn Questions/` — one file per sheet tab, numbered in tab order (`01_ML_Fundamentals.md` … `09_Coding_for_ML.md`) |
| **Index to read first** | `LinkedIn Questions/Question_Bank.md` · `LinkedIn Questions/README.md` (tab → file table, by-company table) |
| **Source** | Google Sheet "ML Interview Question Bank (LinkedIn)", id `1XVhlsqMpy4VhskY-jMBGBFAtaQY8Pz-s9Tny3qI-Ltg`. Columns: Question · Date Added · Source. A separate cloud agent fills it every morning. **Read only — never write to the sheet.** |
| **Reference answer** | [`04_RAG.md`](../LinkedIn%20Questions/04_RAG.md) — copy its shape and depth |
| **Scope** | Active tabs: **RAG** (`04_RAG.md`) and **ML System Design** (`06_ML_System_Design.md`). Start another tab only when I ask. |

## Tab → file

| Tab | File | Master set to cross-reference |
|---|---|---|
| ML Fundamentals | `01_ML_Fundamentals.md` | `Python/07_Data_and_AI.md` |
| Deep Learning | `02_Deep_Learning.md` | — |
| LLM & GenAI | `03_LLM_and_GenAI.md` | `LangChain LangGraph/` 01–05 |
| RAG | `04_RAG.md` | `LangChain LangGraph/06_RAG.md`, 04, 12, 13, 14 |
| AI Agents | `05_AI_Agents.md` | `LangChain LangGraph/` 07–10 |
| ML System Design | `06_ML_System_Design.md` | `LangChain LangGraph/14_System_Design.md` |
| MLOps | `07_MLOps.md` | `LangChain LangGraph/12_…`, `13_…` |
| Stats & Probability | `08_Stats_and_Probability.md` | — |
| Coding for ML | `09_Coding_for_ML.md` | `Python/06_DSA.md` |

## Question block format

```text
<a name="qN"></a>
## QN. (Easy|Medium|Hard) <sheet question text, word for word>
> 🏢 **Asked at:** <Company> (<role> interview) · 📅 <Date Added> · 🔗 **Master ref:** [LangChain RAG · Q5](../LangChain%20LangGraph/06_RAG.md#q5)

**Answer:** ...

---
```
- **Title is the sheet text verbatim.** `tools/linkedin_sync.py` matches rows on it. Never reword a title.
- **Asked at:** company name only (EY, Cognizant, Deloitte India, PwC, Wipro…), plus the role if the post gives it. Never a person's name, never "post by X". If the post describes an interview but names no company → `Interview (company not named)`. If it's a general post → `General`. A company that only *published* the post (a training firm, a newsletter) is not where it was asked → `General`.
- **Master ref:** link the closest master-set question(s) with a `[Label · QN](path#qN)` label. If none → `New (only here)`. The full answer is **always** written here anyway; the ref is for deeper reading.
- Numbering is continuous and append-only. TOC line: `N. (Level) [Title](#qN) — Company` (company in **bold** when named).

## Answer frame (precise, last-minute readable)

Same frame as [`06_langchain.md`](./06_langchain.md): **Answer** (3–6 sentences to say out loud) → table / steps / diagram → **Formula** with a worked example when the topic has one → short **Code** only when it is what interviewers expect → **Follow-up:** / **Gotcha:** one line each. Depth by level: Easy = answer + 1–2 parts; Medium = full frame; Hard = full frame + trade-offs and production concerns. Same correctness rules (LangChain 1.x imports, `langchain_classic` for legacy retrievers). Mark made-up numbers *(illustrative)*; only P1–P4 numbers in `LangChain LangGraph/README.md` are real.

## No repeats (the core rule)

1. **Exact repeat** (same text already a title or an "Also asked as" line) → skip. `tools/linkedin_sync.py` finds these.
2. **Same question, different wording** (judge it: would one answer serve both?) → don't add a new question. Add under the existing one:
   `> 🔁 **Also asked as:** "<sheet text verbatim>" (<Company or General>, <date>)` — as a second line in the existing blockquote, after a `>` spacer line. If it brings a new company, add the company to the By-company table.
3. **Related but different angle** → new question, and link the related one (`[RAG · Q4](#q4)`) instead of repeating its content.
4. **Already in a master set** → still write the full answer here, add the Master ref.
5. **Specialist / rarely asked for my profile** (e.g. GPU cluster sizing, face recognition, on-device OCR) → don't write a full answer. Add a line to the file's "Skipped for now" list:
   `- ⏭️ **Skipped:** "<sheet text verbatim>" — <Company> · <date>. **If asked anyway:** <3–4 sentence answer>`. The sync script treats it as covered.

## System design answer frame (`06_ML_System_Design.md`)

Every design question uses the same blocks, in this order: **Answer:** (say this first) → **1. Clarify** → **2. Requirements and numbers** (back-of-envelope) → **3. High-level design** (ASCII flowchart in a ```` ```text ```` block) → **4. Blocks you need** (table: block · job · choice) → **5. Low-level design** (schema, features/labels, model, API, one worked formula) → **6. Metrics** (offline · online · system) → **7. Trade-offs and follow-ups** → **Gotcha**. Non-design questions (trade-off or "what breaks" questions) use Answer + table + flowchart. Keep the language simple and speakable; the toolkit in Part 0 is shared and is not repeated per question.

## Daily sync (manual run or the scheduled agent)

1. Read each active tab with the Google Sheets connector: `get_values` on `RAG!A1:C1000` and `'ML System Design'!A1:C1000`. Save rows as JSON `[[question, date, source], ...]` in the scratchpad.
2. `python3 tools/linkedin_sync.py --tab RAG --rows <rows.json>` → prints only rows not yet in the file (exact match on titles and "Also asked as" lines).
3. For each new row: decide rule 2/3 above (check `04_RAG.md` TOC + `python3 tools/find.py <words>` for master refs), then append or record the variant.
4. Update in the same run: the file TOC, `Question_Bank.md` (regenerate the section), `README.md` (count, "synced to" date, By-company table), and the `_Last updated_` line in `AGENT_INDEX.md`.
5. Validate: `python3 tools/validate.py --file "LinkedIn Questions/<file>.md"` → 0 errors, then `python3 tools/build_index.py`.
6. No new rows → change nothing and say so.
7. Git (scheduled run only): commit `docs(linkedin): sync <tab> questions <date>` on branch `linkedin/daily-sync`, push, and open or update one PR. Never push to `main`.
