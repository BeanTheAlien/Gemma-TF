import io
import time
from typing import Literal

import keyboard
import mss
import ollama
import pydirectinput
import pygetwindow as gw
from mss.base import MSS
from PIL import Image
from pydantic import BaseModel, Field

# --- Configuration ---
MODEL_NAME = "qwen3-vl:8b"  # Or "gemma4:12b"
WINDOW_TITLE = "Team Fortress 2"
CAPTURE_RES = (768, 432)  # Downscaled resolution for fast VLM token processing
KILL_SWITCH_KEY = "f12"

# Disable pydirectinput's built-in 0.1s pause between calls for faster execution
pydirectinput.PAUSE = 0.01

SYSTEM_PROMPT = """
You are an AI playing Team Fortress 2. Analyze the current first-person screenshot and output the best immediate tactical action in JSON.
- Look for enemies, health/ammo packs, control points, payloads, or walls/obstacles.
- Keep movements decisive and turn toward threats or objectives.
- Only fire if an enemy is visible and roughly centered, or if spy-checking.
"""


# --- 1. Pydantic Schema for Strict JSON Output ---
class TF2Action(BaseModel):
    reasoning: str = Field(
        description="Brief 5-10 word summary of what is on screen."
    )
    move: Literal["w", "a", "s", "d", "none"] = Field(
        description="Primary WASD movement key to hold."
    )
    turn: Literal["left_large", "left_small", "center", "right_small", "right_large"] = Field(
        description="Horizontal camera turn direction."
    )
    jump: bool = Field(description="Whether to jump.")
    crouch: bool = Field(description="Whether to crouch.")
    primary_fire: bool = Field(description="Whether to left-click attack.")
    weapon_slot: Literal["keep", "1", "2", "3"] = Field(
        description="Switch weapon slot or keep current."
    )


# --- 2. Window & Screen Capture ---
def get_tf2_region() -> dict:
    windows = gw.getWindowsWithTitle(WINDOW_TITLE)
    if not windows:
        raise RuntimeError(f"Could not find window titled '{WINDOW_TITLE}'. Is TF2 running?")
    win = windows[0]
    return {"top": win.top, "left": win.left, "width": win.width, "height": win.height}


def capture_frame_bytes(sct: MSS, region: dict) -> bytes:
    screenshot = sct.grab(region)
    img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
    img = img.resize(CAPTURE_RES, Image.Resampling.BILINEAR)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return buf.getvalue()


# --- 3. DirectInput Action Mapper ---
TURN_DELTAS = {
    "left_large": -350,
    "left_small": -120,
    "center": 0,
    "right_small": 120,
    "right_large": 350,
}

active_move_key: str | None = None


def release_all_inputs():
    """Safely release all held keys and mouse buttons."""
    global active_move_key
    for key in ["w", "a", "s", "d", "ctrl"]:
        pydirectinput.keyUp(key)
    pydirectinput.mouseUp(button="left")
    active_move_key = None


def execute_action(action: TF2Action):
    global active_move_key

    # Handle WASD movement smoothly (only change keys when direction changes)
    if action.move != active_move_key:
        if active_move_key and active_move_key != "none":
            pydirectinput.keyUp(active_move_key)
        if action.move != "none":
            pydirectinput.keyDown(action.move)
        active_move_key = action.move

    # Handle camera turn (requires m_rawinput 0 in TF2)
    dx = TURN_DELTAS[action.turn]
    if dx != 0:
        pydirectinput.moveRel(dx, 0, relative=True)

    # Handle jump & crouch
    if action.jump:
        pydirectinput.press("space")

    if action.crouch:
        pydirectinput.keyDown("ctrl")
    else:
        pydirectinput.keyUp("ctrl")

    # Handle weapon switch
    if action.weapon_slot != "keep":
        pydirectinput.press(action.weapon_slot)

    # Handle primary fire
    if action.primary_fire:
        pydirectinput.mouseDown(button="left")
    else:
        pydirectinput.mouseUp(button="left")


# --- 4. Main Control Loop with Kill Switch ---
def main():
    running = True

    def stop_agent():
        nonlocal running
        print(f"\n[{KILL_SWITCH_KEY.upper()}] Kill switch triggered! Stopping agent...")
        running = False

    keyboard.add_hotkey(KILL_SWITCH_KEY, stop_agent)

    print(f"Locating '{WINDOW_TITLE}' window...")
    region = get_tf2_region()
    print(f"Found TF2 at {region}. Press {KILL_SWITCH_KEY.upper()} at any time to stop.")
    print("Starting in 3 seconds—click inside the TF2 window now!")
    time.sleep(3)

    with mss.mss() as sct:
        try:
            while running:
                t0 = time.perf_counter()

                # 1. Grab frame
                frame_bytes = capture_frame_bytes(sct, region)

                # 2. Query Ollama with Pydantic JSON schema
                response = ollama.chat(
                    model=MODEL_NAME,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": "Decide the next action.",
                            "images": [frame_bytes],
                        },
                    ],
                    format=TF2Action.model_json_schema(),
                    options={"temperature": 0},
                )

                # 3. Validate JSON and inject OS inputs
                content = response.message.content
                if content is None:
                    raise ValueError("Ollama returned an empty response.")
                action = TF2Action.model_validate_json(content)
                execute_action(action)

                latency_ms = (time.perf_counter() - t0) * 1000
                print(
                    f"[{latency_ms:5.0f} ms] Move: {action.move:<4} | "
                    f"Turn: {action.turn:<11} | Fire: {str(action.primary_fire):<5} | "
                    f"{action.reasoning}"
                )

        finally:
            release_all_inputs()
            print("All keys released. Agent exited cleanly.")


if __name__ == "__main__":
    main()