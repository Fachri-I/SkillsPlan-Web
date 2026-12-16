# Pre-deploy Runtime Checks

Static code reading can find these; some need the host's dashboard or a real run, in which case mark the finding `UNVERIFIED` and say what to look at.

| ID | Check | Severity hint |
|---|---|---|
| PD-01 | No secret is exposed to the browser (public-prefixed variables hold only public values), none is committed, none appears in logs | BLOCKER if a secret is exposed |
| PD-02 | Every variable in `.env.example` exists in the host for each environment with the right type and scope; build-time variables are available at build time | MAJOR |
| PD-03 | Password hashing, token lifetime and rate-limit settings used in tests equal production values, and the hashing cost fits the host's memory and time limits (a cost that passes locally can fail in a serverless runtime) | MAJOR |
| PD-04 | Origin and CSRF checks protect POST, PUT, PATCH and DELETE, and do not reject a plain GET without an Origin header, server-side calls, or health checks | MAJOR (too strict breaks the app; too loose breaks security) |
| PD-05 | CORS allows only the real production origins | MAJOR |
| PD-06 | Auth screens and layouts have an error state; the failure of an API call cannot leave an endless loading state or reveal internal details | MINOR |
| PD-07 | Error logging keeps the fields needed to debug (request id, endpoint, status, safe context) and never logs secrets or personal data; the real client does not drop fields that the mock produced | MINOR |
| PD-08 | Default, demo or debug routes, mock flags and placeholder pages are not reachable in production | MAJOR |

Report each as a finding with evidence (file and line, or the dashboard setting the user must check). Do not claim a runtime property is proven from static reading alone.
