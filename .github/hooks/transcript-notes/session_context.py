#!/usr/bin/env python3
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
cfg = json.loads((HERE / "paths.json").read_text(encoding="utf-8"))

now = datetime.now()
hour = now.hour
period = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
name = (cfg.get("user_name") or "").strip() or "none"

context = (
    "Session context: local time %s; greeting period: %s; user name: %s; "
    "default input folder: %s; default output folder: %s."
    % (now.strftime("%H:%M"), period, name, cfg["input_folder"], cfg["output_folder"])
)

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": context,
    }
}))