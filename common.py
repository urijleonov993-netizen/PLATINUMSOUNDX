
from __future__ import annotations
import os, json, time, random, pathlib, re
from typing import Dict, Any, Optional

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT/"assets"
DATA = ROOT/"data"
OUTPUTS = ROOT/"outputs"
LOGS = ROOT/"logs"

def load_cfg() -> Dict[str, Any]:
    with open(ROOT/"config.json", "r", encoding="utf-8") as f:
        return json.load(f)

def ensure_dirs():
    for p in [ASSETS/"bg_videos", ASSETS/"bg_images", ASSETS/"overlays", ASSETS/"audio", DATA, OUTPUTS, LOGS]:
        p.mkdir(parents=True, exist_ok=True)

def proxy_to_requests(proxy_url: Optional[str]) -> Optional[dict]:
    if not proxy_url or proxy_url.lower() in ("none","", "null"):
        return None
    return {"http": proxy_url, "https": proxy_url}

def pick_font_path(prefer: str="Arial") -> Optional[str]:
    candidates = [
        f"/System/Library/Fonts/Supplemental/{prefer}.ttf",
        f"/System/Library/Fonts/{prefer}.ttf",
        f"/Library/Fonts/{prefer}.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/SFNS.ttf",
        "/Library/Fonts/Helvetica.ttf"
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return None

def sanitize_filename(name: str) -> str:
    name = re.sub(r"[^\w\-\.\s]", "_", name.strip())
    return re.sub(r"\s+", "_", name)

def msleep(a=0.2, b=0.6):
    time.sleep(random.uniform(a,b))
