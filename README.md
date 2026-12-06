# FloorCheck (team Test Sethu)

Voice and photo inspection helper for warehouse floor workers. Built for the Build with Google Gemini hackathon,
problem statement: Customer & frontline voice agents. **All data is made up.**

A worker shows a photo of an inbound box and says or types the purchase order (PO) number and count.
FloorCheck checks the box (sealed, label readable, no damage), compares the count with the PO through a read-only
lookup, says **ACCEPT**, **HOLD** or **NEEDS_SUPERVISOR**, and saves the record only after the worker says yes.

## What is here

| Folder | What it is | Status |
|---|---|---|
| `agent/floorcheck_agent` | Google ADK agent with two fixed tools (`check_po`, `save_inspection`) plus `list_inspections`. Deployed on Agent Runtime and registered in a Gemini Enterprise app. | Working: tested in the Agent Runtime playground and in the Gemini Enterprise chat with typed text |
| `web_app` | Small local web page: photo upload, browser dictation, spoken verdict, SQLite PO lookup, confirm-before-save. Standard library only. | Working in demo mode (4 tests pass). Gemini photo analysis is coded; see the notes below |

## Safety rules in the design

- Photo and speech are treated as data, never as instructions.
- The PO lookup is a fixed, read-only query. There is no free-form SQL.
- Not sure (no photo, unreadable, unknown PO) → `UNSURE` / `NEEDS_SUPERVISOR`, never a guess.
- Nothing is saved without an explicit confirmation, and the same record is not saved twice.

## Run the web app (no accounts needed)

    cd web_app
    python app.py          # open http://localhost:8000
    python -m unittest -v  # 4 tests

For photo analysis with Gemini, set `GEMINI_API_KEY` in your terminal (never in code), then start the app.
Without a key the app runs in demo mode and does **not** look at the photo; the screen says so.

## Deploy the agent (Google Cloud)

    pip install google-adk google-cloud-firestore
    adk deploy agent_engine --project=YOUR_PROJECT --region=us-central1 \
      --display_name=floorcheck agent/floorcheck_agent

Then, in the Google Cloud console: Gemini Enterprise → your app → Agents → Add agent → Custom agent via Agent Runtime,
and paste the Agent Runtime resource path.
The model `gemini-3.1-flash-lite` was reachable from the `global` location in our project, so `agent.py` sets
`GOOGLE_CLOUD_LOCATION=global` for the model call.

## Not built yet

Gemini Live streaming (continuous voice and camera), Hindi and Telugu speech, supervisor alerts, a production database.
Records are written to Firestore when it is available, otherwise kept in memory and logs.

## Secrets

No keys or credentials are in this repository. Do not commit any.
