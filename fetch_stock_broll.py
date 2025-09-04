
from __future__ import annotations
import json, pathlib, requests
from typing import List
from tqdm import tqdm
from scripts.common import ASSETS, DATA, ensure_dirs, load_cfg, proxy_to_requests, sanitize_filename, msleep

ensure_dirs()
cfg = load_cfg()
PROXIES = proxy_to_requests(cfg.get("PROXY"))
TIMEOUT = 30

def pexels_search_videos(api_key: str, query: str, per_page: int=10) -> List[str]:
    url = "https://api.pexels.com/videos/search"
    params = {"query": query, "per_page": per_page, "orientation": "portrait", "size": "large"}
    headers = {"Authorization": api_key}
    r = requests.get(url, params=params, headers=headers, proxies=PROXIES, timeout=TIMEOUT)
    r.raise_for_status()
    data = r.json()
    out = []
    for v in data.get("videos", []):
        files = v.get("video_files", [])
        files = sorted(files, key=lambda x: x.get("width",0)*x.get("height",0), reverse=True)
        for f in files:
            link = f.get("link","" )
            if link:
                out.append(link)
                break
    return out

def pixabay_search_videos(api_key: str, query: str, per_page: int=10) -> List[str]:
    url = "https://pixabay.com/api/videos/"
    params = {"key": api_key, "q": query, "per_page": per_page, "video_type": "film", "safesearch": "true"}
    r = requests.get(url, params=params, proxies=PROXIES, timeout=TIMEOUT)
    r.raise_for_status()
    data = r.json()
    out = []
    for h in data.get("hits", []):
        vids = h.get("videos", {})
        for k in ("large","medium","small"):
            if k in vids and vids[k].get("url"): out.append(vids[k]["url"]); break
    return out

def download_file(url: str, dst: pathlib.Path):
    with requests.get(url, stream=True, proxies=PROXIES, timeout=TIMEOUT) as r:
        r.raise_for_status()
        with open(dst, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk: f.write(chunk)

def main():
    trends = json.loads((DATA/"trends.json").read_text(encoding="utf-8"))
    queries = set(cfg.get("BROLL_QUERY", []))
    for t in trends:
        if isinstance(t, dict):
            if t.get("hashtag"): queries.add(t["hashtag"].lstrip("#"))
            if t.get("caption"): queries.add(t["caption"])
    if not queries:
        queries = {"city night","people walking"}

    saved = 0
    for q in tqdm(list(queries), desc="🔎 Fetching b‑roll"):
        urls = []
        try:
            urls = pexels_search_videos(cfg["PEXELS_API_KEY"], q, per_page=10)
        except Exception as e:
            print(f"⚠️ Pexels error for '{q}': {e}")
        msleep()
        if not urls:
            try:
                urls = pixabay_search_videos(cfg["PIXABAY_API_KEY"], q, per_page=10)
            except Exception as e:
                print(f"⚠️ Pixabay error for '{q}': {e}")
        for i, u in enumerate(urls[:2]):
            name = sanitize_filename(f"{q}_{i}.mp4")
            dst = ASSETS/"bg_videos"/name
            if dst.exists(): continue
            try:
                download_file(u, dst); saved += 1
            except Exception as e:
                print(f"⚠️ Download failed {u}: {e}")
        msleep()
    print(f"✅ Downloaded/kept {saved} files into {ASSETS/'bg_videos'}")

if __name__ == "__main__": main()
