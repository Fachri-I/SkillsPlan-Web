# Go-Live Checklist

Run as `[DEP]` tasks before and right after the first deploy. Each item is reported as pass, fail or not applicable, with evidence. These items come from bugs that appeared only after switching from mock data to the real API and from development to production.

## A. Configuration and environments

- [ ] Every variable in `.env.example` exists in the host for each environment (preview and production), with the right type or scope. A variable stored with the wrong type or scope reads as empty at runtime.
- [ ] Variables the browser needs are exposed the way the framework requires, and they are present at build time.
- [ ] The data source switch is set to the real API in production; no mock flag remains on.
- [ ] No secret is committed or exposed to the browser.

## B. Leftovers and parity

- [ ] Search the code for placeholder text, default template pages, `TODO`, mock imports and demo data; the root route serves the real home page.
- [ ] **Contract parity:** the same test cases run against the mock implementation and the real API client and produce the same envelope, `meta`, pagination and error bodies for every endpoint in `API_CONTRACT_<project>.md`.
- [ ] Error logging and analytics calls keep all their fields through the real client (nothing dropped between layers).

## C. Production-like behavior

- [ ] At least one test run uses production security parameters (password hashing cost, token lifetimes, rate limits), not lightened test values, under the host's memory and time limits.
- [ ] Origin, CSRF and CORS rules accept legitimate requests: plain GET without an Origin header, server-side rendering calls, health checks, and the real domains.
- [ ] Auth screens and layouts show an error state, not an endless loading state, when the API fails or times out.
- [ ] Cookies have the flags production needs (secure, same-site, domain).

## D. UI evidence

- [ ] Check on the same port and process the browser uses (no stale dev server, no port clash with containers).
- [ ] Screenshots, or computed-style and position assertions, at the design's mobile and desktop widths for the pages touched by the last style change.
- [ ] Keyboard pass on interactive components: Tab order, Enter and Space, visible focus.

## E. After deploy (smoke)

- [ ] Open the live URL; log in with a test account; perform one read, one write, one delete or update; log out.
- [ ] One deliberate error path (bad input, unauthorized) shows the expected message and is logged.
- [ ] Rollback is known: previous deployment or tag noted in `STATE.md`.
- [ ] `STATE.md` records the deployed version and any follow-up items.

## `[DEP]` task block for task.md

```
### T-xx: [DEP] Go-live checks
- Baca: go-live checklist sections <A-E>; AGENTS.md; techstack.md (hosting section)
- Lingkup: configuration files and the host dashboard checklist only; no feature code
- Verifikasi: build with production env; contract parity suite; smoke steps in section E
- Tingkat: H
- Bukti selesai: each checklist item marked pass, fail or n/a with output or screenshot
```
