# Local shared API connection

For teammates reviewing the local key onboarding change. This is pending manual
provider testing and PR review, not a recorded team-wide architecture decision.

`start.cmd` now prepares the app and starts `scripts/start_local.py` on loopback.
It does not read `worker.env`, `config/team-worker-access.env`, Worker caller tokens
or Cloudflare routing flags. The previous Worker scripts and remote resources are
preserved for rollback. Existing V3 semantic behavior is included in this branch.

## Configuration path

The initial dialog masks the key, provides an explicit reveal button, and offers
URL/model settings. New setups default to the first-party Anthropic API:

```dotenv
EXAM_PROVIDER=anthropic
EXAM_MODEL=claude-haiku-5-5
ANTHROPIC_API_KEY=
EXAM_BASE_URL=https://api.anthropic.com/v1
```

The key is a Claude/Anthropic credential. The former `ASTRA_GEMINI_API_KEY` name
remains a read fallback; the next save migrates its value to `ANTHROPIC_API_KEY`
and removes the obsolete variable. If both contain a value, `ANTHROPIC_API_KEY`
takes precedence. The Claude-key flow now uses Anthropic Messages:
`POST /v1/messages`, `x-api-key`, and `anthropic-version: 2023-06-01`, matching
the [Anthropic API documentation](https://platform.claude.com/docs/en/api/overview). Both a root
base URL and a URL ending in `/v1` produce exactly one `/v1/messages` endpoint.
Saving also writes `EXAM_PROVIDER=anthropic` without changing the key or model.
Saving requires a key on first setup. A saved proxy connection keeps its model and
URL until changed. To switch to Anthropic, select the model and URL above and
enter a new Anthropic key. A blank key can retain the current key on the same host.
The API validates configuration locally and atomically replaces only these four
fields, preserving other `.env` settings/comments. Saving, reload and startup make
no inference request. A saved key is not reported as authenticated until a real
user action receives a usable provider completion.

The shared runtime injects the same credential, model and URL into Chat, baseline
and Composer/Illustrator/Solver/Reviewer. The Anthropic adapter shares the existing
HTTP/timeout/ledger behavior, but uses Anthropic-native messages and tool encoding.
The original system/user prompts and academic schemas pass through unchanged.
Exactly one `astra_output` tool object is required; ordinary prose, ambiguous tool
calls, truncation and refusal do not become successful academic results. Existing
Chat Completions and Worker adapters remain available in their explicit modes.
Chat retains V3 canonical meaning and uses its bounded semantic output/timeout;
the exam pipeline retains its existing generation limits and academic checks.
There is no automatic model fallback or Cloudflare fallback.

## Recovery and boundaries

- Before setup, AI requests are rejected before creating a generation job.
- While a request or background exam/question task runs, connection changes return
  conflict. A task cannot change keys halfway through its pipeline.
- Provider errors are surfaced with fixed messages, HTTP category and an
  allowlisted invalid parameter. Remote error prose is not reflected.
- Reconfiguration resets the old credential's Chat cooldown. Drafts, messages,
  existing outputs and checkpoints are not reset; retry/resume remain explicit.
- Technical concurrency, replay protection and bounded Backend retries remain.
  No total-request allowance or two-hour access window is added by this flow.
- The server binds to `127.0.0.1`. The configuration API checks local peer/host,
  same-origin metadata and a per-process setup nonce; it never returns the key.
  Redirects to another provider host are not followed.
- The key is absent from browser storage and command-line arguments. Root `.env`
  stays ignored by Git. It is plaintext on disk, not an OS credential vault.

The explicit `start-astra-demo.bat` offline walkthrough remains separate.

## Verification and manual handoff

Offline API tests use `httpx.MockTransport`. They cover first startup, atomic file
updates, unchanged academic settings, shared role credentials, invalid configuration,
same-origin/nonce boundaries, active-task conflicts and credential repair after
400/401/403/404/429/503, timeout, malformed JSON and redirect responses.

`python -m scripts.local_connection_smoke` requires Playwright and a frontend build.
It runs desktop/mobile UI flows against an owned temporary configuration and a
synthetic provider. It blocks exam generation and external connections. Fixture
keys never enter the real app's `.env`. The observed flows include masked input,
save without a probe, reload persistence, failed fake Chat, key repair, retained
messages and successful fake Chat after repair.

The final Python run passed 579 tests and 7 subtests with external socket
connections blocked. Frontend build/lint and 91 frontend tests passed. The repository-wide verifier
stops at 89 pre-existing lint errors outside this change; changed Python files
pass Ruff. The actual `start.cmd` entry point was observed serving port 8001 with
the empty masked key dialog. No real provider call or exam generation was initiated
by the agent. Provider authentication, compatible endpoint behavior and academic
quality remain for the owner to test through the UI. No PR, push or deployment is
part of this handoff.

### Earlier proxy URL correction

The initial implementation misspelled the provider hostname as `api.nghimo.com`
(one `m`). User-created attempts stopped at DNS resolution with
`provider_connection_failed`. The corrected hostname is `api.nghimmo.com`
(two `m` characters), as published by the provider linked above. The owner's
saved URL was corrected without replacing the key or changing the model. DNS
resolution and credential-free TLS handshakes succeeded; no model request was
made to verify authentication. A literal endpoint assertion now catches a typo
in the bundled default instead of comparing it only with itself. DNS/TLS failure
messages and historical connection-error display now identify connection setup,
rather than implying that the model is busy.

### Claude key protocol correction

Renaming a credential variable alone did not change the old OpenAI request wire.
The owner reported HTTP 403 despite the model working for a teammate. The local
Claude flow was switched to the native Anthropic endpoint/authentication documented
for this key type, retaining the same key, model and academic inputs. A 403 is now
reported as a refused request, without claiming a particular model entitlement.
Safe diagnostics distinguish JSON/HTML and allowlisted provider error types; they
never reflect remote prose or credentials. The change is verified using synthetic
responses, including all shared roles and mounted desktop/mobile UI recovery.
Real inference remains strictly owner-initiated; these tests cannot establish the
provider's current authentication/availability for the owner's account.

After the native-wire correction, the complete offline Python suite passed 607
tests and 7 subtests with external sockets blocked; all 91 frontend tests and
frontend build/lint passed. Mounted desktop/mobile tests used Anthropic-shaped
synthetic responses and generated no exams. The real local server was restarted
idle on port 8001 with `provider=anthropic`, preserving the key, model and two
existing workspaces; only configuration/health reads and a probe-free save were
performed. Provider authentication is still unverified by the agent.
