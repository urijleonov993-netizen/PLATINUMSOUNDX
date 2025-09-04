
from __future__ import annotations
import json
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip, ImageClip, vfx
from scripts.common import ASSETS, DATA, OUTPUTS, ensure_dirs, load_cfg, pick_font_path

ensure_dirs()
cfg = load_cfg()
W, H = cfg["CANVAS"]["width"], cfg["CANVAS"]["height"]
FPS = cfg["CANVAS"]["fps"]
DEFAULT_DUR = float(cfg["CANVAS"]["duration"])

def load_audio_and_duration() -> Tuple[AudioFileClip, float]:
    audio_path = ASSETS/"audio"/"track_snippet.wav"
    if audio_path.exists():
        a = AudioFileClip(str(audio_path))
        return a, float(a.duration)
    return None, DEFAULT_DUR

def make_text_image(text: str, font_size: int, color: str="white"):
    font_path = pick_font_path(cfg["TEXT"].get("font","Arial"))
    try:
        font = ImageFont.truetype(font_path, font_size) if font_path else ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()
    tmp = Image.new("RGBA", (10,10), (0,0,0,0))
    draw = ImageDraw.Draw(tmp)
    w, h = draw.textbbox((0,0), text, font=font)[2:4]
    img = Image.new("RGBA", (w, h), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    draw.text((0,0), text, fill=color, font=font)
    return img

def center_crop_resize(clip: VideoFileClip, W: int, H: int) -> VideoFileClip:
    resized = clip.resize(height=H)
    if resized.w < W:
        resized = clip.resize(width=W)
    x_center, y_center = resized.w/2, resized.h/2
    return resized.crop(x_center=x_center, y_center=y_center, width=W, height=H)

bg_dir = ASSETS/"bg_videos"
bg_list = sorted([p for p in bg_dir.glob("*.mp4") if p.is_file()])
if not bg_list:
    raise RuntimeError("❌ Нет вертикальных видео в assets/bg_videos. Сначала запусти fetch_stock_broll.py")

trends = json.loads((DATA/"trends.json").read_text(encoding="utf-8"))
hashtags = []
for t in trends:
    if isinstance(t, dict) and t.get("hashtag"):
        hashtags.append(t["hashtag"])
hashtags = list(dict.fromkeys(hashtags))[:10]

audio_clip, audio_dur = load_audio_and_duration()
final_dur = audio_dur if audio_clip else DEFAULT_DUR

bg = VideoFileClip(str(bg_list[0]))
bg = center_crop_resize(bg, W, H).subclip(0, min(final_dur, bg.duration)).fx(vfx.speedx, 1.0)

layers = [bg.set_position(("center","center"))]

brand = cfg.get("BRANDING",{}).get("track_caption","Akira - Признание")
brand_size = int(cfg.get("BRANDING",{}).get("track_caption_size",36))
brand_margin = int(cfg.get("BRANDING",{}).get("track_caption_bottom_margin",40))
img = make_text_image(brand, brand_size, cfg["TEXT"].get("color","white"))
brand_clip = ImageClip(img, transparent=True).set_duration(final_dur).set_position(("center", H - img.height - brand_margin))
layers.append(brand_clip)

if hashtags:
    tag_line = " ".join(hashtags)
    tag_img = make_text_image(tag_line, 28, cfg["TEXT"].get("color","white"))
    tag_clip = ImageClip(tag_img, transparent=True).set_duration(final_dur).set_position((W - tag_img.width - 20, 20))
    layers.append(tag_clip)

comp = CompositeVideoClip(layers, size=(W,H)).set_fps(FPS)
if audio_clip:
    comp = comp.set_audio(audio_clip.set_duration(final_dur))

OUTPUTS.mkdir(parents=True, exist_ok=True)
out_path = OUTPUTS/"final_trend.mp4"
comp.write_videofile(str(out_path), fps=FPS, codec="libx264", audio_codec="aac", threads=4, preset="medium")
print(f"✅ Rendered -> {out_path}")
