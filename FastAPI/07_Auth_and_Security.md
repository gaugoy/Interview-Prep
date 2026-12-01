# Authentication & Security
### [← FastAPI index](./README.md) · [Question Bank](./Question_Bank.md)

Sixteen questions on OAuth2, JWT, API keys, CORS and common attacks. Very commonly asked; Django gives you auth for free, so interviewers want to see that you can build it safely in FastAPI. Your Azure AD / OAuth work in PNI Hub is the anchor story.

**Topics:** [Fundamentals](./01_FastAPI_Fundamentals.md) · [Routing](./02_Routing_and_Parameters.md) · [Pydantic](./03_Pydantic_and_Validation.md) · [Dependencies](./04_Dependency_Injection.md) · [Async](./05_Async_and_Concurrency.md) · [Database](./06_Database_and_SQLAlchemy.md) · [Auth & Security](./07_Auth_and_Security.md) · [Middleware & Errors](./08_Middleware_Errors_Background.md) · [Testing](./09_Testing.md) · [WebSockets & Streaming](./10_WebSockets_and_Streaming.md) · [Deployment](./11_Deployment_and_Performance.md) · [Project Structure](./12_Project_Structure_and_API_Design.md) · [LLM & AI Apps](./13_FastAPI_for_LLM_and_AI_Apps.md) · [Django vs FastAPI](./14_Django_vs_FastAPI_and_Scenarios.md)

## Table of Contents

