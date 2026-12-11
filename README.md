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
On Windows x64, the launcher also prepares the pinned portable Tectonic compiler
when no LaTeX compiler is available. The first PDF preview may download TeX packages.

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

PDF preview needs XeLaTeX, LuaLaTeX or Tectonic. The optional Windows installer:

```powershell
.\.venv\Scripts\python.exe scripts/install_latex_compiler.py
```

The launcher fetches the pinned Math retrieval corpus when a shallow clone lacks
it. This downloads Git objects without switching branches or running inference.
The [MAS planning backend](docs/mas/) is included in the standard install.
The [THPT input examples](examples/thpt/verified-inputs/) include 16 synthetic
matrices across seven subjects, a paired Geography reference, and links to
published school matrices. The example index distinguishes chat UI runs from
Planner checks.

To inspect the sample Math matrix separately after running the launcher:

```powershell
.\.venv\Scripts\python.exe -m rag_workflow.cli --sample-matrix --corpus-ref 8b8fb7b09182b3d9d1eee0b95818027f52ab004d --out runs/quickstart/matrix-context.json
```

## Review the fixture demo without an API key

For course reviewers on Windows. Use a clean checkout with CPython 3.11 and
Node.js 24 or newer. The first setup can download dependencies and TeX packages.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-tested.txt -e .
if (-not (Test-Path .\tools\.local\tectonic\tectonic.exe)) {
    .\.venv\Scripts\python.exe scripts/install_latex_compiler.py
}
$env:EXAM_LATEX_COMPILER = (Resolve-Path .\tools\.local\tectonic\tectonic.exe).Path
.\start-astra-demo.bat
```

Open the loopback URL printed by the launcher, normally `http://127.0.0.1:8000`.
On submission revision `10a55ba`, **Soạn từ mẫu** opens the Math preset, but
**Tạo đề thi** stops with an AI connection error even in fixture mode. While the
launcher is running, open a second PowerShell at the repository root and use
the existing sample route to create a 22-question fixture in the local library.
If you changed `ASTRA_PORT`, use the same value in both terminals.

```powershell
$astraPort = if ($env:ASTRA_PORT) { $env:ASTRA_PORT } else { 8000 }
$astraBase = "http://127.0.0.1:$astraPort"
$astraWorkspace = [guid]::NewGuid().ToString()
$astraTitle = "ASTRA submission demo $($astraWorkspace.Substring(0, 8))"
$astraDraft = @{
    revision = 0; mode = 'template'; title = $astraTitle
    draft = ''; messages = @()
} | ConvertTo-Json -Compress
$null = Invoke-RestMethod -Method Put -Uri "$astraBase/api/workspaces/$astraWorkspace" -ContentType 'application/json' -Body $astraDraft
$astraJob = Invoke-RestMethod -Method Post -Uri "$astraBase/api/exams/generate?workspace_id=$astraWorkspace&sample_fallback=true" -Headers @{
    'Idempotency-Key' = [guid]::NewGuid().ToString()
} -ContentType 'application/json' -InFile examples/ui/thpt_request.json
for ($astraTry = 0; $astraTry -lt 60; $astraTry++) {
    $astraStatus = Invoke-RestMethod "$astraBase/api/exams/$($astraJob.jobId)/status"
    if ($astraStatus.status -in 'completed', 'failed', 'cancelled') { break }
    Start-Sleep -Milliseconds 500
}
if ($astraStatus.status -ne 'completed') { throw "Fixture job stopped at $($astraStatus.status)." }
$astraTitle
```

1. Refresh the browser and open the newest **Đề thi Toán Học** in **Tủ đề**.
   Hover over the row to match it to the title printed by the command. The
   paper is marked **Demo**.
2. Open **Xem đáp án** and expand a question to review its answer. Open
   **Xem trước PDF** and wait for the current revision to render.
3. Select **Đã kiểm tra, phê duyệt bản này**. Under **Xuất**, choose
   **PDF (.pdf)** for the student copy and **Đáp án (.json)** for the teacher key.
4. Stop the launcher with Ctrl+C when finished.

This walkthrough uses bundled sample content and exercises review and export.
For the separately measured results, see the
[final presentation evidence](docs/slides/final-submission/README.md).

[Integration and troubleshooting](docs/integration/CONNECTED_THPT_UI.md) ?
[CLI guides](docs/guides/) ? [Project report](docs/reports/ASTRA_Trial_and_Success_Report.md)
