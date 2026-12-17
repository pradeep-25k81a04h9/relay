# Relay 2.0

**Would you reuse last week’s fix for today’s checkout outage?** Relay helps an engineer answer that question by comparing incident history, checking what changed and showing which fixes already failed. Hindsight Cloud can retrieve related evidence and suggest what to investigate next.

[Quick start](#quick-start) · [Demo walkthrough](DEMO.md) · [Architecture](#architecture) · [Tests](#tests)

![Relay dashboard showing a PostgreSQL connection failure affecting the API gateway and checkout, with two fixes blocked](./RELAY.png)

## Quick start

[Download the source ZIP](https://github.com/pradeep-25k81a04h9/relay/archive/refs/heads/main.zip) and extract it, or clone this repository.

| Mode | How to start | What you can try |
| --- | --- | --- |
| Offline | Open `Relay.html` in Chrome or Edge. No installation or key needed. | Sample incidents, log analysis, service map, local safety checks, recovery simulation and report export |
| Hindsight Cloud on Windows | Install Python 3.11+ with pip and Tkinter. Run `Start-Windows.bat` and enter a private Cloud key in the masked prompt. Choose **Connect**. | All local features plus live Retain, Recall and Reflect requests |
| Other platforms | Follow the [manual setup](#manual-setup) below. | Local FastAPI server with optional Hindsight access |

The Windows launcher installs dependencies on the first run, checks access to the `relay-demo` bank and opens the browser. It tries to create a missing bank if your account allows it. The launcher keeps the key in memory. Close the terminal to stop the server.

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

Run `python launch.py` for the interactive Cloud prompt or offline option. Alternatively, configure these process environment variables before starting Uvicorn directly.

| Variable | Value |
| --- | --- |
| `HINDSIGHT_API_URL` | `https://api.hindsight.ai` for Cloud. Leave unset to disable remote memory. |
| `HINDSIGHT_API_KEY` | Your private Hindsight Cloud key with access to the selected bank. |
| `HINDSIGHT_BANK` | Defaults to `relay-demo`. Choose a separate bank for independent datasets. |

```sh
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open [Relay on localhost](http://127.0.0.1:8000). Direct Uvicorn startup checks whether a URL is configured. The interactive launcher performs the bank access check.

## Tests

Run these commands in the repository root with the Python dependencies installed. The last check requires Node.js 18+.

```sh
python test_connection.py
python test_server.py
node test-ui.cjs
```

These checks cover connection handling, API requests, approval rules, log parsing, map generation, capacity calculations and rollback. They use mocked Cloud responses. Use the live walkthrough above to verify a real bank.

## Data and limitations

- Use sanitized examples. Review logs before import because automatic masking can miss secrets. Running Cloud analysis sends records to Hindsight and may consume credits. Keep credentials out of commits, screenshots and recordings.
- Browser storage is specific to the origin. Opening the HTML file and running the server use separate histories. A fresh browser profile resets local samples without clearing Cloud data. Document IDs use local incident numbers.
- The 3D view shows up to three services in a recorded sequence. Replay timing is illustrative. Manual outcomes are self-reported, and learning metrics include sample and simulated outcomes.
- This single-user prototype changes numeric values in the browser. It has no production infrastructure access or live monitoring feed. The server trusts client-supplied history and has no authenticated approver identity. Bind it to loopback only.

[MIT License](LICENSE)
