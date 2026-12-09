# Audit catalog

Layers AU1 to AU12. Each check has an ID, what to verify, and a default severity. Adjust severity by real impact (a missing check on a public marketing page is not a missing check on a payment route).

## Contents
AU1 Secrets and config hygiene · AU2 Authentication and sessions · AU3 Authorization per endpoint · AU4 Object ownership (IDOR) · AU5 Input, injection, XSS, CSRF · AU6 Transport, headers, CORS, cookies · AU7 File upload and storage · AU8 Data exposure and privacy · AU9 Errors and logging · AU10 Dependencies and supply chain · AU11 Infrastructure and deployment config · AU12 Mock leftovers and business logic

Baseline categories follow the OWASP Top 10 themes (access control, misconfiguration, supply chain, cryptography, injection, insecure design, authentication, integrity, logging, exceptional conditions) and OWASP ASVS-style controls. Use category names, not edition numbers, in reports.

Evidence format for each finding: `path/to/file.ext:LINE` + a snippet of at most 3 lines (secrets masked).

## AU1 Secrets and config hygiene
| ID | Check | Sev |
|---|---|---|
| AU1-01 | No live secret/key/token/password literal in tracked source (API keys, DB URLs with password, JWT secret, private keys, service-account JSON) | BLOCKER |
| AU1-02 | `.env`, `.env.local`, `*.pem`, `*.key`, service-account files are git-ignored AND not already tracked (`git ls-files` shows none). If previously committed: treat as leaked, require rotation | BLOCKER if tracked with real values |
| AU1-03 | `.env.example` exists with placeholders only, and lists every variable the code reads | MINOR |
| AU1-04 | Server-only secrets are never exposed to the browser bundle (e.g. variables with a public prefix such as `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_` containing secret-like names; secrets imported in client components) | BLOCKER |
| AU1-05 | No default/seed admin credentials hard-coded and usable in production (`admin/admin`, `password123`) | BLOCKER |
| AU1-06 | Secrets not logged, not echoed in error responses, not present in docs/README/task.md | MAJOR |
| AU1-07 | JWT/session secret is long, random, loaded from env, and differs between dev and prod; no fallback literal like `process.env.JWT_SECRET \|\| "secret"` | BLOCKER |

## AU2 Authentication and sessions
| ID | Check | Sev |
|---|---|---|
| AU2-01 | Passwords hashed with a slow, salted algorithm (bcrypt, argon2, scrypt, framework default). Never plain, MD5, SHA1/SHA256 alone | BLOCKER if plain/fast hash |
| AU2-02 | Login/registration/reset enforce the password policy in `security.md`; generic error messages (no account enumeration) | MAJOR |
| AU2-03 | Rate limiting / lockout on login, register, reset, OTP, and other credential-like endpoints | MAJOR |
| AU2-04 | Session/JWT: expiry set, signature verified with a fixed algorithm (reject `none`), refresh/rotation or revocation story, logout actually invalidates | MAJOR |
| AU2-05 | Cookies carrying sessions: `HttpOnly`, `Secure` (prod), `SameSite` set; no tokens in `localStorage` unless `security.md` accepts that risk | MAJOR |
| AU2-06 | Password reset tokens: random, single-use, short-lived, stored hashed, not leaked in URLs logged elsewhere | MAJOR |
| AU2-07 | Auth is verified on the **server** for every protected route/action; client-side route guards alone are not security | BLOCKER if only client-side |
| AU2-08 | Email/phone verification and MFA present where `security.md`/PRD require them | MAJOR |

## AU3 Authorization per endpoint (RBAC)
| ID | Check | Sev |
|---|---|---|
| AU3-01 | Build the endpoint table from the contract (`E-xx`, role matrix) and the code. Every protected endpoint has an auth check in code | BLOCKER if sensitive endpoint open |
| AU3-02 | Role check matches the contract's matrix for each `E-xx` (admin-only really admin-only; role read from the verified session/token, never from the request body, query, or a client-set header) | BLOCKER |
| AU3-03 | Default deny: a new route without explicit decoration/middleware is not public by accident (middleware order, matcher patterns, catch-all excluded paths) | MAJOR |
| AU3-04 | Server actions / RPC / GraphQL resolvers / background jobs get the same checks as REST routes | MAJOR |
| AU3-05 | Mass assignment: update endpoints do not accept `role`, `isAdmin`, `balance`, `status`, `ownerId`, `price` straight from the body; use an allow-list | BLOCKER if privilege fields |
| AU3-06 | Admin UI pages are hidden **and** their data endpoints are protected | BLOCKER |
| AU3-07 | `UNPLANNED SURFACE`: routes in code that are absent from the contract or `security.md` | MAJOR |

