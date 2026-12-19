# Relay 2.2

**Would you reuse last week’s fix for today’s checkout outage?** Relay helps an engineer answer that question by comparing incident history, checking what changed and showing which fixes already failed. Hindsight Cloud can retrieve related evidence and suggest what to investigate next.

[Quick start](#quick-start) · [Demo walkthrough](DEMO.md) · [Architecture](#architecture) · [Tests](#tests)

![Relay dashboard showing a PostgreSQL connection failure affecting the API gateway and checkout, with two fixes blocked](./RELAY.png)

## Quick start

[Download Relay 2.2 for Windows (source ZIP)](https://github.com/pradeep-25k81a04h9/relay/archive/refs/heads/main.zip) and extract it, or clone this repository.

| Mode | How to start | What you can try |
| --- | --- | --- |
| Offline | Open `Relay.html` in Chrome or Edge. No installation or key needed. | Sample incidents, log analysis, service map, local safety checks, recovery simulation and report export |
| Windows with AI chat and Hindsight | Install Python 3.11+ with pip and Tkinter. Double-click **Open Relay.pyw** and choose **Save & open** after entering your keys once. | Incident analysis and read-only chat |
| Other platforms | Follow the [manual setup](#manual-setup) below. | Local FastAPI server with optional Hindsight access |

### Windows setup

1. Extract all files to a writable folder. Double-click **Open Relay.pyw**. Windows must associate .pyw files with Python (windowed). The first run installs dependencies in .venv and requires internet.
2. Enter a fresh Hindsight Cloud key for relay-demo and a Groq API key or an xAI key for Grok. Either can be left empty for single-service use. Click **Save & open**. Hindsight bank access is checked on startup, with creation attempted on a missing bank if permitted. Chat access is tested by your first question.
3. Next time, double-click **Open Relay.pyw**. It reads saved keys from Windows Credential Manager for your Windows user. No terminal or repeated key entry is required. Keep the minimized Relay window running while using the browser. Restore it to reopen the dashboard or stop the server.
4. Stop Relay and double-click **Manage Keys.pyw** to replace or forget keys. Blank entries retain previous values. Forget removes both local credentials. It does not revoke provider keys or clear environment variables. Never distribute keys or your installed folder. Share the clean ZIP. Other Windows accounts need their own setup.

### Ask Relay

Click **Ask Relay** on the dashboard or inside an incident. For general questions, keep the summary off. To ask about a case, enable **Include incident summary** and expand the preview. Try “Why are these fixes blocked?” Changing context clears the conversation. Questions and up to four recent exchanges go to the provider shown in the chat header. Only the optional summary includes selected incident fields and local fix comparisons. Raw logs and Hindsight responses are excluded from automatic chat context. Only send sanitized examples. Cloud calls may incur charges. Chat cannot approve or run fixes.

The **Run Hindsight analysis** button separately invokes Retain, Recall and Reflect. The tool remains a local demo. Other local processes can reach its loopback endpoints. Run on a trusted personal computer and stop after use.

## Try the checkout incident

1. Select **INC-1042**. Choose **Replay failure** to follow the recorded chain from PostgreSQL through the API gateway to checkout. Drag the map to rotate it or click a service to see related incidents.
2. Click **Investigate**. Compare the local evidence under **Memory comparison** and **Fix safety review**. In the original sample, a restart failed in matching conditions and a deployment rollback succeeded on a different version. Only the pool increase qualifies for review.
3. If connected, choose **Run Hindsight analysis**. Look for completion of all three steps and inspect the returned facts and assessment. **Bank verified** confirms bank access only. If recall returns no facts, allow time for indexing before retrying.
4. Choose **Review recovery plan**, select **Simulate a failed health check** and approve the sandbox run. Relay restores the previous simulated value and records the failed attempt. The same fix is now blocked under matching conditions. Run the Cloud analysis again to retain the updated outcome.
5. Export the incident report or open **Learning** to review recurring problems, engineering time, recorded outcomes and gaps in verified fixes.

For a successful trial, use a different open sample such as **INC-1041** and leave the failure checkbox clear. You can roll back a successful action to reopen the incident. Relay treats the reverted attempt as unsuccessful.

## Architecture

```mermaid
flowchart TD
    A["Sample cases or reviewed logs"] --> B["Relay in the browser"]
    B <--> C["Local incident history"]
    B --> D["Local compatibility checks"]
    D --> E["Engineer reviews the plan"]
    E -->|Offline approval| F["Sandbox simulation"]
    F -->|Record outcome| C
    E -->|Server approval| G["FastAPI validates submitted plan"]
    G -->|Allowed| F
    B -->|Run Hindsight analysis| H["FastAPI memory routes"]
    H --> I["Hindsight Cloud"]
    I -->|Facts and advice| H
    H -->|Display results| B
```

The browser compares fixes for the same service and problem. It checks software version, configuration, environment, dependencies and failure condition. Missing evidence or a matching failure blocks a trial. In server mode, FastAPI also checks the submitted context, approval and action before returning simulation values. Offline mode runs locally. Cloud advice cannot execute an action.

### Hindsight integration

| Relay route | What happens |
| --- | --- |
| `POST /memory/retain` | Stores the current incident and up to 12 related records, including attempted fixes and outcomes. |
| `POST /memory/recall` | Queries by service, problem, condition and version. Displays up to five facts. |
| `POST /memory/reflect` | Requests an assessment of possible causes, previous failures and verification steps. |

See [the FastAPI implementation](server.py), [the connection checks](launch.py) and [the Hindsight project](https://github.com/vectorize-io/hindsight).

## More experiments

- **Log analysis**. Choose **Analyze logs**, load the checkout example, analyze it locally and review the proposed fields before saving. The parser recognises four pattern families and simple `key=value` data. Confirm missing context manually.
- **Compatibility**. Open **INC-1040**, choose **Create similar** and change the version to 18. Inspect the mismatch and record a manual attempt with evidence if appropriate.
- **Database load**. In **INC-1042**, select **Simulate database load**. At 180 requests per second and 150 ms per connection, average demand is 27 slots. An 80% utilisation target needs 34 slots. Lowering the available budget from 40 to 25 shows why increasing the pool alone may fail. This estimate is independent of the sandbox simulation.
- **Early warnings**. Relay flags a pattern when it appears at least twice in the last seven days and more often than in the preceding seven days.

## Manual setup

From the repository root, activate a Python 3.11+ virtual environment and install dependencies.

```sh
python -m pip install -r requirements.txt
```

For manual startup on any platform, configure these process environment variables before starting Uvicorn directly.

| Variable | Value |
| --- | --- |
| `HINDSIGHT_API_URL` | `https://api.hindsight.ai` for Cloud. Leave unset to disable remote memory. |
| `HINDSIGHT_API_KEY` | Your private Hindsight Cloud key with access to the selected bank. |
| `GROQ_API_KEY` | Groq chat key. Set only one chat key. Groq takes precedence for manual startup. |
| `GROQ_MODEL` | Optional Groq model, default openai/gpt-oss-20b. |
| `XAI_API_KEY` | Optional Grok inference key. |
| `XAI_MODEL` | Optional model override, default grok-4.7. |
| `HINDSIGHT_BANK` | Defaults to `relay-demo`. Choose a separate bank for independent datasets. |

```sh
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open [Relay on localhost](http://127.0.0.1:8000). Direct Uvicorn startup checks whether a URL is configured. The interactive launcher performs the bank access check.

## Tests

Run these commands in the repository root with the Python dependencies installed. The last two checks require Node.js 18+.

```sh
python test_connection.py
python test_credentials.py
python test_server.py
python test_chat.py
node test-ui.cjs
node test-chat.cjs
```

These checks cover credential reuse with a mock vault, connection handling, API requests, approval rules, log parsing, map generation, capacity calculations and rollback. They use mocked Cloud responses. Use the live walkthrough above to verify a real bank.

## Data and limitations

- Use sanitized examples. Review logs before import because automatic masking can miss secrets. Running Cloud analysis sends records to Hindsight and may consume credits. Keep credentials out of commits, screenshots and recordings.
- Browser storage is specific to the origin. Opening the HTML file and running the server use separate histories. A fresh browser profile resets local samples without clearing Cloud data. Document IDs use local incident numbers.
- The 3D view shows up to three services in a recorded sequence. Replay timing is illustrative. Manual outcomes are self-reported, and learning metrics include sample and simulated outcomes.
- This single-user prototype changes numeric values in the browser. It has no production infrastructure access or live monitoring feed. The server trusts client-supplied history and has no authenticated approver identity. Bind it to loopback only.

[MIT License](LICENSE)
