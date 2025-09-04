
from __future__ import annotations
import json
from scripts.common import DATA, ensure_dirs, load_cfg

ensure_dirs()
cfg = load_cfg()
default = [{
    "template": "caption_only",
    "duration": cfg["CANVAS"]["duration"],
    "style": {"layout":"L2"},
    "hashtag":"#trend",
    "caption":"Сделай свой тренд прямо сейчас"
}]
target = DATA/"trends.json"
data = default
target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Saved {len(data)} trends -> {target}")
