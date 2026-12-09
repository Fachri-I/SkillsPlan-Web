# Stack notes (what to look for, by stack)

Read only the sections that match `techstack.md`. These are review hints, not a replacement for judgment. If the project's stack is not listed, apply `audit-catalog.md` generically and say which hints you had to improvise.

## Contents
1. Next.js (App Router / Pages Router)
2. Node.js with Express / Fastify / NestJS
3. Laravel (PHP)
4. Django / FastAPI / Flask (Python)
5. Supabase / Firebase / BaaS
6. ORMs and query builders (Prisma, Drizzle, Sequelize, TypeORM, Mongoose, Eloquent, Django ORM, SQLAlchemy)
7. Auth libraries (Auth.js/NextAuth, Lucia, Clerk, Passport, Sanctum, JWT by hand)
8. Docker and deployment files
9. Vite / React / Vue SPA frontends

## 1. Next.js
- **Route handlers** (`app/**/route.ts`) and **Pages API** (`pages/api/**`): each handler must verify the session itself. Do not rely on `middleware.ts` alone; middleware has had bypass bugs and matcher patterns are easy to get wrong. Check that the framework version is patched for known middleware-bypass issues (look it up at audit time: the version and advisories change).
- **Server Actions** (`"use server"`) are public POST endpoints. Each one needs auth, authorization, and input validation, exactly like a REST route. Inline actions inside client-importable files deserve extra attention.
- **Data fetching in server components**: auth and ownership checks must live in the data-access layer (the function that queries), so every page using it is covered.
- **Public env prefix**: any variable starting `NEXT_PUBLIC_` is shipped to the browser. Flag secret-like names (`SECRET`, `KEY`, `TOKEN`, `PASSWORD`, `SERVICE_ROLE`).
- `"use client"` files must not import server-only modules or secrets. Look for `server-only` usage on sensitive modules.
- `dangerouslySetInnerHTML` with non-constant input; `next/image` remote patterns that are too wide (`**`); open redirects via `redirect(searchParams.next)`.
- `next.config.*`: `headers()` for security headers; `poweredByHeader`; source maps in production (`productionBrowserSourceMaps`).
- Cookies set via `cookies().set` must pass `httpOnly`, `secure`, `sameSite`, and a maxAge.

## 2. Node.js (Express / Fastify / NestJS)
- Express: `helmet()` present; `cors()` configured with an origin allow-list (not `*` with `credentials: true`); body size limits (`express.json({limit})`); `app.disable('x-powered-by')`; `trust proxy` set when behind a proxy; rate limiter (`express-rate-limit` or equivalent) on auth routes; a final error handler that hides stack traces in production.
- Router-level auth: check the order of `app.use(authMiddleware)` relative to route definitions. Routes registered **before** the middleware are public.
- Validation: zod/joi/ajv/class-validator at the boundary; NestJS `ValidationPipe` with `whitelist: true` and `forbidNonWhitelisted: true`; Fastify route schemas.
- JWT: `jwt.verify(token, secret, { algorithms: ['HS256'] })` (or the chosen algorithm); never `jwt.decode` for authorization; expiry set; secret from env without fallback.
- NestJS: `@UseGuards` applied globally or on every controller; `@Public()` decorators audited; `@Roles()` matched to the contract.
- `child_process.exec` with user input, `eval`, `new Function`, `fs` with user-controlled paths, `res.sendFile(userPath)`.
- `req.body` spread into DB updates (mass assignment).

## 3. Laravel
- `APP_DEBUG=false` and `APP_ENV=production` in deployed config; `APP_KEY` set and not committed.
- Mass assignment: models define `$fillable` (preferred) and never `$guarded = []` for user-writable models; privileged fields (`role`, `is_admin`, `balance`) not fillable from request.
- Authorization: `Gate`/`Policy` used in controllers (`$this->authorize`), or route middleware (`can:`); `Route::resource` groups wrapped in `auth` (and `verified`) middleware; Sanctum/Passport guards correct for API routes.
- Blade `{!! !!}` with user data; `DB::raw`, `whereRaw`, `orderByRaw` with interpolated input.
- CSRF middleware not disabled for web routes; `VerifyCsrfToken::$except` reviewed.
- File uploads: `Storage` disk visibility private for user documents; `store` with generated names; validation rules `mimes`/`max`.
- Throttle middleware on login/reset (`throttle:`).