## AU4 Object ownership (IDOR)
| ID | Check | Sev |
|---|---|---|
| AU4-01 | For every user-owned entity (an `ENT-xx` with an owner column in `database.md`), every read/update/delete by id filters by the session user (or checks role override explicitly) | BLOCKER |
| AU4-02 | The owner id comes from the session, never from the request | BLOCKER |
| AU4-03 | List endpoints return only the caller's rows (or role-appropriate rows), including search, export, and pagination variants | BLOCKER |
| AU4-04 | Nested resources verify the parent relationship (`/orders/:id/items/:itemId` checks the item belongs to the order and the order to the user) | MAJOR |
| AU4-05 | Ids are not the only protection: guessing another uuid/int must return 403/404 | MAJOR |
| AU4-06 | Row-level security (Supabase/Postgres RLS) enabled with policies on every user-data table if that is the chosen approach; "RLS enabled, no policy" and "RLS disabled" are both findings | BLOCKER |
| AU4-07 | Files/attachments are access-controlled by the same ownership rule, not just by an unguessable URL | MAJOR |

## AU5 Input validation, injection, XSS, CSRF
| ID | Check | Sev |
|---|---|---|
| AU5-01 | All external input validated server-side by a schema (type, length, range, enum) at the boundary; client validation is UX only | MAJOR |
| AU5-02 | SQL/NoSQL: parameterized queries/ORM; no string concatenation or template literals into raw SQL; raw query helpers reviewed; NoSQL operators from body not passed directly (`{"$ne": ...}`) | BLOCKER |
| AU5-03 | XSS: no unsanitized `innerHTML`, `dangerouslySetInnerHTML`, `v-html`, `|safe`, `{!! !!}` with user-controlled data; rich text sanitized with a maintained sanitizer | MAJOR (BLOCKER if stored and rendered to other users) |
| AU5-04 | CSRF: cookie-based auth with state-changing requests has CSRF defence (token, SameSite plus origin check, or framework default confirmed) | MAJOR |
| AU5-05 | SSRF / open redirect: server-side fetch of user-supplied URLs is allow-listed; redirects after login validate the target | MAJOR |
| AU5-06 | Command/path injection: no user input into shell commands, `eval`, `new Function`, dynamic `require`/`import`, file paths (path traversal `../`) | BLOCKER |
| AU5-07 | Deserialization/prototype pollution: no unsafe merge of user JSON into config/objects; no `pickle`/`unserialize` on user data | MAJOR |
| AU5-08 | Webhooks verify signatures; payment/escrow callbacks are not trusted from the client | BLOCKER |

## AU6 Transport, headers, CORS, cookies
| ID | Check | Sev |
|---|---|---|
| AU6-01 | HTTPS enforced in production; HSTS set | MINOR (MAJOR for auth/payment apps) |
| AU6-02 | CORS: no `*` with credentials; origins come from an allow-list/env; no reflecting the request `Origin` blindly | MAJOR |
| AU6-03 | Security headers per `security.md`: CSP (at least frame-ancestors/script-src plan), `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options` or CSP equivalent, `Permissions-Policy` | MINOR |
| AU6-04 | Cache-Control `no-store` on authenticated/sensitive responses | MINOR |
| AU6-05 | Trusted-proxy / host header handling configured when behind a proxy | MINOR |

## AU7 File upload and storage
| ID | Check | Sev |
|---|---|---|
| AU7-01 | Type validated by content (magic bytes) plus extension allow-list; size limit enforced server-side | MAJOR |
| AU7-02 | Stored outside the web root or in object storage; filenames regenerated (no user-controlled path); no executable content served from the upload dir | BLOCKER if executable/served |
| AU7-03 | Download/preview endpoints enforce authorization (AU4-07); signed URLs expire | MAJOR |
| AU7-04 | Images re-encoded/stripped of metadata where privacy matters; SVG uploads sanitized or disallowed | MINOR |

