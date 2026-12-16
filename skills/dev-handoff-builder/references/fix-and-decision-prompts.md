# Fix Prompts and Decision Cards

## 1. Diagnosis protocol (before writing a fix prompt)

1. Collect: exact error text or screenshot, where it happens (local, preview, production; URL and port), steps to reproduce, what was expected, which task last touched the area.
2. If any of these is missing and it changes the diagnosis, ask for it. Do not guess. If confidence is high, state the hypothesis as a hypothesis and proceed.
3. Check the **server identity** when the UI "looks wrong": is the browser on the same port and process the agent tested? Port conflicts (for example with Docker) and stale dev servers have caused false "it matches the design" reports.
4. Name the bug class. Classes seen in practice:
   - environment or config: wrong variable type or scope in the host dashboard, variable missing at build time, preview vs production values
   - placeholder or mock left behind: default root page, mock data flag still on
   - mock and real API differ: envelope, `meta`, pagination or error shape not identical
   - test parameters differ from production: lighter hashing cost, no memory or time limit
   - origin, CSRF or CORS rules that reject legitimate requests (GET without an Origin header, server-side calls, health checks)
   - loading or error state missing: spinner that never ends when the API fails
   - keyboard or accessibility gap: Space or Enter not handled
   - visual drift from the design source, including a style that was changed in some pages only
   - data or migration issue
5. Several symptoms go into one fix prompt only when they share one root cause. Otherwise one prompt per root cause.
6. Pick the tier and the model. A bug that only appears after deploy, or that already failed twice, is `H`. Use the roster's debugging row when it has one.

## 2. Fix prompt template

````
# FIX-<n> — <short symptom> (related: T-xx)
Tier: <L | M | H>   Suggested model: <from the roster, with its level>

## Symptom
- Observed: <what happens, with the real error text>
- Expected: <what should happen, with the source (contract E-xx, design P-xx, rule S-xx)>
- Where: <local | preview | production>, <URL and port>
- Evidence supplied by the user: <log, status code, screenshot description>

## Hypotheses (unverified; confirm before acting)
- <suspected file or cause, marked as a guess>

## Read first (ONLY these)
1. AGENTS.md
2. <file and section>
3. <file and section>

## Instructions
1. Reproduce first: <how>. If you cannot reproduce it, STOP and report what you tried.
2. State the root cause in one sentence before changing code.
3. Fix the root cause only. Do not touch anything outside: <allowed paths>. Do NOT touch: <forbidden paths>.
4. Add or adjust one regression test that fails before the fix and passes after. For a visual bug without a test, add an assertion on computed style or position, or list the before and after differences.
5. Run: <commands>. Paste the real output.

## Finish
Report in this format: Root cause / Changed files / Commands run with exit status / Evidence / Deviations / Open questions.
Do not change task statuses unless the related task is still in Review; never set Selesai.
````

## 3. Decision card (for the user, not for the agent)

Use for: conflicts between documents, ambiguity the documents cannot settle, an agent that stopped asking for a decision, and the pre-flight scan.

```
Decision D-xx: <one-line question>
Context: <2 to 3 lines, with the document and section of each side of the conflict>
Options:
  A. <option> - consequence: <...>
  B. <option> - consequence: <...>
My recommendation: <A or B>, confidence <high | medium | low>, because <one line>
Blocks: <T-xx list>   Document to update afterwards: <file and the skill that owns it>
```

After the user answers:

1. Add `D-xx: <decision>` to `STATE.md` section 3.
2. If a document is wrong or silent, name the owning skill and ask the user to run it in update mode. Do not patch locked documents from chat.
3. Mention the decision in every prompt it affects, in the Context lines.

## 4. Audit and test findings

`security-auditor` produces `SEC-xx` tasks and `e2e-test-builder` produces failing-test reports. Wrap each with the task template (`[SEC]`, `[TEST]` add-ons) or the fix template above. Keep their IDs in the prompt title.
