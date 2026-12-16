#!/usr/bin/env python3
"""scan_artifacts.py - deterministic first pass for the plan-validator skill.

Walks a project folder, finds the planning artifacts produced by the
claude-skills-website chain (PRD, techstack, database.md, API_CONTRACT,
DESIGN_PLAN/UIUX/FRONTEND/BACKEND, security, AGENTS, task, DESIGN.md, mockups,
Stitch design HTML ...) and emits SIGNALS: mechanical leads such as dangling
IDs, missing paths, hex/CSS-variable drift, task-graph cycles.

Signals are LEADS, not verdicts. The validator must open the cited file and
confirm each one before reporting it as a finding.

Usage:
    python scan_artifacts.py [ROOT] [--json OUT.json] [--max 250]
Standard library only. Always exits 0 (a scan is not a test run).
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", "__pycache__", ".venv",
             "venv", "coverage", "playwright-report", "test-results", ".turbo", ".cache"}

ROLE_PATTERNS = [
    ("prd", r"^PRD_.+\.md$"),
    ("techstack", r"^techstack\.md$"),
    ("design_direction", r"^design-direction\.md$"),
    ("design_md", r"^DESIGN\.md$"),
    ("database", r"^database\.md$"),
    ("api_contract", r"^API_CONTRACT_.+\.md$"),
    ("design_plan", r"^DESIGN_PLAN_.+\.md$"),
    ("uiux", r"^UIUX_.+\.md$"),
    ("frontend", r"^FRONTEND_.+\.md$"),
    ("backend", r"^BACKEND_.+\.md$"),
    ("security", r"^security\.md$"),
    ("agents", r"^AGENTS\.md$"),
    ("task", r"^task\.md$"),
    ("test_plan", r"^TEST-PLAN\.md$"),
    ("stitch_audit", r"^01-design-audit\.md$"),
    ("stitch_consistency", r"^00-konsistensi-aset-style\.md$"),
    ("stitch_prompt", r"^02-stitch-prompt.*\.md$"),
    ("restore_point", r"^RESTORE_POINT\.md$"),
]
REQUIRED_ROLES = ["prd", "techstack"]

ID_RE = re.compile(r"\b(ENT|F|P|E|S|T)-(\d{1,3})\b")
DEFINERS = {"F": ["design_plan", "prd"], "P": ["design_plan"], "E": ["api_contract"],
            "S": ["security"], "T": ["task"], "ENT": ["database"]}
CONSUMERS = {"F": ["database", "api_contract", "uiux", "task"],
             "P": ["uiux", "frontend", "task"],
             "E": ["frontend", "backend", "task"],
             "S": ["api_contract", "backend", "task"],
             "ENT": [], "T": []}

MARKERS = {
    "unresolved": re.compile(r"\[(PERLU KONFIRMASI|NEEDS CONFIRMATION|TO CONFIRM)\]|TANPA SUMBER"),
    "placeholder": re.compile(r"\bTODO\b|\bTBD\b|lorem ipsum|<project>|<nama-proyek>|\{\{[^}]+\}\}", re.I),
}
STATUS_TOKENS = re.compile(r"\b(DRAFT|DISETUJUI|TERKUNCI|APPROVED|LOCKED)\b")
RANK = {"DRAFT": 0, "DISETUJUI": 1, "APPROVED": 1, "TERKUNCI": 2, "LOCKED": 2}
PATH_RE = re.compile(r"`([^`\s]+\.(?:html|md|css))`")
PATH_ROLES = ["agents", "task", "design_plan", "frontend", "backend", "uiux", "test_plan"]
GENERATED_LATER = {"test-report.md", "restore_point.md", "readme.md", "changelog.md", "run-e2e.md",
                   "run-env.md"}
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b")
VAR_DEF = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:")
VAR_USE = re.compile(r"var\(\s*(--[a-zA-Z0-9_-]+)")
MOTION_LIBS = ["framer-motion", "gsap", "lenis", "lottie", "lottie-web", "anime.js", "animejs",
               "react-spring", "aos", "barba", "locomotive-scroll", "auto-animate"]
SENSITIVE_KEYS = re.compile(r'"(password|password_hash|passwordHash|token_hash|secret|refresh_token|api_key|otp)"', re.I)
OK_REMOTE_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")

signals = []


def sig(cat, sev, where, detail):
    signals.append({"id": "S%03d" % (len(signals) + 1), "category": cat, "severity_hint": sev,
                    "where": where, "detail": detail})


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def ids_in(text):
    out = defaultdict(set)
    for m in ID_RE.finditer(text):
        out[m.group(1)].add("%s-%s" % (m.group(1), m.group(2).zfill(2)))
    return out


def classify(rel):
    parts = [p.lower() for p in rel.split("/")]
    name = parts[-1]
    if name.endswith(".html"):
        if "mockups" in parts:
            return "mockup_html"
        if any("stitch" in p for p in parts):
            return "design_source_html"
    if name.endswith(".css") and "mockups" in parts:
        return "mockup_css"
    for role, pat in ROLE_PATTERNS:
        if re.match(pat, rel.split("/")[-1], re.I):
            return role
    return None


def find_status(text):
    for i, line in enumerate(text.splitlines()[:80], 1):
        if re.search(r"status", line, re.I):
            toks = set(STATUS_TOKENS.findall(line))
            if len(toks) == 1:
                return toks.pop(), i
            if len(toks) > 1:
                return "AMBIGUOUS", i
    return None, None


def find_version(text):
    m = re.search(r"(?i)(?:versi|version)[^\n]{0,20}?(v?\d+\.\d+(?:\.\d+)?)", "\n".join(text.splitlines()[:80]))
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--max", type=int, default=250)
    a = ap.parse_args()
    root = os.path.abspath(a.root)

    all_files = []
    files = defaultdict(list)  # role -> [rel]
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), root).replace(os.sep, "/")
            all_files.append(rel)
            role = classify(rel)
            if role:
                files[role].append(rel)

    text = {r: [(p, read(os.path.join(root, p))) for p in ps] for r, ps in files.items()}
    union = lambda r: "\n".join(t for _, t in text.get(r, []))

    # ---- missing roles
    for r in REQUIRED_ROLES:
        if r not in files:
            sig("missing_input", "MAJOR", r, "required artifact not found under %s" % root)
    for r in ["database", "api_contract", "design_plan", "uiux", "frontend", "backend",
              "security", "agents", "task", "design_md"]:
        if r not in files:
            sig("missing_input", "INFO", r, "artifact not found; its layer may be NOT VALIDATED")

    # ---- delta / addendum documents sitting beside canonical ones
    delta_re = re.compile(r"(?i)(delta|perubahan|addendum|revisi|amendment)")
    skip_names = {"changelog.md"}
    for rel in all_files:
        base = rel.split("/")[-1]
        if base.lower().endswith(".md") and base.lower() not in skip_names and not classify(rel):
            if delta_re.search(base):
                sig("delta_document", "MAJOR", rel,
                    "possible delta document beside canonical documents; confirm whether it conflicts with, or should be folded into, the canonical one")

    # ---- markers, status, version per file
    statuses = {}
    for r, lst in text.items():
        if r in ("restore_point",):
            continue
        for p, t in lst:
            for name, rx in MARKERS.items():
                hits = [(i, ln.strip()[:100]) for i, ln in enumerate(t.splitlines(), 1) if rx.search(ln)]
                if hits:
                    sev = "MAJOR" if name == "unresolved" else "MINOR"
                    ex = "; ".join("L%d: %s" % h for h in hits[:4])
                    sig(name, sev, p, "%d occurrence(s). %s" % (len(hits), ex))
            if r in ("database", "api_contract", "design_plan", "prd", "techstack", "security"):
                st, ln = find_status(t)
                ver = find_version(t)
                statuses[r] = st
                if st is None:
                    sig("status_missing", "MINOR", p, "no DRAFT/DISETUJUI/TERKUNCI status found in header")
                elif st == "AMBIGUOUS":
                    sig("status_ambiguous", "MINOR", p, "status line lists several states (L%s)" % ln)
                if r in ("database", "api_contract") and ver is None:
                    sig("version_missing", "MINOR", p, "no schema/contract version found in header")
    if statuses.get("api_contract") in RANK and statuses.get("database") in RANK:
        if RANK[statuses["api_contract"]] > RANK[statuses["database"]]:
            sig("status_order", "MAJOR", "api_contract vs database",
                "API contract is %s but database.md is only %s (contract must not outrank its schema)"
                % (statuses["api_contract"], statuses["database"]))

    # ---- ID coverage
    per_role_ids = {r: defaultdict(set) for r in files}
    for r in files:
        for k, v in ids_in(union(r)).items():
            per_role_ids[r][k] |= v
    defined = {}
    for pre, roles in DEFINERS.items():
        for r in roles:
            if r in per_role_ids and per_role_ids[r].get(pre):
                defined[pre] = (r, per_role_ids[r][pre])
                break
    for pre, (drole, dset) in defined.items():
        for r in per_role_ids:
            if r == drole or r in ("restore_point", "prd") and pre != "F":
                continue
            extra = per_role_ids[r].get(pre, set()) - dset
            if extra:
                sig("dangling_id", "MAJOR", r,
                    "%s IDs referenced but not defined in %s: %s" % (pre, drole, ", ".join(sorted(extra)[:20])))
        for cr in CONSUMERS.get(pre, []):
            if cr in files:
                miss = sorted(dset - per_role_ids[cr].get(pre, set()))
                if miss:
                    sev = "MAJOR" if (pre == "F" and cr in ("api_contract", "database", "task")) else "MINOR"
                    sig("id_not_consumed", sev, cr,
                        "%d %s ID(s) defined in %s never appear here: %s" % (len(miss), pre, drole, ", ".join(miss[:20])))

    # ---- path references
    index = set(all_files)
    for r in PATH_ROLES:
        for p, t in text.get(r, []):
            seen = set()
            for m in PATH_RE.finditer(t):
                ref = m.group(1).lstrip("./")
                if ref in seen or any(c in ref for c in "<>*{}$") or ref.startswith("http"):
                    continue
                seen.add(ref)
                if os.path.basename(ref).lower() in GENERATED_LATER:
                    continue
                here = os.path.join(root, os.path.dirname(p), ref)
                if os.path.exists(os.path.join(root, ref)) or os.path.exists(here):
                    continue
                if any(f.endswith("/" + ref) or f == ref for f in index):
                    sig("path_elsewhere", "MINOR", p, "`%s` exists but not at the referenced location (moved folder?)" % ref)
                else:
                    sev = "MAJOR" if r in ("agents", "task", "design_plan") else "MINOR"
                    sig("path_missing", sev, p, "`%s` referenced but no such file in project" % ref)

    # ---- hex / css var drift
    hexes = lambda t: {h.lower() for h in HEX_RE.findall(t)}
    h_design = hexes(union("design_md"))
    h_uiux = hexes(union("uiux"))
    h_css = hexes(union("mockup_css"))
    h_mock = hexes(union("mockup_html"))
    h_front = hexes(union("frontend"))
    base_name, base = ("DESIGN.md", h_design) if h_design else (("UIUX", h_uiux) if h_uiux else (None, set()))
    if base:
        for name, hs in (("UIUX", h_uiux), ("mockups/styles.css", h_css), ("mockup html (inline)", h_mock),
                         ("FRONTEND", h_front)):
            if name == base_name:
                continue
            extra = sorted(hs - base)
            if extra:
                sig("hex_drift", "MINOR", name, "%d hex value(s) not in %s: %s" % (len(extra), base_name, ", ".join(extra[:15])))
        hs_src = hexes(union("design_source_html"))
        extra = sorted(hs_src - base)
        if extra and h_design:
            sig("hex_drift", "INFO", "design source html", "%d hex value(s) not in DESIGN.md: %s" % (len(extra), ", ".join(extra[:15])))
    defs = lambda t: set(VAR_DEF.findall(t))
    d_css, d_uiux, d_front = defs(union("mockup_css")), defs(union("uiux")), defs(union("frontend"))
    if d_css and d_uiux:
        for a_, b_, na, nb in ((d_uiux, d_css, "UIUX", "mockups/styles.css"), (d_css, d_uiux, "mockups/styles.css", "UIUX")):
            diff = sorted(a_ - b_)
            if diff:
                sig("css_var_drift", "MINOR", na, "CSS variable(s) defined here but not in %s: %s" % (nb, ", ".join(diff[:15])))
    if d_front and d_uiux:
        diff = sorted(d_uiux ^ d_front)
        if diff:
            sig("css_var_drift", "MINOR", "FRONTEND vs UIUX", "token names differ: %s" % ", ".join(diff[:15]))
    inline_defs = set(d_css)
    for p, t in text.get("mockup_html", []):
        inline_defs |= defs(t)
    used = set(VAR_USE.findall(union("mockup_css") + union("mockup_html")))
    if inline_defs:
        broken = sorted(used - inline_defs)
        if broken:
            sig("css_var_undefined", "MAJOR", "mockups", "var() used but never defined: %s" % ", ".join(broken[:15]))

    # ---- motion libs vs techstack
    if "techstack" in files:
        ts = union("techstack").lower()
        for r in ("uiux", "frontend", "design_plan"):
            t = union(r).lower()
            for lib in MOTION_LIBS:
                rx = re.compile(r"(?<![\w-])" + re.escape(lib) + r"(?![\w-])")
                if rx.search(t) and not rx.search(ts):
                    sig("motion_lib_not_in_techstack", "MAJOR", r, "`%s` used but not listed in techstack.md" % lib)

    # ---- mockups
    mock_p = set()
    anim = False
    reduced = "prefers-reduced-motion" in union("mockup_css") or "prefers-reduced-motion" in union("mockup_html")
    anim = bool(re.search(r"\b(transition|animation|@keyframes)\b", union("mockup_css") + union("mockup_html")))
    if anim and not reduced:
        sig("mockup_no_reduced_motion", "MAJOR", "mockups", "transitions/animations present but no prefers-reduced-motion block anywhere")
    for p, t in text.get("mockup_html", []):
        pages = re.findall(r'data-page\s*=\s*"(P-\d+)"', t)
        mock_p |= {x for x in pages}
        if not pages and os.path.basename(p).lower() != "index.html":
            sig("mockup_no_data_page", "MINOR", p, 'no data-page="P-xx" attribute')
        for m in re.finditer(r'href\s*=\s*"([^"]+)"', t):
            h = m.group(1).split("#")[0].split("?")[0]
            if not h or re.match(r"(?i)^(https?:|mailto:|tel:|javascript:|data:)", h):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(root, os.path.dirname(p), h))):
                sig("mockup_broken_link", "MAJOR", p, "href=\"%s\" does not resolve" % h)
        for m in re.finditer(r'<(?:script|img|link|iframe|video|source)\b[^>]*?(?:src|href)\s*=\s*"https?://([^/"]+)', t, re.I):
            if m.group(1).lower() not in OK_REMOTE_HOSTS:
                sig("mockup_remote_asset", "MINOR", p, "remote asset from %s (mockups must be self-contained)" % m.group(1))
    if "P" in defined and text.get("mockup_html"):
        missing_pages = sorted(defined["P"][1] - {"P-%s" % x.split("-")[1].zfill(2) for x in mock_p})
        if missing_pages:
            sig("mockup_page_missing", "MAJOR", "mockups", "page ID(s) with no mockup file: %s" % ", ".join(missing_pages))

    # ---- task.md
    task_info = {}
    if "task" in files:
        tt = union("task")
        blocks = re.split(r"(?m)^(?=#{2,3}\s+T-\d+)", tt)
        tags_seq, blk = [], {}
        for b in blocks:
            m = re.match(r"#{2,3}\s+(T-\d+)\s*:\s*\[([A-Za-z]+)\]\s*(.*)", b)
            if not m:
                continue
            tid, tag, title = m.group(1), m.group(2).upper(), m.group(3).strip()
            blk[tid] = (tag, title, b)
            tags_seq.append(tag)
            if tag == "UI":
                if not re.search(r"(?i)SUMBER DESAIN|DESIGN SOURCE", b):
                    sig("task_ui_no_source", "BLOCKER", "task.md " + tid, "UI task without DESIGN SOURCE line")
                if not re.search(r"- \[[ xX]\]", b):
                    sig("task_ui_no_checklist", "MAJOR", "task.md " + tid, "UI task without conformance checklist")
            if tag == "DB" and "database.md" not in b:
                sig("task_db_no_source", "MAJOR", "task.md " + tid, "DB task does not cite database.md")
            if tag in ("BE", "MOCK") and not re.search(r"API_CONTRACT|Kontrak API|API contract|DESIGN_PLAN", b, re.I):
                sig("task_be_no_contract", "MAJOR", "task.md " + tid, "%s task does not cite the API contract" % tag)
        no_verify = [k for k, (tg, _, b) in blk.items()
                     if not re.search(r"(?i)verifikasi|verify|bukti selesai|done evidence", b)]
        no_card = [k for k, (tg, _, b) in blk.items()
                   if not (re.search(r"(?im)^\s*-\s*(baca|read)\s*:", b) and re.search(r"(?im)^\s*-\s*(lingkup|scope)\s*:", b))]
        if no_verify:
            sig("task_no_verify", "MINOR", "task.md", "no Verifikasi or Bukti selesai line: %s" % ", ".join(sorted(no_verify)))
        if no_card:
            sig("task_no_card", "INFO", "task.md", "no Baca and Lingkup lines (execution card): %s" % ", ".join(sorted(no_card)))
        if tags_seq and "DEP" not in tags_seq:
            sig("task_no_deploy", "INFO", "task.md", "no [DEP] go-live task; go-live checks are not planned")
        rows = {}
        for ln in tt.splitlines():
            if ln.startswith("|"):
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                if cells and re.fullmatch(r"T-\d+", cells[0]):
                    rows[cells[0]] = set(re.findall(r"T-\d+", cells[-1])) - {cells[0]}
        for t_ in sorted(set(blk) - set(rows)):
            sig("task_not_in_summary", "MINOR", "task.md " + t_, "detail block exists but no row in summary table")
        for t_ in sorted(set(rows) - set(blk)):
            sig("task_no_detail", "MAJOR", "task.md " + t_, "summary row exists but no detail block")
        for t_, deps in rows.items():
            for d in deps:
                if d not in rows and d not in blk:
                    sig("task_dep_undefined", "MAJOR", "task.md " + t_, "depends on undefined %s" % d)
        color, stack = {}, []

        def dfs(n):
            color[n] = 1
            stack.append(n)
            for d in rows.get(n, ()):
                if color.get(d) == 1:
                    sig("task_dep_cycle", "BLOCKER", "task.md", "dependency cycle: " + " -> ".join(stack[stack.index(d):] + [d]))
                elif color.get(d) is None and d in rows:
                    dfs(d)
            stack.pop()
            color[n] = 2
        for n in rows:
            if color.get(n) is None:
                dfs(n)
        if "UI" in tags_seq and ("DB" in tags_seq or "BE" in tags_seq):
            first_ui = tags_seq.index("UI")
            first_back = min(i for i, t_ in enumerate(tags_seq) if t_ in ("DB", "BE"))
            if first_ui < first_back and "MOCK" not in tags_seq:
                ui_txt = " ".join(b for (tg, _, b) in blk.values() if tg == "UI")
                if not re.search(r"(?i)statis|static|mock", ui_txt):
                    sig("task_order", "MAJOR", "task.md", "UI tasks precede DB/BE tasks with no MOCK tasks or static-data note (database-first violated)")
        ui_pages = set()
        for tid, (tag, title, b) in blk.items():
            if tag == "UI":
                ui_pages |= set(re.findall(r"P-\d+", b))
        if "P" in defined:
            norm = {"P-%s" % x.split("-")[1].zfill(2) for x in ui_pages}
            nopage = sorted(defined["P"][1] - norm)
            if nopage:
                sig("task_page_uncovered", "MAJOR", "task.md", "page(s) with no [UI] task: %s" % ", ".join(nopage))
        task_info = {"tags_sequence": tags_seq, "tasks": len(blk)}

    # ---- API contract
    if "api_contract" in files:
        at = union("api_contract")
        seen = {}
        ep_rows = []
        for ln in at.splitlines():
            if ln.startswith("|"):
                cells = [c.strip() for c in ln.strip().strip("|").split("|")]
                if cells and re.fullmatch(r"E-\d+", cells[0]):
                    meth = next((re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\b", c).group(1) for c in cells[1:] if re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\b", c)), None)
                    path = next((c.strip("` ") for c in cells[1:] if c.strip("` ").startswith("/")), None)
                    ep_rows.append((cells[0], meth, path))
                    if meth and path:
                        key = (meth, path)
                        if key in seen:
                            sig("api_duplicate_endpoint", "MAJOR", "api_contract", "%s and %s are both %s %s" % (seen[key], cells[0], meth, path))
                        seen[key] = cells[0]
        if "task" in files:
            tt = union("task")
            for eid, meth, path in ep_rows:
                if eid not in tt and not (path and path in tt):
                    sig("api_endpoint_no_task", "MAJOR", "api_contract " + eid, "no task references %s or %s %s" % (eid, meth, path))
        for m in re.finditer(r"```json\n(.*?)```", at, re.S):
            body = m.group(1)
            k = SENSITIVE_KEYS.search(body)
            if k:
                line = at[:m.start()].count("\n") + 1
                ctx = " | ".join(x.strip() for x in at[:m.start()].splitlines()[-3:] if x.strip())[:140]
                sig("api_sensitive_key", "MAJOR", "api_contract L%d" % line, 'JSON example contains "%s"; confirm it is a REQUEST body, not a response. Context: %s' % (k.group(1), ctx))

    # ---- database
    db_info = {}
    if "database" in files:
        dt = union("database")
        ents = set()
        for m in re.finditer(r"```mermaid\n(.*?)```", dt, re.S):
            body = m.group(1)
            if "erDiagram" in body:
                ents |= set(re.findall(r"(?m)^\s*([A-Za-z_]\w*)\s*\{", body))
                ents |= set(re.findall(r"(?m)^\s*([A-Za-z_]\w*)\s+[|}o][|o]--[|o][|{o]\s+([A-Za-z_]\w*)", body) and
                            [x for pair in re.findall(r"(?m)^\s*([A-Za-z_]\w*)\s+[|}o][|o]--[|o][|{o]\s+([A-Za-z_]\w*)", body) for x in pair])
        db_info["entities"] = sorted(ents)
        if not ents:
            sig("db_no_erd", "MAJOR", "database.md", "no Mermaid erDiagram found")
        for e in sorted(ents):
            rx = re.compile(r"(?<![\w])" + re.escape(e) + r"(?![\w])", re.I)
            if "api_contract" in files and not rx.search(union("api_contract")):
                sig("db_entity_no_endpoint", "MINOR", "database.md", "entity `%s` never mentioned in API contract" % e)
            if "task" in files and not rx.search(union("task")):
                sig("db_entity_no_task", "MINOR", "database.md", "entity `%s` never mentioned in task.md" % e)
        for i, ln in enumerate(dt.splitlines(), 1):
            if re.search(r"(?i)\b(float|double|real)\b", ln) and re.search(r"(?i)price|amount|harga|total|saldo|balance|fee|biaya|cost", ln):
                sig("db_money_float", "MAJOR", "database.md L%d" % i, "money-like column uses float/double: " + ln.strip()[:100])
            if re.search(r"(?i)\btimestamp\b", ln) and not re.search(r"(?i)timestamptz|with time zone|\butc\b|datetime|tz", ln) and ln.strip().startswith("|"):
                sig("db_timestamp_tz", "MINOR", "database.md L%d" % i, "timestamp without explicit time zone: " + ln.strip()[:100])

    # ---- AGENTS.md source-of-truth list
    if "agents" in files:
        ag = union("agents")
        order = [("DESIGN.md", "design_md"), ("database.md", "database"), ("API_CONTRACT", "api_contract"),
                 ("DESIGN_PLAN", "design_plan"), ("task.md", "task"), ("security.md", "security")]
        pos = []
        for needle, role in order:
            i = ag.find(needle)
            if i < 0 and role in files:
                sig("agents_missing_source", "MAJOR", files["agents"][0], "%s exists in project but AGENTS.md does not list it" % needle)
            elif i >= 0:
                pos.append((needle, i))
        if [n for n, _ in sorted(pos, key=lambda x: x[1])] != [n for n, _ in pos]:
            sig("agents_order", "MINOR", files["agents"][0], "source-of-truth order differs from standard (DESIGN.md, database.md, API_CONTRACT, DESIGN_PLAN, task.md, security.md)")
    if "agents" not in files and ("task" in files or "design_plan" in files):
        sig("agents_missing", "MAJOR", "AGENTS.md", "plan package has task.md/DESIGN_PLAN but no AGENTS.md")

    # ---- output
    order_ = {"BLOCKER": 0, "MAJOR": 1, "MINOR": 2, "INFO": 3}
    signals.sort(key=lambda s: (order_.get(s["severity_hint"], 9), s["category"]))
    print("ROOT: %s" % root)
    print("ARTIFACTS FOUND:")
    for r in sorted(files):
        print("  %-20s %s" % (r, ", ".join(files[r][:4]) + (" (+%d)" % (len(files[r]) - 4) if len(files[r]) > 4 else "")))
    print("DEFINED IDS: " + "; ".join("%s=%d (%s)" % (k, len(v[1]), v[0]) for k, v in sorted(defined.items())))
    print("STATUS: " + ", ".join("%s=%s" % kv for kv in sorted(statuses.items())))
    cnt = defaultdict(int)
    for s in signals:
        cnt[s["severity_hint"]] += 1
    print("SIGNALS: %d total (%s)" % (len(signals), ", ".join("%s=%d" % (k, cnt[k]) for k in order_ if cnt[k])))
    print("NOTE: signals are leads. Confirm each by reading the cited file before reporting it.\n")
    for s in signals[:a.max]:
        print("[%s] %s %s | %s | %s" % (s["severity_hint"], s["id"], s["category"], s["where"], s["detail"]))
    if len(signals) > a.max:
        print("... %d more signals; use --json for the full list" % (len(signals) - a.max))
    if a.json_out:
        with open(a.json_out, "w", encoding="utf-8") as fh:
            json.dump({"root": root, "files": files, "defined_ids": {k: {"source": v[0], "ids": sorted(v[1])} for k, v in defined.items()},
                       "statuses": statuses, "tasks": task_info, "database": db_info, "signals": signals}, fh, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
