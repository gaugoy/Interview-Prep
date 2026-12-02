# Deployment & Performance
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Fifteen questions on running FastAPI in production: Uvicorn, Gunicorn, workers, Docker, Kubernetes, caching and tuning. Interviewers love "how many workers?" and "how would you scale this?".

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [What is Uvicorn and how is it different from Gunicorn?](#q1)
2. (Easy) [How many workers should you run?](#q2)
3. (Easy) [How do you Dockerise a FastAPI app?](#q3)
4. (Easy) [What does a typical production architecture look like?](#q4)
5. (Medium) [Why put Nginx (or a reverse proxy) in front of Uvicorn?](#q5)
6. (Medium) [How do you add health checks?](#q6)
7. (Medium) [How do you cache in FastAPI?](#q7)
8. (Medium) [How do you run database migrations in deployment?](#q8)
9. (Medium) [How do you do zero-downtime deployments?](#q9)
10. (Medium) [What makes FastAPI responses faster?](#q10)
11. (Hard) [How do you profile a slow endpoint?](#q11)
12. (Hard) [How do you deploy FastAPI serverless (AWS Lambda / Azure Functions)?](#q12)
13. (Hard) [How do you handle configuration and secrets per environment?](#q13)
14. (Hard) [How do you scale a FastAPI service horizontally?](#q14)
15. (Hard) [uv, Poetry or pip: how do you manage dependencies?](#q15)

---

<a name="q1"></a>
## Q1. (Easy) What is Uvicorn and how is it different from Gunicorn?
**Answer:** **Uvicorn** is an ASGI server: it speaks HTTP/WebSocket and runs your async app (with uvloop and httptools for speed). **Gunicorn** is a WSGI process manager/server: it forks and supervises worker processes, restarts dead ones, handles signals. For FastAPI you can run `gunicorn -k uvicorn_worker.UvicornWorker -w 4 app.main:app` (Gunicorn manages, Uvicorn workers serve), or just `uvicorn app.main:app --workers 4` (Uvicorn now has its own multi-process supervisor). In Kubernetes, many teams run **one Uvicorn process per container** and let K8s handle replicas and restarts.

**Django comparison:** Django: `gunicorn project.wsgi -w 4 --threads 2`; for async Django, `gunicorn -k uvicorn_worker.UvicornWorker project.asgi`.

---

<a name="q2"></a>
## Q2. (Easy) How many workers should you run?
**Answer:** Start with roughly `(2 × CPU cores) + 1` for Gunicorn sync apps, but for async FastAPI one worker per core is usually enough because each worker handles many concurrent requests. Then measure: CPU, memory (each worker loads the app and any models), latency. In containers, prefer fewer workers per pod and more pods. ML models loaded in memory change the maths: each worker gets its own copy.

**How to say it:** "Workers give CPU parallelism; async gives I/O concurrency. I size workers by cores and memory, then load test."

---

<a name="q3"></a>
## Q3. (Easy) How do you Dockerise a FastAPI app?
**Answer:**
```dockerfile
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ./app ./app
USER 1000
CMD ["fastapi", "run", "app/main.py", "--port", "8000", "--proxy-headers"]
```
Best practices: copy requirements first for layer caching, slim or distroless base, non-root user, multi-stage builds for compiled deps, `uv` for fast installs, healthcheck, no secrets in the image.

---

<a name="q4"></a>
## Q4. (Easy) What does a typical production architecture look like?
**Answer:** Client → CDN/WAF → load balancer / Nginx / ingress (TLS, gzip, body limits, timeouts) → N containers running Uvicorn → Postgres (via PgBouncer), Redis (cache, rate limits, pub/sub), message broker + workers (Celery/ARQ) → observability (logs, metrics, traces). Config via env vars/Key Vault; migrations run as a separate job before rollout.

**Tie to your project (P4):** "Same shape as PNI Hub's Django stack with Redis and RabbitMQ; only the app server changes from Gunicorn WSGI to Uvicorn."

---

<a name="q5"></a>
## Q5. (Medium) Why put Nginx (or a reverse proxy) in front of Uvicorn?
**Answer:** TLS termination, serving static files, buffering slow clients, request size limits, rate limiting, compression, load balancing across instances, WebSocket upgrade handling. Run Uvicorn with `--proxy-headers --forwarded-allow-ips` so `request.client` and URL scheme reflect the real client. In Kubernetes the ingress controller plays this role.

---

<a name="q6"></a>
## Q6. (Medium) How do you add health checks?
**Answer:** `/health/live` (process is up, no dependencies checked) for liveness probes; `/health/ready` (DB, Redis, model loaded) for readiness probes so the pod receives traffic only when ready. Keep them cheap, unauthenticated but not exposing internals, and excluded from access logs and traces.

---

<a name="q7"></a>
## Q7. (Medium) How do you cache in FastAPI?
**Answer:** HTTP caching headers (`Cache-Control`, `ETag` with 304) for GETs; Redis caching of expensive results (`fastapi-cache2` decorator or manual `get/set` with TTL); in-process `functools.lru_cache`/`cachetools` for config and small lookups (per worker, so not shared); for LLMs, semantic caching or exact prompt caching plus provider prompt caching.

**Django comparison:** Django's cache framework (`cache.get/set`, `@cache_page`, per-view cache) is built in; FastAPI needs a library or your own helper.

---

<a name="q8"></a>
## Q8. (Medium) How do you run database migrations in deployment?
**Answer:** As a separate step (Kubernetes Job, init container, or CI step) running `alembic upgrade head` once before the new version rolls out, never inside every worker's startup (race conditions). Write backward-compatible migrations (expand, deploy, contract) so old and new versions can run side by side during rolling updates.

**Django comparison:** Same as running `python manage.py migrate` as a release step.

---

<a name="q9"></a>
## Q9. (Medium) How do you do zero-downtime deployments?
**Answer:** Rolling updates or blue-green behind the load balancer, readiness probes, graceful shutdown (Uvicorn `--timeout-graceful-shutdown`, lifespan cleanup; K8s `preStopHook` sleep so the LB stops routing first), backward-compatible DB migrations and API versions. Long-lived streams/WebSockets need longer termination grace or client reconnect logic.

---

<a name="q10"></a>
## Q10. (Medium) What makes FastAPI responses faster?
**Answer:** `ORJSONResponse` (or returning `Response` with pre-serialised JSON) for big payloads; avoid double validation (returning a dict + `response_model` validates again); `GZipMiddleware` for large responses; pagination; async DB with proper indexes; connection pooling; caching; avoiding blocking calls; uvloop + httptools (`uvicorn[standard]`); offloading heavy work.

---

<a name="q11"></a>
## Q11. (Hard) How do you profile a slow endpoint?
**Answer:** Measure first: tracing spans (OpenTelemetry) show if time is in DB, HTTP calls or Python. Then `pyinstrument` middleware (profile per request with `?profile=1` in dev), `py-spy` on a live process, `EXPLAIN ANALYZE` for slow SQL, SQLAlchemy `echo=True` to count queries (N+1), and load tests to reproduce.

**Django comparison:** `django-debug-toolbar` and `django-silk` show queries per request; in FastAPI you combine tracing, SQL logging and pyinstrument.

---

<a name="q12"></a>
## Q12. (Hard) How do you deploy FastAPI serverless (AWS Lambda / Azure Functions)?
**Answer:** Wrap the ASGI app with **Mangum** for Lambda + API Gateway, or use Azure Functions' ASGI support. Pros: scale to zero, pay per request. Cons: cold starts (worse with heavy imports or models), no long-lived WebSockets/streams on some gateways, DB connection storms (use RDS Proxy/PgBouncer), execution time limits. Containers (ECS/Cloud Run/AKS/Azure Container Apps) are usually better for LLM streaming.

---

<a name="q13"></a>
## Q13. (Hard) How do you handle configuration and secrets per environment?
**Answer:** `pydantic-settings` reading env vars; secrets injected at runtime from Azure Key Vault / AWS Secrets Manager / K8s Secrets (with CSI driver), never baked into images or committed; separate settings per environment via env vars, not code branches; validate at startup so misconfig fails fast.

---

<a name="q14"></a>
## Q14. (Hard) How do you scale a FastAPI service horizontally?
**Answer:** Keep the app stateless (sessions, rate limits, WebSocket fan-out, job state in Redis/DB), add replicas behind the LB (K8s HPA on CPU or custom metrics like in-flight requests or queue depth), scale DB with read replicas and pooling, move slow work to queues and scale workers separately, cache aggressively. The real limits are usually the DB and third-party rate limits (LLM providers).

---

<a name="q15"></a>
## Q15. (Hard) uv, Poetry or pip: how do you manage dependencies?
**Answer:** `uv` (fast, lockfile `uv.lock`, manages Python versions) is now the common choice for new projects; Poetry is also mature; plain `pip` + `pip-tools` (`requirements.in` → pinned `requirements.txt`) for simplicity. Always pin and lock, separate dev dependencies, scan with `pip-audit`, and upgrade FastAPI/Starlette/Pydantic together because they're tightly coupled.
