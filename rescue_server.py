"""
Dream-1 LATTICE-C2 Tactical Rescue Commander — Local FastAPI Harness Server
---------------------------------------------------------------------------
1-click MOCK <-> LIVE toggle in the UI!
Run:
  source ~/dream-env/bin/activate
  pip install -r requirements.txt
  uvicorn rescue_server:app --host 127.0.0.1 --port 8095 --reload
"""
from __future__ import annotations

import asyncio
import json
import os
import signal
import time
from typing import Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
import uvicorn

DREAM_CONFIG = os.path.expanduser(os.getenv("DREAM_CONFIG", "~/my_robot/my_robot.yaml"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TIMEOUT_SEC = float(os.getenv("RESCUE_TIMEOUT_SEC", "18.0"))

app = FastAPI(title="Dream-1 LATTICE-C2 Tactical Rescue Server")


class HarnessState:
    def __init__(self) -> None:
        self.mock_mode: bool = os.getenv("MOCK_MODE", "true").lower() == "true"
        self.busy: bool = False
        self.estopped: bool = False
        self.active_prompt: Optional[str] = None
        self.started_at: float = 0.0
        self.proc: Optional[asyncio.subprocess.Process] = None


harness = HarnessState()


class ModeRequest(BaseModel):
    mock_mode: bool


class DispatchRequest(BaseModel):
    commander_text: str
    dream_prompt: str
    sector_id: str = "A"
    pin_nx: Optional[float] = None
    pin_ny: Optional[float] = None


class ParseRequest(BaseModel):
    commander_text: str
    sectors: list[dict[str, Any]]


async def _kill_proc() -> None:
    if harness.proc and harness.proc.returncode is None:
        try:
            harness.proc.send_signal(signal.SIGINT)
            await asyncio.wait_for(harness.proc.wait(), timeout=2.0)
        except Exception:
            try:
                harness.proc.kill()
            except Exception:
                pass
    harness.proc = None


async def _run_dream_policy(prompt: str) -> dict:
    if harness.mock_mode:
        for _ in range(25):
            if harness.estopped:
                return {"status": "estopped", "mode": "MOCK", "prompt": prompt}
            await asyncio.sleep(0.1)
        return {"status": "completed", "mode": "MOCK", "prompt": prompt}

    # LIVE ROBOT MODE: calls dreamcli robot run against DREAM_CONFIG
    if not os.path.exists(DREAM_CONFIG):
        fallback_cfg = os.path.expanduser("~/.dreamlabs/station.yaml")
        cfg_path = fallback_cfg if os.path.exists(fallback_cfg) else DREAM_CONFIG
    else:
        cfg_path = DREAM_CONFIG

    cmd = ["dreamcli", "robot", "run", "--config", cfg_path, "--task", prompt]
    harness.proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await asyncio.wait_for(harness.proc.communicate(), timeout=TIMEOUT_SEC)
        return {
            "status": "completed" if harness.proc.returncode == 0 else "error",
            "mode": "LIVE",
            "config": cfg_path,
            "prompt": prompt,
            "returncode": harness.proc.returncode,
            "stdout": stdout.decode(errors="ignore")[-400:],
            "stderr": stderr.decode(errors="ignore")[-400:],
        }
    except asyncio.TimeoutError:
        await _kill_proc()
        return {"status": "timeout_cut", "mode": "LIVE", "prompt": prompt, "timeout_sec": TIMEOUT_SEC}


@app.get("/")
async def serve_ui():
    ui_path = os.path.join(os.path.dirname(__file__), "rescue_ui.html")
    return FileResponse(ui_path)


@app.get("/api/status")
async def get_status():
    return {
        "mock_mode": harness.mock_mode,
        "busy": harness.busy,
        "estopped": harness.estopped,
        "active_prompt": harness.active_prompt,
        "dream_config": DREAM_CONFIG,
        "timeout_sec": TIMEOUT_SEC,
        "gemini_enabled": bool(GEMINI_API_KEY),
    }


@app.post("/api/mode")
async def set_mode(req: ModeRequest):
    if harness.busy:
        raise HTTPException(status_code=409, detail="Cannot switch mode while robot is active.")
    harness.mock_mode = req.mock_mode
    return {"mock_mode": harness.mock_mode}


@app.post("/api/parse")
async def parse_with_gemini(req: ParseRequest):
    if not GEMINI_API_KEY:
        return {"used_gemini": False}
    try:
        from google import genai  # type: ignore

        client = genai.Client(api_key=GEMINI_API_KEY)
        sys_prompt = (
            "You are a tactical rescue dispatcher for Dream-1. Given sectors JSON and commander speech, "
            'return strict JSON: {"sector_id":"A|B|C","dream_prompt":"Pick up the <nameEn> and put it in the green safe zone","reason":"<short Korean reason>"}'
        )
        resp = client.models.generate_content(
            model="gemini-4-neon",
            contents=f"{sys_prompt}\n\nSectors: {json.dumps(req.sectors, ensure_ascii=False)}\nCommander: {req.commander_text}",
        )
        text = (resp.text or "").strip().strip("`").replace("json\n", "", 1)
        return {"used_gemini": True, **json.loads(text)}
    except Exception as exc:
        return {"used_gemini": False, "error": str(exc)}


@app.post("/api/dispatch")
async def dispatch_rescue(req: DispatchRequest):
    if harness.busy:
        raise HTTPException(status_code=409, detail="Robot arm is busy (Busy Lock active).")
    harness.busy = True
    harness.estopped = False
    harness.active_prompt = req.dream_prompt
    harness.started_at = time.time()
    try:
        return await _run_dream_policy(req.dream_prompt)
    finally:
        harness.busy = False


@app.post("/api/estop")
async def trigger_estop():
    harness.estopped = True
    harness.busy = False
    await _kill_proc()
    return {"status": "estopped"}



@app.get("/api/robot_cam")
async def robot_cam_mjpeg(cam_index: int = 0):
    """Optional server-side OpenCV MJPEG stream of the robot's USB camera."""
    try:
        import cv2  # type: ignore
    except ImportError as exc:
        raise HTTPException(status_code=501, detail="opencv-python not installed") from exc

    cap = cv2.VideoCapture(cam_index)
    if not cap.isOpened():
        raise HTTPException(status_code=503, detail=f"Camera index {cam_index} unavailable")

    async def gen():
        try:
            while True:
                ok, frame = cap.read()
                if not ok:
                    await asyncio.sleep(0.05)
                    continue
                ok, jpg = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
                if ok:
                    yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg.tobytes() + b"\r\n")
                await asyncio.sleep(0.05)
        finally:
            cap.release()

    return StreamingResponse(gen(), media_type="multipart/x-mixed-replace; boundary=frame")


if __name__ == "__main__":
    print(f"[LATTICE-C2] Starting on http://127.0.0.1:8095 (MOCK_MODE={harness.mock_mode})")
    uvicorn.run(app, host="127.0.0.1", port=8095)
