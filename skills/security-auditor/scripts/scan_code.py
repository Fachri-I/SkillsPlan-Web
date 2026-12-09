#!/usr/bin/env python3
"""scan_code.py - mechanical lead finder for security-auditor.

Read-only, stdlib-only, stack-agnostic. Produces LEADS, not verdicts: every
signal must be opened and confirmed by the auditor before it is reported.
Secret values are never printed; only type, file, line and the last 4 chars.

Usage:
    python scan_code.py <project-root> [--json out.json] [--max-hits 40]
                        [--include-tests] [--subdir path ...]
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict

SKIP_DIRS = {
    ".git", "node_modules", ".next", ".nuxt", ".svelte-kit", "dist", "build",
    "out", "coverage", ".turbo", ".cache", "vendor", "venv", ".venv", "env",
    "__pycache__", ".pytest_cache", ".idea", ".vscode", "target", "bin", "obj",
    ".gradle", ".dart_tool", "storybook-static", "public/build",
}
TEXT_EXT = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte", ".astro",
    ".py", ".php", ".rb", ".go", ".java", ".kt", ".cs", ".rs", ".sql",
    ".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".conf", ".env",
    ".html", ".htm", ".md", ".sh", ".dockerfile", ".prisma", ".graphql",
    ".blade.php", ".txt", ".xml", ".properties",
}
MAX_BYTES = 1_000_000
TEST_HINT = re.compile(r"(^|/)(__tests__|tests?|spec|e2e|fixtures?|mocks?|__mocks__|examples?|docs?)(/|$)|\.(test|spec)\.|\.example$|\.sample$|\.template$", re.I)
PLACEHOLDER = re.compile(r"(your[_-]|xxx|changeme|change_me|example|placeholder|<[^>]+>|\$\{|\{\{|process\.env|os\.environ|getenv|env\(|import\.meta|dummy|sample|todo|\*{3,}|replace[_-]?me|insert[_-]|secret_here|\.\.\.)", re.I)

SEV = {"BLOCKER?": 3, "MAJOR?": 2, "MINOR?": 1, "INFO": 0}

# (id, layer, severity-hint, description, regex, flags)
LINE_RULES = [
    # --- secrets (AU1) ---
    ("secret_aws_key", "AU1-01", "BLOCKER?", "AWS access key id", r"\bAKIA[0-9A-Z]{16}\b", 0),
    ("secret_private_key", "AU1-01", "BLOCKER?", "Private key block", r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----", 0),
    ("secret_stripe_live", "AU1-01", "BLOCKER?", "Stripe live secret key", r"\bsk_live_[0-9A-Za-z]{16,}\b", 0),
    ("secret_google_api", "AU1-01", "MAJOR?", "Google API key", r"\bAIza[0-9A-Za-z_\-]{35}\b", 0),
    ("secret_github_token", "AU1-01", "BLOCKER?", "GitHub token", r"\bgh[pousr]_[A-Za-z0-9]{36,}\b", 0),
    ("secret_slack_token", "AU1-01", "BLOCKER?", "Slack token", r"\bxox[baprs]-[0-9A-Za-z\-]{10,}\b", 0),
    ("secret_jwt_literal", "AU1-07", "BLOCKER?", "JWT/session secret with literal fallback",
     r"(?:JWT|SESSION|AUTH|APP|SECRET)[A-Z_]*(?:SECRET|KEY)[A-Za-z_]*\s*(?:\|\||\?\?)\s*['\"][^'\"]{3,}['\"]", 0),
    ("secret_db_url_password", "AU1-01", "BLOCKER?", "DB/URL with embedded password",
     r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|amqp)://[^:/\s'\"]+:[^@/\s'\"]{3,}@", 0),
    ("secret_assignment", "AU1-01", "MAJOR?", "Hard-coded secret-like assignment",
     r"\b(?:secret|passwd|password|pwd|api[_-]?key|access[_-]?key|auth[_-]?token|private[_-]?key|client[_-]?secret)\b['\"]?\s*[:=]\s*['\"]([^'\"\s]{8,})['\"]", re.I),
    ("public_prefix_secret", "AU1-04", "BLOCKER?", "Secret-like name behind a public env prefix (shipped to browser)",
     r"\b(?:NEXT_PUBLIC|VITE|PUBLIC|REACT_APP|NUXT_PUBLIC|EXPO_PUBLIC|GATSBY)_[A-Z0-9_]*(?:SECRET|PRIVATE|PASSWORD|SERVICE_ROLE|TOKEN)[A-Z0-9_]*", 0),
    ("default_admin", "AU1-05", "MAJOR?", "Possible default/seed credential",
     r"(?:admin(?:istrator)?|root)['\"]?\s*[,:=]\s*['\"](?:admin|password|123456|12345678|root|secret)['\"]", re.I),
    # --- injection / XSS / sinks (AU5) ---
    ("sink_innerhtml", "AU5-03", "MAJOR?", "innerHTML / outerHTML / document.write", r"\.(?:innerHTML|outerHTML)\s*=|document\.write\(", 0),
    ("sink_react_html", "AU5-03", "MAJOR?", "dangerouslySetInnerHTML / v-html", r"dangerouslySetInnerHTML|\bv-html\b", 0),
    ("sink_template_unescaped", "AU5-03", "MAJOR?", "Unescaped template output (|safe, mark_safe, {!! !!})", r"\|\s*safe\b|mark_safe\(|\{!!", 0),
    ("sink_eval", "AU5-06", "BLOCKER?", "eval / new Function / exec of dynamic code", r"(?<![\w.])eval\(|new Function\(|\bsetTimeout\(\s*['\"]", 0),
    ("sink_shell", "AU5-06", "BLOCKER?", "Shell execution (check for user input)",
     r"child_process|\bexecSync\(|\bspawnSync\(|shell\s*=\s*True|os\.system\(|subprocess\.(?:call|run|Popen)\(.*shell\s*=\s*True|\bexec\(\s*[`'\"]", 0),
    ("sink_raw_sql_unsafe", "AU5-02", "BLOCKER?", "Raw SQL helper (unsafe variant or interpolation)",
     r"\$queryRawUnsafe|\$executeRawUnsafe|sql\.raw\(|\.whereRaw\(|\.selectRaw\(|\.orderByRaw\(|DB::raw\(|\.extra\(|sequelize\.literal\(", 0),
    ("sink_sql_concat", "AU5-02", "BLOCKER?", "SQL built by concatenation/interpolation",
     r"(?:SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM)\b[^\n;]{0,120}?(?:\$\{|['\"]\s*\+|\+\s*['\"]|%s|\{[a-z_]+\})", re.I),
    ("sink_py_fstring_sql", "AU5-02", "BLOCKER?", "f-string passed to SQL execute",
     r"(?:execute|executemany|raw|text)\(\s*f['\"]", 0),
    ("sink_unsafe_deser", "AU5-07", "MAJOR?", "Unsafe deserialization", r"pickle\.loads?\(|yaml\.load\((?![^)]*SafeLoader)|\bunserialize\(", 0),
    ("sink_mass_assign", "AU3-05", "MAJOR?", "Request body passed straight into create/update (mass assignment)",
     r"(?:create|update|updateMany|insert|set|assign)\(\s*(?:\{\s*data\s*:\s*)?(?:req|request|ctx\.request)\.body\b|\$request->all\(\)|\.\.\.\s*(?:req|request)\.body|\$guarded\s*=\s*\[\s*\]", 0),
    ("sink_nosql_body", "AU5-02", "MAJOR?", "Request body/query used directly as DB filter (NoSQL operator injection)",
     r"\.(?:find|findOne|findOneAndUpdate|deleteOne|updateOne)\(\s*(?:req|request)\.(?:body|query)\b", 0),
    ("sink_path_user_input", "AU5-06", "MAJOR?", "File path built from request input (path traversal)",
     r"(?:sendFile|readFile(?:Sync)?|createReadStream|open|send_file)\(.*(?:req|request)\.(?:params|query|body)", 0),
    ("sink_open_redirect", "AU5-05", "MINOR?", "Redirect to request-controlled target",
     r"redirect\(\s*(?:req|request)\.(?:query|body|params)|redirect\(.*searchParams\.get\(", 0),
    ("sink_ssrf_fetch", "AU5-05", "MINOR?", "Server-side fetch with request-controlled URL",
     r"(?:fetch|axios\.get|axios\.post|requests\.get|requests\.post|http\.get)\(\s*(?:req|request)\.(?:query|body|params)", 0),
    # --- crypto / auth (AU2) ---
    ("crypto_weak_hash", "AU2-01", "MAJOR?", "Weak hash (md5/sha1) - check if used for passwords/tokens",
     r"createHash\(\s*['\"](?:md5|sha1)['\"]|hashlib\.(?:md5|sha1)\(|\bmd5\(|\bsha1\(", re.I),
    ("crypto_weak_random", "AU2-06", "MINOR?", "Math.random/random near token/secret/otp",
     r"(?:token|secret|otp|code|password|session)[^\n]{0,60}(?:Math\.random\(|random\.random\()|(?:Math\.random\(|random\.random\()[^\n]{0,60}(?:token|secret|otp|password|session)", re.I),
    ("jwt_decode_only", "AU2-04", "MAJOR?", "jwt.decode / unverified token read (check it is not used for authorization)", r"jwt\.decode\(|jwt_decode\(|decode\([^)]*verify\s*=\s*False|verify_signature['\"]?\s*:\s*False", 0),
    ("jwt_alg_none", "AU2-04", "BLOCKER?", "JWT algorithm none / signature check off", r"algorithms?\s*[:=]\s*\[?\s*['\"]none['\"]|alg['\"]?\s*:\s*['\"]none", re.I),
    ("tls_verify_off", "AU6-01", "MAJOR?", "TLS verification disabled", r"rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0|verify\s*=\s*False|InsecureSkipVerify\s*:\s*true", 0),
    ("token_in_localstorage", "AU2-05", "MINOR?", "Token stored in localStorage/sessionStorage (check against security.md)",
     r"(?:localStorage|sessionStorage)\.setItem\(\s*['\"][^'\"]*(?:token|jwt|session|auth)[^'\"]*['\"]", re.I),
    ("cookie_flag_off", "AU2-05", "MAJOR?", "Cookie flag explicitly disabled/weak", r"httpOnly\s*:\s*false|secure\s*:\s*false|sameSite\s*:\s*['\"]none['\"]|SESSION_COOKIE_SECURE\s*=\s*False|CSRF_COOKIE_SECURE\s*=\s*False", re.I),
    ("csrf_disabled", "AU5-04", "MAJOR?", "CSRF protection disabled/exempted", r"csrf_exempt|csrf\(\)\.disable|csrf\s*:\s*false|VerifyCsrfToken|WTF_CSRF_ENABLED\s*=\s*False", re.I),
    # --- CORS / headers (AU6) ---
    ("cors_wildcard", "AU6-02", "MAJOR?", "CORS wildcard / permissive config",
     r"origin\s*:\s*(?:['\"]\*['\"]|true)|Access-Control-Allow-Origin['\"]?\s*[:,=]\s*['\"]?\*|allow_origins\s*=\s*\[\s*['\"]\*['\"]|CORS_ALLOW_ALL_ORIGINS\s*=\s*True|CORS_ORIGIN_ALLOW_ALL\s*=\s*True|\bcors\(\s*\)", 0),
    ("cors_credentials", "AU6-02", "INFO", "CORS with credentials (verify origin is an allow-list)", r"credentials\s*:\s*true|allow_credentials\s*=\s*True|Access-Control-Allow-Credentials", 0),
    # --- debug / infra (AU11) ---
    ("debug_on", "AU11-03", "MAJOR?", "Debug mode enabled in code/config",
     r"\bDEBUG\s*=\s*True\b|app\.run\([^)]*debug\s*=\s*True|APP_DEBUG\s*=\s*true|introspection\s*:\s*true|playground\s*:\s*true|FLASK_DEBUG\s*=\s*1", re.I),
    # --- mock leftovers (AU12) ---
    ("mock_leftover", "AU12-01", "MAJOR?", "Mock/fake auth or mock-mode flag (must not reach production)",
     r"USE_MOCK|NEXT_PUBLIC_MOCK|VITE_USE_MOCK|MOCK_API|isMock\b|mockServiceWorker|setupWorker\(|loginAs\w*\(|fakeAuth|FAKE_USER|bypass[_-]?auth", re.I),
    ("debug_route", "AU12-02", "MAJOR?", "Test/seed/debug route path", r"['\"`/](?:api/)?(?:test|debug|_dev|seed|__debug__|phpinfo)(?:['\"`/]|$)", re.I),
    # --- error / logging (AU9, AU1-06) ---
    ("log_sensitive", "AU1-06", "MAJOR?", "Logging a password/token/secret", r"(?:console\.(?:log|info|debug)|logger\.\w+|print|Log::\w+)\([^)]*(?:password|passwd|token|secret|authorization|api[_-]?key)", re.I),
    ("error_leak", "AU9-01", "MINOR?", "Stack/error object returned to client", r"(?:res\.(?:json|send)|return\s+(?:NextResponse\.json|Response\.json|jsonify))\([^)]*(?:err(?:or)?\.stack|\.stack\b)", 0),
]

HANDLER_PATTERNS = [
    re.compile(r"(?:^|/)app/.+/route\.(?:ts|js|tsx|jsx|mjs)$"),
    re.compile(r"(?:^|/)pages/api/.+\.(?:ts|js|tsx|jsx)$"),
    re.compile(r"(?:^|/)(?:routes?|controllers?|api|handlers?|endpoints?|views)/.+\.(?:ts|js|py|php|rb|go)$"),
]
HANDLER_CONTENT = re.compile(
    r"\b(?:router|app|server|api|route)\s*\.\s*(?:get|post|put|patch|delete|all|use)\s*\(|@(?:app|router|bp|blueprint)\.(?:get|post|put|patch|delete|route)\b|"
    r"export\s+(?:async\s+)?function\s+(?:GET|POST|PUT|PATCH|DELETE)\b|export\s+const\s+(?:GET|POST|PUT|PATCH|DELETE)\b|"
    r"Route::(?:get|post|put|patch|delete|resource|apiResource)\(|@(?:Get|Post|Put|Patch|Delete)\(|def\s+(?:get|post|put|patch|delete)\(self|"
    r"export\s+default\s+(?:async\s+)?function\s+handler|\bfunc\s+\w+\(w\s+http\.ResponseWriter", re.I)
AUTH_WORDS = re.compile(
    r"\bauth|session|getServerSession|currentUser|current_user|requireUser|require_user|verifyToken|verify_token|\bjwt|authoriz|\bguard|"
    r"permission|isAdmin|is_admin|\broles?\b|login_required|Authenticated|Depends\(|\bPolicy\b|Gate::|\bcan\(|clerk|supabase\.auth|getUser\(|bearer", re.I)
PUBLIC_NAME = re.compile(r"login|signin|sign-in|register|signup|sign-up|health|status|ping|public|webhook|callback|csrf|robots|sitemap|og\b|auth/", re.I)

STACK_MARKERS = {
    "next": "Next.js", "express": "Express", "fastify": "Fastify", "@nestjs/core": "NestJS", "koa": "Koa", "hono": "Hono",
    "vite": "Vite", "react": "React", "vue": "Vue", "svelte": "Svelte", "nuxt": "Nuxt", "astro": "Astro",
    "prisma": "Prisma", "@prisma/client": "Prisma", "drizzle-orm": "Drizzle", "mongoose": "Mongoose", "sequelize": "Sequelize",
    "typeorm": "TypeORM", "knex": "Knex", "next-auth": "Auth.js/NextAuth", "@auth/core": "Auth.js", "@clerk/nextjs": "Clerk",
    "@supabase/supabase-js": "Supabase", "firebase": "Firebase", "firebase-admin": "Firebase Admin", "jsonwebtoken": "jsonwebtoken",
    "bcrypt": "bcrypt", "bcryptjs": "bcryptjs", "argon2": "argon2", "helmet": "helmet", "express-rate-limit": "express-rate-limit",
    "zod": "zod", "joi": "joi", "msw": "MSW (mock)", "cors": "cors", "csurf": "csurf",
}
PY_MARKERS = ["django", "fastapi", "flask", "sqlalchemy", "djangorestframework", "pydantic", "passlib", "bcrypt", "argon2", "python-jose", "pyjwt"]


def mask(value):
    value = value.strip()
    return "****" + value[-4:] if len(value) >= 8 else "****"


def walk(root, subdirs):
    bases = [os.path.join(root, s) for s in subdirs] if subdirs else [root]
    for base in bases:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                yield os.path.join(dirpath, fn)


def is_text_candidate(path):
    name = os.path.basename(path).lower()
    if name.startswith(".env") or name in ("dockerfile", "makefile") or name.endswith(".dockerfile"):
        return True
    return os.path.splitext(name)[1] in TEXT_EXT or name.endswith(".blade.php")


def read_text(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return fh.read()
    except OSError:
        return None


def git_tracked(root):
    if not os.path.isdir(os.path.join(root, ".git")):
        return None
    try:
        out = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, timeout=20)
        if out.returncode == 0:
            return set(out.stdout.splitlines())
    except Exception:
        pass
    return None


def detect_stack(root):
    found = set()
    pj = os.path.join(root, "package.json")
    if os.path.isfile(pj):
        try:
            data = json.load(open(pj, encoding="utf-8"))
            deps = {}
            deps.update(data.get("dependencies", {}))
            deps.update(data.get("devDependencies", {}))
            for key, label in STACK_MARKERS.items():
                if key in deps:
                    found.add(label)
            scripts = data.get("scripts", {})
        except Exception:
            scripts = {}
    else:
        scripts = {}
    for fn in ("requirements.txt", "pyproject.toml", "Pipfile"):
        p = os.path.join(root, fn)
        if os.path.isfile(p):
            txt = (read_text(p) or "").lower()
            for m in PY_MARKERS:
                if re.search(r"(?<![\w-])" + re.escape(m) + r"(?![\w-])", txt):
                    found.add(m)
    cj = os.path.join(root, "composer.json")
    if os.path.isfile(cj):
        txt = (read_text(cj) or "").lower()
        if "laravel/framework" in txt:
            found.add("Laravel")
        if "laravel/sanctum" in txt:
            found.add("Sanctum")
    return sorted(found), scripts


def lockfiles(root):
    names = ["package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock", "poetry.lock", "uv.lock", "Pipfile.lock", "composer.lock", "go.sum", "Gemfile.lock"]
    return [n for n in names if os.path.isfile(os.path.join(root, n))]


def main():
    ap = argparse.ArgumentParser(description="Read-only security lead finder")
    ap.add_argument("root")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--max-hits", type=int, default=40, help="max printed hits per signal")
    ap.add_argument("--include-tests", action="store_true", help="also scan tests/examples/docs paths at full severity")
    ap.add_argument("--subdir", action="append", default=[], help="limit scan to a subfolder (repeatable) for incremental audits")
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    rules = [(rid, layer, sev, desc, re.compile(rx, fl)) for rid, layer, sev, desc, rx, fl in LINE_RULES]
    hits = defaultdict(list)
    handler_files, handler_noauth, server_action_noauth = [], [], []
    env_files, compose_files, dockerfiles, gitignore_text = [], [], [], ""
    ports = defaultdict(list)
    files_scanned = 0

    gi = os.path.join(root, ".gitignore")
    if os.path.isfile(gi):
        gitignore_text = read_text(gi) or ""
    tracked = git_tracked(root)

    for path in walk(root, args.subdir):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        base = os.path.basename(path)
        low = base.lower()

        if low.startswith(".env") and not re.search(r"\.(example|sample|template|dist)$", low):
            env_files.append(rel)
        if re.match(r"(docker-)?compose.*\.ya?ml$", low):
            compose_files.append(rel)
        if low == "dockerfile" or low.endswith(".dockerfile"):
            dockerfiles.append(rel)

        if not is_text_candidate(path):
            continue
        text = read_text(path)
        if text is None:
            continue
        files_scanned += 1
        lower_priority = bool(TEST_HINT.search(rel)) and not args.include_tests
        is_env_example = bool(re.search(r"\.(example|sample|template|dist)$", low))

        # line rules
        for lineno, line in enumerate(text.splitlines(), 1):
            if len(line) > 600:
                continue
            for rid, layer, sev, desc, rx in rules:
                m = rx.search(line)
                if not m:
                    continue
                snippet = line.strip()
                if rid in ("secret_assignment", "secret_db_url_password", "secret_jwt_literal", "default_admin") or rid.startswith("secret_"):
                    val = m.group(1) if rid == "secret_assignment" and m.groups() else m.group(0)
                    if rid == "secret_jwt_literal":
                        lit = re.search(r"""['"]([^'"]+)['"]\s*$""", m.group(0))
                        val = lit.group(1) if lit else val
                        placeholder_hit = bool(PLACEHOLDER.search(val))
                    else:
                        placeholder_hit = bool(PLACEHOLDER.search(line) or PLACEHOLDER.search(val))
                    if placeholder_hit or is_env_example:
                        continue
                    val = val.rstrip("@")
                    snippet = f"[{rid}] value masked {mask(val)}"
                if rid == "secret_assignment" and low.endswith((".md", ".txt")):
                    continue
                eff_sev = sev
                note = ""
                if lower_priority:
                    note = "test/example/docs path"
                    eff_sev = "INFO" if sev != "BLOCKER?" else "MINOR?"
                hits[rid].append({
                    "file": rel, "line": lineno, "layer": layer, "severity_hint": eff_sev,
                    "description": desc, "snippet": snippet[:160], "note": note,
                })

        # handler / auth heuristic
        if not lower_priority and rel.endswith((".ts", ".js", ".tsx", ".jsx", ".mjs", ".py", ".php", ".rb", ".go")):
            looks_handler = any(p.search(rel) for p in HANDLER_PATTERNS) or rel.endswith(("routes.php", "web.php", "api.php"))
            if looks_handler and HANDLER_CONTENT.search(text):
                handler_files.append(rel)
                if not AUTH_WORDS.search(text):
                    handler_noauth.append({"file": rel, "public_looking": bool(PUBLIC_NAME.search(rel))})
            if re.search(r"""^\s*['"]use server['"]""", text, re.M):
                if not AUTH_WORDS.search(text):
                    server_action_noauth.append(rel)

        # port hints in scripts / dotenv-like / compose
        if low.startswith("docker-compose") or low.startswith("compose"):
            for m in re.finditer(r"""['"]?(?:(\d{1,3}(?:\.\d{1,3}){3}):)?(\d{2,5}):(\d{2,5})['"]?""", text):
                host_ip, host_port = m.group(1), m.group(2)
                ports[host_port].append(f"{rel} -> container {m.group(3)}" + (f" (bind {host_ip})" if host_ip else " (all interfaces)"))
        if low == "package.json":
            for m in re.finditer(r"(?:--port|-p)\s+(\d{2,5})|PORT=(\d{2,5})", text):
                ports[m.group(1) or m.group(2)].append(f"{rel} dev/start script")

    # compose / docker specific checks
    infra = []
    risky_ports = {"5432": "PostgreSQL", "3306": "MySQL/MariaDB", "6379": "Redis", "27017": "MongoDB", "9200": "Elasticsearch", "5672": "RabbitMQ", "11211": "Memcached", "8080": "admin/other (check)", "5050": "pgAdmin", "8081": "mongo-express/adminer (check)"}
    for cf in compose_files:
        txt = read_text(os.path.join(root, cf)) or ""
        for lineno, line in enumerate(txt.splitlines(), 1):
            m = re.search(r"""-\s*['"]?(?:(127\.0\.0\.1|localhost):)?(\d{2,5}):(\d{2,5})['"]?\s*$""", line)
            if m and not m.group(1) and m.group(2) in risky_ports:
                infra.append({"file": cf, "line": lineno, "layer": "AU11-01", "severity_hint": "MAJOR?",
                              "description": f"{risky_ports[m.group(2)]} port published on all interfaces", "snippet": line.strip()[:120]})
            if re.search(r"(?:POSTGRES|MYSQL|MARIADB|MONGO_INITDB_ROOT|REDIS)[A-Z_]*PASSWORD\s*[:=]\s*['\"]?(?:postgres|password|root|admin|123456|secret|mysql)['\"]?\s*$", line, re.I):
                infra.append({"file": cf, "line": lineno, "layer": "AU11-04", "severity_hint": "MAJOR?",
                              "description": "Default-looking DB password in compose", "snippet": "[value masked]"})
            if re.search(r"privileged\s*:\s*true|network_mode\s*:\s*['\"]?host", line):
                infra.append({"file": cf, "line": lineno, "layer": "AU11-02", "severity_hint": "MINOR?",
                              "description": "Privileged container or host network", "snippet": line.strip()[:120]})
    for df in dockerfiles:
        txt = read_text(os.path.join(root, df)) or ""
        if not re.search(r"^\s*USER\s+(?!root)", txt, re.M):
            infra.append({"file": df, "line": 0, "layer": "AU11-02", "severity_hint": "MINOR?", "description": "No non-root USER in Dockerfile", "snippet": ""})
        for lineno, line in enumerate(txt.splitlines(), 1):
            if re.match(r"\s*(?:ARG|ENV)\s+\w*(?:SECRET|PASSWORD|TOKEN|KEY)\w*\s*=\s*\S+", line, re.I) and not PLACEHOLDER.search(line):
                infra.append({"file": df, "line": lineno, "layer": "AU1-01", "severity_hint": "MAJOR?", "description": "Secret-like ARG/ENV value in Dockerfile", "snippet": "[value masked]"})
    if (compose_files or dockerfiles) and not os.path.isfile(os.path.join(root, ".dockerignore")):
        infra.append({"file": ".dockerignore", "line": 0, "layer": "AU11-02", "severity_hint": "MINOR?", "description": ".dockerignore missing (build context may include .env/.git)", "snippet": ""})

    # env file hygiene
    env_report = []
    ignored = bool(re.search(r"^\s*\.env(\*|\.\*|\.local)?\s*$|^\s*\.env\*", gitignore_text, re.M))
    for ef in env_files:
        is_tracked = (ef in tracked) if tracked is not None else None
        env_report.append({"file": ef, "gitignored_pattern_present": ignored, "tracked_by_git": is_tracked,
                           "severity_hint": "BLOCKER?" if is_tracked else ("MAJOR?" if not ignored else "INFO")})
    has_env_example = any(os.path.isfile(os.path.join(root, n)) for n in (".env.example", ".env.sample", ".env.template", ".env.dist"))
    tracked_secretfiles = []
    if tracked:
        for t in tracked:
            if re.search(r"(^|/)(\.env(\.[\w-]+)?|.*\.pem|.*\.key|.*\.p12|.*\.pfx|id_rsa|.*service[-_]?account.*\.json|.*credentials.*\.json)$", t, re.I) and not re.search(r"\.(example|sample|template|dist)$", t, re.I):
                tracked_secretfiles.append(t)

    stack, scripts = detect_stack(root)
    port_conflicts = {p: v for p, v in ports.items() if len(v) > 1}

    result = {
        "root": root,
        "files_scanned": files_scanned,
        "stack_detected": stack,
        "lockfiles": lockfiles(root),
        "git_repo": tracked is not None,
        "gitignore_has_env_rule": ignored,
        "env_example_present": has_env_example,
        "env_files": env_report,
        "tracked_secret_like_files": sorted(tracked_secretfiles),
        "handler_files_count": len(handler_files),
        "handlers_without_auth_reference": handler_noauth,
        "server_actions_without_auth_reference": server_action_noauth,
        "line_hits": {k: v for k, v in hits.items()},
        "infra": infra,
        "port_map": {p: v for p, v in sorted(ports.items(), key=lambda kv: int(kv[0]))},
        "port_conflicts": port_conflicts,
        "note": "Leads only. Open each file and confirm before reporting. Secret values are masked.",
    }

    # console summary
    print(f"== security-auditor scan: {root}")
    print(f"files scanned: {files_scanned} | stack: {', '.join(stack) or 'unknown'} | lockfiles: {', '.join(result['lockfiles']) or 'NONE'}")
    print(f"git repo: {'yes' if tracked is not None else 'no/unknown'} | .gitignore env rule: {'yes' if ignored else 'NO'} | .env.example: {'yes' if has_env_example else 'NO'}")
    for e in env_report:
        print(f"  [env] {e['file']} tracked={e['tracked_by_git']} -> {e['severity_hint']}")
    for t in sorted(tracked_secretfiles):
        print(f"  [tracked secret-like file] {t} -> BLOCKER? (rotate if real)")
    order = sorted(hits.items(), key=lambda kv: (-max(SEV.get(h["severity_hint"], 0) for h in kv[1]), kv[0]))
    for rid, lst in order:
        first = lst[0]
        top = max(lst, key=lambda h: SEV.get(h["severity_hint"], 0))["severity_hint"]
        print(f"\n[{rid}] {first['layer']} {top} - {first['description']} ({len(lst)} hit{'s' if len(lst) != 1 else ''})")
        for h in sorted(lst, key=lambda h: -SEV.get(h["severity_hint"], 0))[: args.max_hits]:
            extra = f"  <{h['note']}>" if h["note"] else ""
            print(f"  {h['file']}:{h['line']}  {h['snippet']}{extra}")
        if len(lst) > args.max_hits:
            print(f"  ... {len(lst) - args.max_hits} more (see --json)")
    if handler_files:
        print(f"\n[auth-heuristic] {len(handler_files)} handler/route files; {len(handler_noauth)} without any auth-related word (AU3-01 leads):")
        for h in handler_noauth[: args.max_hits]:
            print(f"  {h['file']}" + ("   (public-looking name)" if h["public_looking"] else ""))
    if server_action_noauth:
        print(f"\n[server-actions] files with 'use server' and no auth-related word (AU3-04 leads):")
        for f in server_action_noauth[: args.max_hits]:
            print(f"  {f}")
    if infra:
        print("\n[infra]")
        for i in infra:
            print(f"  {i['file']}:{i['line']}  {i['layer']} {i['severity_hint']} - {i['description']}  {i['snippet']}")
    if ports:
        print("\n[port map] host port -> sources")
        for p, v in sorted(ports.items(), key=lambda kv: int(kv[0])):
            flag = "  <-- CONFLICT?" if len(v) > 1 else ""
            print(f"  {p}: {'; '.join(v)}{flag}")
    if not result["lockfiles"]:
        print("\n[AU10-01] no lockfile found")
    print("\nReminder: these are leads. Confirm each in the file before reporting.")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, ensure_ascii=False)
        print(f"json written: {args.json_out}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
