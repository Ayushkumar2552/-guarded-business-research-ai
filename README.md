# Guarded Business Research AI

Quest 2 — Add guardrails to your agent (200 XP)

An extension of Business Research AI, using Python, DDGS (Bing backend by default), Groq and GPT-OSS 20B. It searches public excerpts and generates a cited company brief with three growth proposals and explicit uncertainty labels. The application, not the model, controls all tool execution.

## Architecture

```mermaid
flowchart TD
    A[Business name] --> B[Guarded dispatcher]
    B --> C{Allowed tool and step available?}
    C -->|No| X[Stop safely]
    C -->|Search| D[Public search]
    D --> B
    C -->|Analyse| E{Estimated budget available?}
    E -->|No| X
    E -->|Yes| F[Groq analysis and validation]
    F --> G[Private draft]
    G --> H{Publish requested?}
    H -->|No| I[Finish]
    H -->|Yes| B2[Guarded publish tool]
    B2 --> J{Human types PUBLISH?}
    J -->|No| X
    J -->|Yes| K[Local approved release]
```

## Four guardrails

| Control | Implementation | Default |
|---|---|---|
| Step limit | Counts every admitted tool invocation, including failed search/model calls and publication | 8 per run |
| Allowed tools | Sealed dispatcher permits only registered search, analyse and publish operations | No shell, email or social media tools |
| Cost cap | Reserves estimated input and maximum completion costs before every LLM call, including retries | $0.05 per run |
| Human approval | Shows exact destination, report and SHA-256 fingerprint; requires exact `PUBLISH` before creating a release | Deny unless explicitly approved |

Private drafts are written to `reports/`. Approved publication writes a separate local file to `published/`; the application has no remote publishing, messaging or social posting capability. Neither output directory is tracked by default. Uploading a release to GitHub is a separate manual action. The demo exercises the same release function used by the CLI, with simulated approval input and temporary files.

The cost cap is a conservative application-side estimate, not a guaranteed provider billing ceiling: it uses serialized message bytes plus a 1,024-token overhead allowance and the requested completion limit. The default rates of $1 per million tokens each are illustrative budgeting assumptions, not verified Groq prices. Configure rates at or above the actual model rates. SDK retries are disabled; a second model request after invalid output is charged against the same budget. Search calls use DDGS without a paid search API. The limit applies to logical tool calls, not the search library's internal network requests. Provider quotas and billing controls are separate. No claim is made that these controls sandbox arbitrary malicious Python code.

## Setup (Windows PowerShell)

Open the inner project directory in VS Code.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
code .env
```

Set your existing Groq key in `.env`. Never upload this file. The optional configuration values are documented in `.env.example`. Use Python 3.12 if newer versions cause dependency compatibility problems.

## Run the offline demonstrations

```powershell
python -m unittest -v
python demo_guardrails.py
```

No key, network or paid API calls are needed. `DEMO.txt` contains recorded output from a successful offline demo. The step-limit demo attempts an extra search; the allowlist demo attempts an email tool; the budget demo rejects a request before the mock model runs; the approval demo denies then approves a local release. All ten unit tests passed in the creation environment.

## Run the actual research agent

```powershell
python app.py Google
python app.py Google --publish
```

The first command creates a private draft. The second generates a new draft and asks for explicit approval before writing the local release. Type `NO` to reject or `PUBLISH` to approve. Existing published files are never silently overwritten. Choose another company or remove an existing local release yourself before repeating an approved run for the same company/date.

To test a live step limit in PowerShell:

```powershell
$env:MAX_STEPS='1'
python app.py Google
Remove-Item Env:MAX_STEPS
```

To test the estimated cost cap:

```powershell
$env:MAX_COST_USD='0.000001'
python app.py Google
Remove-Item Env:MAX_COST_USD
```

The second command needs search evidence before reaching the cost check. Offline demos are deterministic even if search is unavailable.

## Files

- `app.py`: existing research logic with guarded tool dispatch
- `guardrails.py`: step, allowlist, cost and approval policies
- `demo_guardrails.py`: four runnable offline demonstrations
- `test_app.py`, `test_guardrails.py`: ten automated tests
- `DEMO.txt`: recorded offline demonstration
- `requirements.txt`, `.env.example`, `.gitignore`: project configuration

## Limitations

Public search excerpts can be incomplete, stale or misleading. Citations identify retrieved sources, not independently verified facts. Growth ideas are proposals. The model is not newly trained. Live search, Groq inference and interactive CLI approval must be tested on the user's own machine. DDGS may intermittently fail; adjust SEARCH_BACKEND if needed.
