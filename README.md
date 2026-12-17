# Relay | Incident intelligence

**Windows quick start** — Extract the ZIP, run Start-Windows.bat with Python 3.11+ installed, paste a private Hindsight Cloud key and choose Connect. The first run downloads dependencies. Relay checks access and creates relay-demo on a missing-bank response if permitted. Close the terminal to stop. Keep the original ZIP for submission.

**Live demo** — Look for Bank verified, open Investigate, then click Run Hindsight analysis. This sends related incident details to Hindsight and can use credits. Wait for the completion message and recalled facts. Bank verification alone only tests bank access. The offline demo works independently.

**Pitch** — A checkout outage resembles last week's incident. Should the engineer reuse the same fix? Relay connects past incidents, checks whether their environments still match and flags previously failed attempts before an engineer approves a simulated change.

## New in Relay 2.0
- Drag the map, click a service to inspect its history, or use Replay failure. Toggle sound from the top navigation.
- Choose Analyze logs, Use checkout example, Analyze locally, Review incident, then Save and investigate. Unknown values must be confirmed manually. Logs are kept locally until you run cloud analysis.
- Use Simulate database load and lower available slots from 40 to 25. At 180 requests/s and 150 ms, average demand is 27 connections. The 80% target needs 34 slots, so 25 cannot suffice. This is an illustrative estimate.
- Compare local history with model advice. Retain, recall and reflect show independent completion states. Export a Markdown report after the investigation.
- If older sample records are present, use a fresh browser profile for the example. A new browser profile does not clear the remote bank.

## Try the demo
Open Relay.html in Chrome or Edge. No installation or keys are needed. Browser storage keeps the sample data and edits for that origin. The file and server versions have separate storage. Use a fresh browser profile for a clean demo.

1. Select Investigate on INC-1042. Compare the older deployment fix with the failed restart and the matching pool capacity fix.
2. Choose Review recovery plan, then approve. Roll back to reopen the incident. The reverted action is now treated as unsuccessful and blocked.
3. Open INC-1041 and simulate a failed health check to see automatic restoration.
4. Use Create similar on INC-1040 and change the version to 18 to demonstrate incompatibility. Record a manual attempt with verification evidence.
5. Open Learning to compare time, repeated service impact, missing evidence and success rates.

## Optional FastAPI and Hindsight
Use Python 3.11 or newer. On Windows with the Python launcher, double-click Start-Windows.bat after extracting the folder. The first run requires internet for Python packages. If the browser opens before startup finishes, refresh. Paste a fresh Cloud key at the masked prompt, then press Enter. The launcher sets the endpoint to https://api.hindsight.ai and the bank to relay-demo for this process. The launcher does not write your key to disk. Choose Offline demo for local mode. Close the server with Ctrl+C after the demo.

For manual startup only, set HINDSIGHT_API_URL, HINDSIGHT_API_KEY and HINDSIGHT_BANK in your environment before starting the server.

Manual startup from an activated virtual environment on any platform:

```sh
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and select an incident. Run Hindsight analysis sends the current case and up to 12 related records to Hindsight for retention, recall and model-generated advice. Use sanitized examples only. Click again after editing outcomes to refresh memory. Document IDs use local incident numbers, so use separate banks per demo profile. Remote retention is independent of browser storage. Manual startup checks only for a configured URL. Advice cannot execute actions.

## Scope
This is a single-user prototype. Source labels and failure chains are reviewed manually. Log analysis uses four pattern families and extracts simple key=value fields. Redaction is best effort. Review and sanitize data before import. The map is an interactive projected 3D illustration of up to three services. Replay uses illustrative timing. The load simulator estimates average demand, independent of the sandbox execution rules. Related incidents share a problem or service. The graph counts identical ordered chains and does not infer causality. Warnings require two or more occurrences and an increase over the previous seven days. Exact text matches drive the compatibility rules. Knowledge gaps mean missing verified outcomes in a matching context. Manual verification is self-reported. Sample and simulated outcomes count in the learning metrics.

The four allowlisted actions change a numeric simulation in browser state. The server checks submitted evidence and approval but trusts the client. Keep it on loopback. No production access, live telemetry, authenticated approver identity, shared database or infrastructure commands are included.

## Checks
Run python test_server.py for API and mocked memory tests. Run node test-ui.cjs for browser-independent JavaScript checks.
