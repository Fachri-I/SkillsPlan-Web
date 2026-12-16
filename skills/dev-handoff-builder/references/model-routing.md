# Model Routing for Free-Tier Agents

Free models, limits and names change. Do not hard-code them. Ask the user for the **roster** (which models the agent can use, and what limits they have noticed). If the user wants current limits and a search tool is available, look them up and cite the source; otherwise mark them as unverified.

## Two different axes

- **Tier (L, M, H)** is how hard the task is. You decide it from the task.
- **Level (low, medium, high, max)** is the reasoning effort setting of a model. The roster says which level suits which model and task. Raising the level of the same model is the cheapest escalation.

## Roster format

Ask the user for it once; keep it in `STATE.md` section 5. Where the user assigns a model to a kind of work, **their assignment wins** over the tier defaults below.

| Model | Where it runs (web chat, IDE agent, CLI) | Main tasks | Level | User notes |
|---|---|---|---|---|

Web chat models usually cost no IDE quota and suit planning, design and audit work that needs no file edits. Agent and CLI models do the file work. Mark which models can read images.

## Task type to roster

Match the task tag to the roster row whose main task fits; when the roster has no such row, use the tier defaults below and say that it is a suggestion for the user to confirm.

| Task | Look for a roster row about |
|---|---|
| `[FND]` setup, git | project setup, git, scaffolding |
| `[MOCK]`, routine `[UI]`, CRUD, styling | routine pages, CRUD, styling |
| `[UI]` from a screenshot or design image | reading images, slicing screenshots to code (needs vision) |
| `[DB]`, `[BE]` heavy | heavy backend, complex queries |
| `[INT]`, business logic | full-stack integration, business logic |
| `FIX` across files | debugging across files |
| `[TEST]` | test scripts |
| `[SEC]` findings | security audit (usually a web chat model); fixes go to the integration or backend row |
| `[DEP]` | deploy |


| Tier | Use for | Typical signals |
|---|---|---|
| L (light) | Mechanical, repetitive, pattern-copy work | Mock modules cloned from one reference, simple CRUD endpoints with an existing example, lint or format fixes, docs, renames inside one file |
| M (standard) | One module or one page with a clear source | `[UI]` port of one page from its design file, a migration from database.md, standard endpoints with auth, tests for one module |
| H (strongest available) | Cross-cutting or risky work | Auth and session, security fixes, global style or token changes, changes that touch many files, integration that replaces mocks, any bug found only in production, any task that failed twice on a lower tier |

If the roster has only one usable model, tiers still help: they decide how much to split a task and how short the prompt must be.

## Escalation and splitting

- Fail twice on the same tier: first raise the level of the same model one step (low to medium, medium to high) if the roster allows it, then move up one tier, or split the task into smaller ones. Never resend the same prompt a third time.
- A prompt that needs more than 6 read-list items, or more than about 8 steps, is too big for L and M: split it.
- Parallel groups use different models or sessions but must touch disjoint files. Two agents editing the same lockfile or config will collide.

## Free-tier practicalities

- One task per fresh session keeps the context small. Do not "continue" a session across tasks.
- Rate limit or outage mid-task: ask the agent to stop and report where it was; switch model; or give the user manual commands to run in a terminal (verification, build) and ask for the output. Record the incident in `STATE.md` section 5.
- If the agent's model cannot read images, swap visual checks for assertions or a written difference list.
- Keep prompts short. Long prompts burn the free context and reduce compliance.
- Record in `STATE.md` which model succeeded or failed at which kind of task; reuse that record when assigning tiers.
