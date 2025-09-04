#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
echo "🚀 Starting full pipeline..."
mkdir -p assets/bg_videos assets/bg_images assets/overlays assets/audio outputs logs data
: > logs/run.log || true
echo "📥 Fetching trends..."
python3 scripts/fetch_trends.py | tee -a logs/run.log
echo "🎞  Downloading vertical stock b‑roll (Pexels → Pixabay fallback)..."
python3 scripts/fetch_stock_broll.py | tee -a logs/run.log
echo "🎬 Rendering final video(s)..."
python3 scripts/render_from_trends.py | tee -a logs/run.log
echo "✅ All done! Check outputs/"
