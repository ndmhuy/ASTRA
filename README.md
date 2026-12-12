# ASTRA

ASTRA generates and verifies THPT and V-ACT practice exams. The local app serves
the teacher workspace, FastAPI Backend, retrieval and four-agent pipeline together.

## Run locally

Install Git, CPython 3.11 and Node.js 24 or newer, then run from the repository:

```powershell
.\start.cmd
```

The launcher prepares dependencies, builds the UI and opens
[ASTRA at localhost:8001](http://localhost:8001). First startup may take a few minutes.
On Windows x64, macOS (Apple silicon and Intel) and Linux (x64 and arm64), the
launcher also prepares the pinned portable Tectonic compiler when no LaTeX compiler
is available. The first PDF preview may download TeX packages.

1. Paste your API key into the masked **Kết nối AI** dialog.
2. The default endpoint is `https://api.anthropic.com/v1`, model `claude-haiku-5-5`.
   The app uses Anthropic Messages (`/v1/messages`) with `x-api-key` authentication.
   Expand **URL & model** if your Claude endpoint uses different values.
3. Press **Lưu và vào ASTRA**. The Backend saves the shared key in the ignored root
   `.env`. Chat and exam generation now use this same local connection.

Saving or starting the app makes **no model request**. Your own chat/generation
actions call the API and use your provider's quota. There is no Cloudflare account,
Worker token or CLI chat login to configure in this startup flow.

The sidebar's **API key đã lưu** button lets you update the connection later.
To switch a saved proxy connection to Anthropic, enter a new Anthropic API key
and use the model and URL above in **URL & model**. For updates on the same
connection, an empty key field retains the existing key. Wait for active Chat/generation tasks
to finish, or stop them, before changing it. Restarting or switching branches in
the same checkout retains `.env` and the local `runs/` workspace data.

Use Ctrl+C to stop. Choose another port with `.\start.cmd --port 8004`.
On macOS/Linux, use `python3.11 scripts/run_app.py`. `--check` reports installation
metadata only; it never installs, starts or probes a model.

## Local credentials and failures

The app writes `EXAM_PROVIDER`, `EXAM_MODEL`, `ANTHROPIC_API_KEY` and
`EXAM_BASE_URL`, preserving unrelated settings/comments. Older local files using
`ASTRA_GEMINI_API_KEY` remain readable; the next save moves the existing value to
`ANTHROPIC_API_KEY` and removes the obsolete name without requiring key re-entry.
The key remains in the local Backend and `.env`; it is never returned by the
configuration API or stored in browser storage. `.env` is plaintext local storage:
anyone able to read your files can read it. Keep it out of Git and shared folders.
See [`.env.example`](.env.example) for credential-free optional settings.

API authentication, quota, timeout and invalid-response failures keep saved
workspaces and existing generation checkpoints. Correct the connection, then use
the UI's retry/resume controls. The app does not silently switch model or generate
a replacement exam. Actual credentials and provider compatibility are only checked
when you initiate a real action; **API key đã lưu** is not an authentication claim.

The local server binds to loopback. Configuration saves require the local page's
setup nonce and same-origin checks. Existing Cloudflare scripts remain available
for rollback, but `start.cmd` does not read Worker profiles or shared caller tokens.
No Cloudflare resources are modified or deployed by local setup.

## Exam review and PDF

Choose **Soạn từ mẫu**, select a subject and prepare a draft. Review the questions
and answers, open **Xem trước PDF**, approve the current revision, then export the
student paper and teacher key. Academic checks, bounded retries, concurrency and
checkpoint/resume remain part of the existing Backend.

PDF preview needs XeLaTeX, LuaLaTeX or Tectonic. `scripts/run_app.py` (and
`start.cmd`) looks for one at every start. When none is found it downloads Tectonic
0.17.0 (about 10-23 MB) from its GitHub release, checks the SHA-256 and keeps only
the executable in the ignored `tools/.local/tectonic/`. A compiler already installed,
or named by `EXAM_LATEX_COMPILER`, is used instead and nothing is downloaded. If the
download fails the app still starts, without PDF preview. Tectonic's first compile
downloads TeX packages and can take five to ten minutes. To install the pinned
portable Tectonic by hand:

```powershell
.\.venv\Scripts\python.exe scripts/install_latex_compiler.py
```

On macOS or Linux:

```bash
.venv/bin/python scripts/install_latex_compiler.py
```

The launcher fetches the pinned Math retrieval corpus when a shallow clone lacks
it. This downloads Git objects without switching branches or running inference.
The [MAS planning backend](docs/mas/) is included in the standard install.
The [THPT input examples](examples/thpt/verified-inputs/) include synthetic
matrices across seven subjects, ready-to-upload scanned and mixed PDFs, and links
to published school matrices. The example index records what was tested.
For a separate offline fixture walkthrough, use `.\start-astra-demo.bat`.

To inspect the sample Math matrix separately after running the launcher:

```powershell
.\.venv\Scripts\python.exe -m rag_workflow.cli --sample-matrix --corpus-ref 8b8fb7b09182b3d9d1eee0b95818027f52ab004d --out runs/quickstart/matrix-context.json
```

[Integration and troubleshooting](docs/integration/CONNECTED_THPT_UI.md) ?
[CLI guides](docs/guides/) ? [Project report](docs/reports/ASTRA_Trial_and_Success_Report.md)
