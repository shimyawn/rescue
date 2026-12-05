# LATTICE-C2 // Dream-1 Tactical Rescue Commander

**Voice- and pinpoint-commanded tactical rescue robot powered by Dream-1** — built for **Ralphthon DayDream @muShenzhen (Dec 5, 2026)** on the **Seeed Studio reBot Arm B601-RS**.

## 1. Overview & Motivation

In hazardous disaster zones (active fires, collapsed structures, chemical spills), sending human responders is dangerous, while traditional teleoperation requires trained joystick operators and fragile custom code.

**LATTICE-C2** demonstrates a new Physical AI paradigm: **Human Commander → Natural Language / Map Pinpoint → Dream-1 (Vision-Language Manipulation) → Physical Robot Arm**. Any commander — with zero robotics experience — can inspect an aerial disaster feed, zoom into a sector, drop a precision waypoint pin or speak naturally (*"Rescue the survivor near the fire"*), and dispatch **Dream-1** to physically extract the trapped survivor to the safe zone (`LZ-ALPHA`).

## 2. Core Features

| Capability | What It Does | Why It Matters | 
| ----- | ----- | ----- | 
| **Defense C2 / MIL-STD-2525 HUD** | High-angle urban disaster drone view with NATO-inspired affiliation frames, animated fire & white-flag SOS assets, and realistic survivor tracking | Instant situational awareness for operators under pressure | 
| **2.3x Optical Sector Zoom & FLIR View** | Double-click any sector (or click `ZOOM`) for close-up inspection; toggle `EO-COLOR` ↔ `FLIR WHOT` thermal view | Lets commanders verify hazards before dispatching the arm | 
| **Precision Mouse Pinpoint + Voice Net** | Click anywhere on the map to drop a GPS pin (`PIN-01`) or speak via bilingual (EN/KR) Push-to-Talk voice recognition | Works even when target objects are ambiguous — combines spatial pinpointing with natural language | 
| **Dual-Feed Robot Eye (`Natural RGB`)** | Dedicated `ROBOT EYE // WRIST·SCENE CAM` panel shows the robot's live camera feed alongside the commander map | Keeps human situational awareness (thermal/HUD) separate from Dream-1's clean Natural RGB input | 
| **Production Safety Harness (`rescue_server.py`)** | 1-click `MOCK SIM` ↔ `LIVE ROBOT` (`dreamcli robot run`) toggle, single-task busy lock, 18s timeout guard, and instant `Esc` E-STOP | Prevents overlapping audience commands and guards against Dream-1 non-termination on a 48V high-torque arm | 

## 3. System Architecture

```
[Human Commander: Voice (EN/KR) or Map Pinpoint]
                      │
                      ▼
[LATTICE-C2 Web Console (rescue_ui.html)]  ◄──  Live USB/MJPEG Robot Eye Feed
                      │  POST /api/dispatch, /api/mode, /api/estop
                      ▼
[FastAPI Safety Harness (rescue_server.py)]
  ├── Optional Gemini 4 Neon intent parser (/api/parse)
  ├── Busy Lock + 18s Timeout Guard + Esc E-STOP Kill
  └── 1-Click Switch: MOCK SIM  ◄──►  LIVE ROBOT
                      │
                      ▼
[Dream-1 API via `dreamcli robot run` / `dreamcli example yam-mujoco`]
                      │
                      ▼
[Seeed Studio reBot Arm B601-RS (6+1 DoF, 2.5kg payload, 754mm reach)]

```

## 4. Quickstart (Judges & Reviewers)

### Option A — Instant Browser Demo (Zero Setup)

Open `index.html` directly in Chrome (or via GitHub Pages) to test the full interactive tactical simulator:

1. Click **`▶ AUTO SHOW`** for an automated 1-click mission walkthrough.

2. Double-click any sector (or click **`🔍 확대`**) to zoom `2.3x`, click next to a survivor to drop **`PIN-01`**, and click **`🎯 Extract at Pin`** (or press the mic button).

### Option B — Full Local Harness + Live Robot / MuJoCo Sim

```
# 1. Activate Python 3.12 environment & install dependencies
source ~/dream-env/bin/activate
pip install -r requirements.txt

# 2. Configure API key safely via environment variable (never commit .env)
cp .env.example .env
export DREAM_API_KEY="dl_live_your_key_here"
export DREAM_CONFIG="$HOME/.dreamlabs/station.yaml"

# 3. Launch local C2 server (runs on port 8095 to avoid conflict with dreamcli setup on 8092)
chmod +x run.sh && ./run.sh

```

Open **`http://127.0.0.1:8095/`** in Chrome, click **`▶ CAM ON`** to attach the robot's USB camera, and click **`MOCK SIM` → `LIVE ROBOT`** once your `--dry-run --view` check passes.

## 5. Testing Without Physical Hardware (Dream YAM Sim)

```
source ~/dream-env/bin/activate
export DREAM_API_KEY="dl_live_your_key_here"
dreamcli example yam-mujoco
# Example task: "Put the orange into the white bowl"

```

## 6. Security & Safety Notes

* **No hardcoded secrets**: `DREAM_API_KEY` and `GEMINI_API_KEY` are loaded exclusively from environment variables and excluded via `.gitignore`.

* **High-torque hardware safety**: Always keep hands clear of the 754mm reach envelope of the `reBot Arm B601-RS`, support the arm when torque is released, and use **`Esc`** or **`⛔ E-STOP`** to terminate `dreamcli` immediately.