1. (Easy) [Authentication vs authorization?](#q1)
2. (Easy) [How does authentication work in FastAPI?](#q2)
3. (Easy) [What is a JWT?](#q3)
4. (Easy) [How do you hash passwords?](#q4)
5. (Medium) [Access tokens vs refresh tokens?](#q5)
6. (Medium) [How do you revoke JWTs if they're stateless?](#q6)
7. (Medium) [Explain the OAuth2 flows and which one to use.](#q7)
8. (Medium) [How would you integrate Azure AD (Entra ID) or another IdP in FastAPI?](#q8)
9. (Medium) [How do you implement role- and object-level permissions?](#q9)
10. (Medium) [What is CORS and how do you configure it?](#q10)
11. (Medium) [Does FastAPI protect against CSRF?](#q11)
12. (Medium) [How do you implement API-key authentication?](#q12)
13. (Medium) [How do you add rate limiting?](#q13)
14. (Hard) [What security checklist would you apply to a FastAPI service?](#q14)
15. (Hard) [Where do you store tokens on the client, and why?](#q15)
16. (Hard) [How do you secure service-to-service calls between Django and FastAPI?](#q16)

---

<a name="q1"></a>
## Q1. (Easy) Authentication vs authorization?
**Answer:** **Authentication** = who are you (login, token verification). **Authorization** = what are you allowed to do (roles, permissions, ownership). Status codes: 401 Unauthorized = not authenticated (missing or invalid credentials); 403 Forbidden = authenticated but not allowed.

**Django comparison:** Django's `authenticate()` and `login()` vs `user.has_perm()`, groups, DRF permission classes.

---

<a name="q2"></a>
## Q2. (Easy) How does authentication work in FastAPI?
**Answer:** FastAPI gives **security utilities**, not a full user system: `OAuth2PasswordBearer`, `OAuth2AuthorizationCodeBearer`, `HTTPBearer`, `HTTPBasic`, `APIKeyHeader`, `APIKeyCookie`. They extract credentials and register the scheme in OpenAPI (the "Authorize" button). You write the verification as a dependency:

```python
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DB) -> User:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token", headers={"WWW-Authenticate": "Bearer"})
    user = await db.get(User, int(payload["sub"]))
    if not user or not user.is_active:
        raise HTTPException(401)
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]
```

**Django comparison:** Django: `AuthenticationMiddleware` sets `request.user`; DRF `authentication_classes` (Session, Token, JWT via simplejwt). In FastAPI, `get_current_user` is your authentication class.

---

<a name="q3"></a>
## Q3. (Easy) What is a JWT?
**Answer:** JSON Web Token: `header.payload.signature`, base64url-encoded. The payload holds claims (`sub`, `exp`, `iat`, `iss`, `aud`, roles). The signature (HMAC HS256 with a secret, or RS256/ES256 with a private key) proves it wasn't modified. It's **signed, not encrypted**: anyone can read the payload, so never put secrets in it. Stateless: the server verifies it without a DB lookup.

**How to say it:** "A JWT is a tamper-proof ID card, not a secret envelope."

---

<a name="q4"></a>
## Q4. (Easy) How do you hash passwords?
**Answer:** Use a slow, salted algorithm: **Argon2** (`argon2-cffi`, `pwdlib`) or **bcrypt**. Never MD5/SHA-256 alone, never store plain text. `passlib` was popular but is unmaintained; FastAPI docs now use `pwdlib` with Argon2.

**Django comparison:** Django does this for you (`make_password`, PBKDF2 by default, Argon2 optional via `PASSWORD_HASHERS`).

---

<a name="q5"></a>
## Q5. (Medium) Access tokens vs refresh tokens?
**Answer:** **Access token**: short-lived (5 to 15 min), sent on every request. **Refresh token**: long-lived (days), used only at `/auth/refresh` to get a new access token; stored securely (HttpOnly, Secure, SameSite cookie), rotated on each use and revocable in a DB/Redis allow- or deny-list. This limits damage if an access token leaks while keeping users logged in.

**Django comparison:** `djangorestframework-simplejwt` provides exactly this (with `ROTATE_REFRESH_TOKENS`, blacklist app).

---

<a name="q6"></a>
## Q6. (Medium) How do you revoke JWTs if they're stateless?
**Answer:** Options: short expiry plus refresh-token revocation; a Redis deny-list of `jti` (token id) until expiry; a `token_version` on the user incremented on logout/password change and checked against a claim. Each adds a lookup, trading some statelessness for control.

**How to say it:** "Pure stateless JWT can't be revoked; I keep access tokens short and make refresh tokens revocable."

---

<a name="q7"></a>
## Q7. (Medium) Explain the OAuth2 flows and which one to use.
**Answer:** **Authorization Code + PKCE**: user logs in at the identity provider, app gets a code, exchanges it for tokens; use for web, SPA and mobile apps. **Client Credentials**: service-to-service, no user. **Password grant**: app collects username/password directly; legacy, avoid except for first-party demos (FastAPI's tutorial uses it for simplicity). **Device code**: TVs/CLIs. OpenID Connect (OIDC) adds an `id_token` for identity on top of OAuth2.

**Tie to your project (P4):** "PNI Hub uses Azure AD with OAuth2/OIDC: the auth-code flow for users and client credentials for service integrations."

---

<a name="q8"></a>
## Q8. (Medium) How would you integrate Azure AD (Entra ID) or another IdP in FastAPI?
**Answer:** Let the frontend do the Authorization Code + PKCE flow. FastAPI only **validates** the bearer token: fetch the IdP's JWKS (public keys) from the OIDC discovery URL, cache them, verify signature (RS256), `iss`, `aud`, `exp`, then map claims (`oid`, `roles`, `groups`, `scp`) to your user and permissions. Libraries: `fastapi-azure-auth`, `authlib`, `PyJWT` with `PyJWKClient`.

**Django comparison:** In Django you'd use `django-auth-adfs`, `mozilla-django-oidc` or `msal` with a custom DRF authentication class.

**How to say it:** "The API never sees passwords; it trusts the IdP's signed tokens and enforces roles from claims."

---

<a name="q9"></a>
## Q9. (Medium) How do you implement role- and object-level permissions?
**Answer:** Role-level: a dependency factory `require_role("admin")` or scope checks with `Security`. Object-level: load the object, then check `obj.owner_id == user.id or user.is_admin` in the service layer; return 404 rather than 403 if you don't want to reveal existence. Libraries: `casbin`, `oso`/Polar, `fastapi-permissions`.

**Django comparison:** DRF `has_permission` and `has_object_permission`, `django-guardian` for per-object permissions.

---

<a name="q10"></a>
## Q10. (Medium) What is CORS and how do you configure it?
**Answer:** Cross-Origin Resource Sharing: browsers block JS on `app.example.com` from reading responses from `api.example.com` unless the API allows that origin. Configure with `CORSMiddleware`:

```python
app.add_middleware(CORSMiddleware,
    allow_origins=["https://app.example.com"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"])
```
Never use `allow_origins=["*"]` together with credentials. CORS is a browser rule, not server security; curl ignores it.

**Django comparison:** `django-cors-headers` with `CORS_ALLOWED_ORIGINS`.

---

<a name="q11"></a>
## Q11. (Medium) Does FastAPI protect against CSRF?
**Answer:** Not automatically. If you authenticate with **Bearer tokens in headers**, CSRF isn't an issue because browsers don't attach them automatically. If you use **cookies** (sessions or JWT in cookies), you need CSRF protection: `SameSite=Lax/Strict` cookies plus a CSRF token (double-submit) via a library like `starlette-csrf` or `fastapi-csrf-protect`.

**Django comparison:** Django has `CsrfViewMiddleware` on by default. This is a classic "Django gives you this, FastAPI doesn't" answer.

---

<a name="q12"></a>
## Q12. (Medium) How do you implement API-key authentication?
**Answer:** `APIKeyHeader(name="X-API-Key")` + a dependency that looks up a **hashed** key in the DB, checks it's active and returns the client. Use for machine clients and internal services; rotate keys, scope them, log usage, compare with `secrets.compare_digest` to avoid timing attacks.

---

<a name="q13"></a>
## Q13. (Medium) How do you add rate limiting?
**Answer:** `slowapi` (limits library port) or `fastapi-limiter` with Redis for per-user/per-IP limits shared across workers; or at the gateway (Nginx `limit_req`, API Gateway, Cloudflare). Return 429 with `Retry-After`. For LLM endpoints also limit tokens/cost per user per day.

**Django comparison:** DRF throttling (`UserRateThrottle`, `AnonRateThrottle`) is built in; FastAPI needs a library.

---

<a name="q14"></a>
## Q14. (Hard) What security checklist would you apply to a FastAPI service?
**Answer:** HTTPS only (TLS at the proxy), `TrustedHostMiddleware`, `HTTPSRedirectMiddleware`, security headers (HSTS, `X-Content-Type-Options`, CSP if serving HTML), strict CORS, input models with `extra="forbid"` and length limits, body size limits at the proxy, parameterised SQL, secrets from env/Key Vault via `SecretStr`, docs disabled or protected in production, rate limiting, auth on every router by default, dependency scanning (`pip-audit`), structured logs without tokens/PII, and OWASP API Top 10 review (especially broken object-level authorization).

**How to say it:** "Django ships many of these defaults; in FastAPI I make them an explicit checklist in the project template."

---

<a name="q15"></a>
## Q15. (Hard) Where do you store tokens on the client, and why?
**Answer:** Access token in memory (JS variable) and refresh token in an HttpOnly, Secure, SameSite cookie is the common balance: XSS can't read the cookie, and CSRF risk is limited to the refresh endpoint (protect it with SameSite and a CSRF token). `localStorage` is readable by any XSS script, so avoid it for long-lived tokens. For server-rendered or same-site apps, plain session cookies are fine.

---

<a name="q16"></a>
## Q16. (Hard) How do you secure service-to-service calls between Django and FastAPI?
**Answer:** OAuth2 client credentials from the same IdP (each service has an app registration and gets tokens with an audience for the other), or mTLS inside the cluster, or signed internal JWTs with a shared JWKS. Never forward user passwords. Propagate the user's identity with the user token (on-behalf-of flow) when the downstream needs user-level permissions.

**Tie to your project (P4/P3):** "If the MCP server or an AI service called PNI Hub's DRF APIs, I'd use Azure AD client credentials with scoped app roles, plus on-behalf-of when user-level data access matters."
