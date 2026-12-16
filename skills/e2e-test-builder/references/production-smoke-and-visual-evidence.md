# Production-like Smoke, Parity and Visual Evidence

## Why these exist

Failure classes seen when a project moved from mock data to the real API and from development to production:

| Class | What it looked like | Which check finds it |
|---|---|---|
| Wrong variable type or scope in the host | App reads an empty value in production | smoke journey in `prod-like` mode |
| Placeholder left behind | Default template page at the root route | root-is-not-placeholder test |
| Mock differs from real API | A field such as `meta` dropped by the real client | parity specs |
| Test parameters lighter than production | Password hashing passed in tests, failed under the host's memory limit | `prod-like` mode with production parameters |
| Origin or CSRF rule too strict | A plain GET without an Origin header was rejected | GET-without-Origin test |
| Endless loading state | Auth layout hung when the API failed | auth error-state test |
| Keyboard gap | Space did not toggle a control | keyboard pass |
| Wrong server | Agent tested one process, the browser opened another (port clash with a container) | server identity check before any UI judgment |
| Visual drift | Some pages in the old style after a global style change | visual evidence per page |

## Rules

- Server identity first: call the health endpoint on the exact port the browser will use, and check the response names the expected app.
- Parity cases come from the contract; do not invent cases the contract does not describe.
- Visual assertions: keep them few and meaningful (the properties that define the design), taken from `DESIGN.md` tokens. Do not assert every pixel.
- A screenshot is evidence for a human or a vision-capable model. For a model without vision, use computed-style and bounding-box assertions.
- None of this is run by Claude in chat. The coding agent or the user runs it and pastes the real output into `TEST-REPORT.md`.

## Parity spec shape

```ts
// tests/parity/<module>.spec.ts
// For each case, call the same operation through both clients and compare.
const clients = { mock: createMockClient(), real: createApiClient(process.env.BASE_URL!) };
for (const c of CASES) {
  test(`${c.endpoint} ${c.name}`, async () => {
    const [a, b] = await Promise.all([run(clients.mock, c), run(clients.real, c)]);
    expect(shape(a)).toEqual(shape(b)); // same keys, same types, same envelope, same error codes
  });
}
```

`shape()` reduces a response to its keys and value types so that data values may differ but structure may not. Adapt `createMockClient` and `createApiClient` to the project's `services/` layer.