## AU8 Data exposure and privacy
| ID | Check | Sev |
|---|---|---|
| AU8-01 | Responses never include password hashes, tokens, internal ids not needed, other users' PII; use DTO/select lists rather than returning whole rows | BLOCKER if hash/secret |
| AU8-02 | Columns marked sensitive in `database.md` are protected as stated (encrypted/masked/excluded from logs and responses) | MAJOR |
| AU8-03 | Pagination limits enforced (no unbounded export of all users) | MINOR |
| AU8-04 | Soft-deleted/disabled records are not returned or usable | MAJOR |
| AU8-05 | Personal-data rules from the PRD/`security.md` (retention, consent, deletion) have an implementation or a recorded decision | MINOR |

## AU9 Errors and logging
| ID | Check | Sev |
|---|---|---|
| AU9-01 | Production errors return a generic message plus a correlation id; no stack traces, SQL, file paths, or env values to the client | MINOR (MAJOR if secrets) |
| AU9-02 | No unhandled-exception path leaves the system in an authorized state ("fail open" in auth/permission code) | MAJOR |
| AU9-03 | Security-relevant events are logged (login failure, permission denied, admin actions, money/escrow state changes) without logging passwords/tokens/PII | MINOR |
| AU9-04 | Admin actions leave an audit trail when `database.md`/`security.md` call for it | MINOR |

## AU10 Dependencies and supply chain
| ID | Check | Sev |
|---|---|---|
| AU10-01 | Lockfile committed; install uses it (`npm ci`, `pip` hashes/`uv.lock`, `composer.lock`) | MINOR |
| AU10-02 | Known-vulnerable versions: run the ecosystem audit command locally (`npm audit --omit=dev`, `pip-audit`, `composer audit`) and attach the summary. If it cannot run here, mark `NOT VALIDATED` and give the command | MAJOR for high/critical |
| AU10-03 | No unexpected/typosquat-looking packages, no postinstall scripts from unknown packages, no packages not listed in `techstack.md` without a recorded reason | MINOR |
| AU10-04 | Third-party scripts/CDN includes pinned, with SRI where practical | MINOR |
| AU10-05 | CI does not echo secrets and does not run untrusted PR code with secrets | MAJOR |

## AU11 Infrastructure and deployment config
| ID | Check | Sev |
|---|---|---|
| AU11-01 | Docker Compose does not publish database/cache/admin ports to all interfaces in production (`5432:5432`, `6379:6379`, `27017:27017`); bind to `127.0.0.1` or keep internal | MAJOR |
| AU11-02 | Containers do not run as root unnecessarily; no secrets baked into images or build args; `.dockerignore` excludes `.env` and `.git` | MINOR |
| AU11-03 | Debug/dev modes off in production (`DEBUG=True`, `NODE_ENV` development behavior, framework debug toolbars, GraphQL introspection/playground, Swagger UI if not meant public) | MAJOR |
| AU11-04 | Default credentials for DB/admin tools (pgAdmin, Adminer, phpMyAdmin, Redis without password) changed or removed | BLOCKER if exposed |
| AU11-05 | Backup/restore story exists in docs if `security.md` promised one | INFO |
| AU11-06 | Port map is documented and conflict-free (record which service owns which port; a port collision once made the agent test the wrong app) | INFO |

## AU12 Mock leftovers and business logic
| ID | Check | Sev |
|---|---|---|
| AU12-01 | UI-first projects: mock handlers, MSW, fake auth, hard-coded users/tokens, `[MOCK]` routes are removed or disabled outside development once the real API replaces them. A mock "login as admin" that reaches production is a BLOCKER | BLOCKER/MAJOR |
| AU12-02 | Test/seed/debug routes (`/api/test`, `/seed`, `/debug`, `/_dev`) absent in production builds | MAJOR |
| AU12-03 | State machines (order, escrow, approval, payment) enforce valid transitions on the server and only for the permitted role; clients cannot set status directly | BLOCKER for money flows |
| AU12-04 | Price/amount/quantity/discount are computed server-side from stored data, never trusted from the client; negative/zero/overflow handled | BLOCKER for money flows |
| AU12-05 | Race conditions on balance, stock, one-time coupons, escrow release: use transactions/locks/unique constraints/idempotency keys | MAJOR |
| AU12-06 | Anti-abuse on public forms and expensive endpoints (rate limit, captcha where specified) | MAJOR |

## Mapping to plan documents (for the coverage tables)
- `S-xx` rules cover AU1, AU2, AU3, AU4, AU5, AU6, AU7, AU8, AU9, AU10. Rules absent from `security.md` but required here become `PROPOSED` S-xx.
- `E-xx` contract rows feed AU3 and AU4.
- `ENT-xx` owner/sensitive columns feed AU4 and AU8.
- `[MOCK]` tasks feed AU12.
