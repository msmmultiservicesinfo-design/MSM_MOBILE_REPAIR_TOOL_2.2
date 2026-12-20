"""Paths writable by the current Windows user, including PyInstaller builds."""
from pathlib import Path
import os
import sys

APP_NAME = "MSM Mobile Repair Tool"

def user_data_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
    if base:
        path = Path(base) / "MSM" / "MobileRepairTool"
    else:
        path = Path.home() / ".msm" / "MobileRepairTool"
    path.mkdir(parents=True, exist_ok=True)
    return path