## 4. Django / FastAPI / Flask
- Django: `DEBUG=False`, `ALLOWED_HOSTS` set, `SECRET_KEY` from env, `SECURE_*` and cookie settings (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`), `csrf_exempt` usage, `mark_safe`/`|safe` with user data, `.raw()`/`extra()`/`cursor.execute` with f-strings, DRF `permission_classes` (default is often `AllowAny` unless configured: check `DEFAULT_PERMISSION_CLASSES`), serializers with `fields = '__all__'` leaking columns.
- FastAPI: auth via `Depends(...)` on every protected route (or router-level dependencies); `response_model` set so password hashes/internal fields are not returned; CORS middleware origins; pydantic models forbid extra fields for write endpoints; `--reload`/debug off in prod; docs (`/docs`, `/openapi.json`) exposure decision.
- Flask: `debug=True` in `app.run`, `SECRET_KEY` literal, `render_template_string` with user input, `send_file` with user paths, Flask-Login `@login_required` coverage.
- Any: `pickle.loads`, `yaml.load` without SafeLoader, `subprocess(..., shell=True)` with input, `requests` to user-supplied URLs.

## 5. Supabase / Firebase / BaaS
- **Supabase**: RLS enabled on every table in exposed schemas, with policies for select/insert/update/delete that use `auth.uid()`; "RLS off" and "RLS on, no policy" are both findings. `service_role` key only on the server, never in client code or `NEXT_PUBLIC_*`; the anon key being public is expected. Storage buckets: public vs private decided deliberately, with policies. Database functions marked `SECURITY DEFINER` reviewed; views bypassing RLS reviewed.
- **Firebase**: Firestore/Storage rules not `allow read, write: if true`; rules check `request.auth.uid` against the document owner; admin SDK credentials server-side only.
- Client-side calls that perform privileged writes must be backed by policies; a hidden button is not authorization.

## 6. ORMs and query builders
- Prisma: `$queryRawUnsafe`/`$executeRawUnsafe` with interpolation; `findUnique({ where: { id } })` on user-owned models without an owner filter (use `findFirst({ where: { id, userId } })` or a compound unique); `select`/`omit` to exclude password hashes; `update({ data: req.body })` mass assignment.
- Drizzle/Knex/Kysely: `sql.raw`, string-built `where`; same ownership filter rule.
- Sequelize/TypeORM: `sequelize.literal`, `query()` with template strings; `QueryBuilder.where(\`... ${x}\`)`.
- Mongoose/MongoDB: operators passed from `req.body`/`req.query` (`{ email: req.body.email }` where `email` could be `{ "$ne": null }`); use schema validation or `sanitizeFilter`; `$where` and `mapReduce` with user input.
- Eloquent: `whereRaw`, `selectRaw` with interpolation; `Model::create($request->all())`.
- Django ORM: `extra()`, `raw()`; SQLAlchemy: `text(f"...")`.
- Transactions and unique constraints for money, stock, and one-time tokens (AU12-05).

## 7. Auth libraries
- **Auth.js/NextAuth**: `AUTH_SECRET`/`NEXTAUTH_SECRET` set from env; `callbacks.session/jwt` copy role from the server-side user record, not from client input; `trustHost` understood; credentials provider has its own rate limiting and hashing (the library does not provide it).
- **Clerk/Supabase Auth/Firebase Auth**: tokens verified on the server for each request; role/claims from the verified token or DB; webhooks signature-verified.
- **Passport/Sanctum/custom JWT**: see sections 2 and 3; custom implementations of password reset, email verification and session revocation are the usual weak spots.
- Password hashing in the project: grep for `bcrypt`, `argon2`, `scrypt`, `pbkdf2`, `password_hash`, `make_password`; absence plus a password column is a BLOCKER.

## 8. Docker and deployment files
- `docker-compose*.yml`: published DB/cache ports; default passwords (`POSTGRES_PASSWORD: postgres`); `env_file` pointing to a tracked `.env`; volumes mounting the whole repo with secrets; `privileged: true`; `network_mode: host`.
- `Dockerfile`: `ARG`/`ENV` with secrets; `COPY . .` without `.dockerignore`; running as root; `latest` tags.
- CI (`.github/workflows`): `pull_request_target` with checkout of PR code and secrets; secrets echoed; third-party actions not pinned to a commit or version.
- Record the port map (service → host port). Two services on the same host port, or a Docker container holding a port the dev server also wants, silently routes tests to the wrong app.

## 9. Vite / React / Vue SPA frontends
- Everything in the bundle is public: any `VITE_*`/`PUBLIC_*` value, any key in client code. Only publishable keys belong there.
- Route guards in the router are UX only; the API must enforce authorization.
- `localStorage` tokens are readable by any XSS; check against what `security.md` decided.
- `v-html`, `innerHTML`, `dangerouslySetInnerHTML`, `document.write`, `eval`; user-controlled `href`/`src` (`javascript:` URLs).
- Source maps published to production; third-party scripts without version pinning.
