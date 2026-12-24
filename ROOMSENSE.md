# RoomSense • Local development
This working subset uses ShelfGuard-AI main 0501538c9f0ff0203da3e0d86c20038ab5e63b80. It includes the backend, tests and RoomSense studio. The accompanying patch is for a separate full checkout only.

## Start on Windows
Extract the folder and open PowerShell there. With Python 3.13 installed, run:
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
Visit http://127.0.0.1:8000/ and try Find a desk spot, name the result and save a copy. Reload and select Load. For playback use a short dry spoken recording. API docs are at /docs. Run tests from the root with python -m pytest using the environment above. Optional tests/browser_smoke.py assumes Playwright and a clean test server on port 8787 with a separate empty SQLite database.

## Existing ShelfGuard checkout
On a new branch from the above revision, run git apply --check followed by git apply with the path to RoomSense.patch on both commands. The extracted folder is already updated. No patch is needed there.

The existing app reads DATABASE_URL and defaults to shelfguard.db. Startup creates missing tables including roomsense_layouts. No inventory records are migrated. Local single-user only, no account isolation. Audio never enters layout requests.

## Evidence and limits
The fixed-size isometric editor uses a Sabine estimate and simplified first reflections. Baseline input is manual. Playback is illustrative. Measured comparisons are a separate room. No trained predictor. See research/README.txt for exploratory validation. Source 1 of six Motus layouts, first spherical harmonic channel, trimmed and normalized, adapted from Götz, Schlecht & Pulkki (2021) https://zenodo.org/records/4923187 under https://creativecommons.org/licenses/by/4.0/.
