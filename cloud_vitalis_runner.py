"""Vitalis Lab (@VitalisLabScience) — Autonomous $0 Cloud Runner."""

from __future__ import annotations

import argparse
import datetime
import json
import logging
import os
import random
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from topics_catalog import VITALIS_TOPICS
from vitalis_engine import (
    _call_gemini_json,
    build_synced_srt,
    build_vitalis_short_ass,
    fetch_biotech_cinema_clips,
    generate_long_biotech_script,
    generate_short_biotech_script,
    generate_vitalis_thumbnail,
    mix_biotech_audio,
    render_vitalis_video,
    synthesize_vitalis_voice,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("VitalisLab.Runner")

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "brain" / "state.json"
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"used_titles": [], "total_published": 0}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _pick_topic(state: Dict[str, Any], forced: str = "") -> Dict[str, str]:
    if forced:
        return {"pillar": "brain_science", "title": forced, "hook": "Evidence-based human biology."}
    used = {u.lower().strip() for u in state.get("used_titles", [])}
    fresh = [t for t in VITALIS_TOPICS if t["title"].lower().strip() not in used]
    if fresh:
        try:
            gb_p = ROOT / "brain" / "growth_brain.json"
            if gb_p.is_file():
                rec = json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
                win = {w.lower() for s in (rec.get("topics_to_double_down") or []) for w in re.findall(r"[a-zA-Z]{4,}", str(s))}
                bad = {w.lower() for s in (rec.get("angles_to_avoid") or []) for w in re.findall(r"[a-zA-Z]{4,}", str(s))}
                if win or bad:
                    scored = []
                    for item in fresh:
                        tw = {w.lower() for w in re.findall(r"[a-zA-Z]{4,}", f"{item['title']} {item['pillar']} {item['hook']}")}
                        scored.append((max(0.2, 1.0 + 2.2 * len(tw & win) - 0.8 * len(tw & bad)), item))
                    scored.sort(key=lambda x: x[0], reverse=True)
                    top = scored[:5]
                    return random.choices([x[1] for x in top], weights=[x[0] for x in top], k=1)[0]
        except Exception:
            pass
        return random.choice(fresh)
    try:
        gen = _call_gemini_json(
            f"Generate 1 brand-new high-CTR English Biohacking / Longevity / Brain Science topic NOT in {list(used)[-20:]}. "
            f'Return JSON: {{"pillar": "brain_science", "title": "sharp title", "hook": "1 sentence science premise"}}',
            temperature=0.85,
        )
        if gen.get("title"):
            return gen
    except Exception:
        pass
    return random.choice(VITALIS_TOPICS)


def _compute_publish_at_iso(mode: str) -> Optional[str]:
    """Schedule premiere at peak US audience hour (Shorts: 16:30 UTC, Longs: 20:30 UTC)."""
    now = datetime.datetime.now(datetime.timezone.utc)
    hour, minute = (16, 30) if mode == "short" else (20, 30)
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if (target - now).total_seconds() < 900:
        return None
    return target.strftime("%Y-%m-%dT%H:%M:%SZ")


def _upload_to_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_path: Optional[Path] = None,
    privacy: str = "public",
    publish_at_iso: Optional[str] = None,
) -> str:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        logger.info("No OAuth token found; skipping upload.")
        return ""
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds)
    status_body: Dict[str, Any] = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True}
    if publish_at_iso and privacy == "public":
        status_body["privacyStatus"] = "private"
        status_body["publishAt"] = publish_at_iso
        logger.info("Scheduled peak-hour US premiere: %s", publish_at_iso)

    body = {
        "snippet": {
            "title": title[:98],
            "description": description[:4900],
            "tags": tags[:25],
            "categoryId": "28",  # Science & Technology
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status_body,
    }
    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp, fails = None, 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except Exception as exc:
            fails += 1
            if fails > 6:
                raise
            logger.warning("Upload retry %d: %s", fails, str(exc)[:100])
            time.sleep(5 * fails)

    vid = resp["id"]
    url = f"https://youtu.be/{vid}"
    logger.info("✅ Uploaded to YouTube: %s", url)
    if thumbnail_path and thumbnail_path.is_file():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg")).execute()
            logger.info("🖼️ Thumbnail applied.")
        except Exception as exc:
            logger.warning("Thumbnail skipped: %s", exc)
    return url


def _notify_telegram(title: str, url: str, mode: str, dur_min: float, podcast_url: str = "", publish_at_iso: Optional[str] = None) -> None:
    tok, cid = os.getenv("TELEGRAM_BOT_TOKEN", "").strip(), os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not tok or not cid:
        return
    sched = f"\n📅 Estreno pico EE. UU.: {publish_at_iso}" if publish_at_iso else ""
    tag = "🧬⚡ *VITALIS LAB — Longevity Deep Dive*" if mode == "long" else "🧬✨ *VITALIS LAB — Brain Science Short*"
    msg = f"{tag}\n\n🎬 *{title}*\n⏱️ Duración: {dur_min:.1f} min{sched}\n" + (f"🔗 YouTube: {url}\n" if url else "") + (f"🎙️ Podcast RSS (Spotify/Apple): {podcast_url}" if podcast_url else "")
    try:
        r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": msg, "parse_mode": "Markdown"}, timeout=25)
        if r.status_code != 200:
            requests.post(f"https://api.telegram.org/bot{tok}/sendMessage", json={"chat_id": cid, "text": msg.replace("*", "")}, timeout=25)
    except Exception as exc:
        logger.warning("Telegram error: %s", exc)


def main() -> None:
    parser = argparse.ArgumentParser(description="Vitalis Lab — $0 Autonomous Biohacking & Longevity Studio")
    parser.add_argument("--mode", choices=["long", "short"], default="short")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", type=str, default=os.getenv("YOUTUBE_PRIVACY", "public"))
    parser.add_argument("--publish-now", action="store_true", help="Skip peak-hour publishAt scheduling")
    args = parser.parse_args()

    publish_at_iso = None if (args.publish_now or args.privacy != "public") else _compute_publish_at_iso(args.mode)

    t0 = time.time()
    state = _load_state()
    topic = _pick_topic(state, forced=args.title)
    out_dir = ROOT / "output" / f"{args.mode}_{int(t0)}"
    out_dir.mkdir(parents=True, exist_ok=True)

    ai_ht = ""
    gb_p = ROOT / "brain" / "growth_brain.json"
    if gb_p.is_file():
        try:
            rec_ht = (json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}).get("recommended_hashtags") or []
            ai_ht = " " + " ".join(h if str(h).startswith("#") else f"#{h}" for h in rec_ht[:4])
        except Exception:
            pass

    if args.mode == "long":
        pkg = generate_long_biotech_script(topic)
        narration = "\n\n".join(c["narration"] for c in pkg["chapters"])
        voice_mp3 = synthesize_vitalis_voice(narration, out_dir / "voice.mp3", is_short=False)
        audio_m4a, total_dur, v_dur = mix_biotech_audio(voice_mp3, out_dir / "master.m4a")
        srt_file = build_synced_srt(narration, v_dur, out_dir / "subs.srt", words_per_line=7)
        ch_queries: List[str] = []
        for ch in pkg["chapters"]:
            if isinstance(ch.get("video_queries"), list):
                ch_queries.extend(str(q).strip() for q in ch["video_queries"] if str(q).strip())
        ch_queries.extend(pkg.get("video_queries") or [])
        clips = fetch_biotech_cinema_clips(ch_queries, topic.get("pillar", "brain_science"), out_dir / "clips", 1920, 1080, count=34)
        video_mp4, thumb_bg = render_vitalis_video(
            clips, audio_m4a, total_dur, out_dir / "vitalis_doc.mp4", srt_file, 1920, 1080, chapters=pkg["chapters"],
        )
        thumb_jpg = generate_vitalis_thumbnail(thumb_bg, pkg.get("thumbnail_headline") or "UPGRADE YOUR BIOLOGY", out_dir / "thumb.jpg")

        ch_lines = []
        ch_step = max(45, int(v_dur // max(1, len(pkg["chapters"]))))
        for ci, ch in enumerate(pkg["chapters"]):
            mm, ss = divmod(ci * ch_step, 60)
            ch_lines.append(f"{mm:02d}:{ss:02d} {ch.get('chapter_title', f'Part {ci+1}')}")

        yt_title = pkg.get("youtube_title") or topic["title"]
        yt_desc = (
            f"🧬 {pkg.get('description_intro', topic['hook'])}\n\n"
            f"📘 GET THE 30-DAY DOPAMINE, FOCUS & DEEP SLEEP PROTOCOL (Full PDF + Printable 30-Day Tracker):\n"
            f"👉 https://pablogon4.gumroad.com/l/30-day-dopamine-sleep-protocol\n\n"
            f"🎧 Listen on Spotify: https://open.spotify.com/show/7KIFTXyWJbOXed8b4ltzwm\n\n"
            f"⌚ Sleep trackers & longevity books (eBay): https://www.ebay.com/sch/i.html?_nkw=sleep+tracker+longevity+book&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=5338932253&customid=vitalis-lab&toolid=10001&mkevt=1\n\n"
            f"⏱️ CHAPTERS:\n" + "\n".join(ch_lines) + "\n\n"
            f"🔔 Subscribe to @VitalisLabScience for evidence-based longevity & neuroscience protocols.\n"
            f"(Educational content only — not medical advice.)\n\n"
            f"Disclosure: When you click on links to eBay in this description and make a purchase, this channel may earn a commission through the eBay Partner Network (at no extra cost to you).\n\n"
            f"#Biohacking #Longevity #Neuroscience #BrainScience #VitalisLab{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["biohacking", "longevity", "brain science", "neuroscience", "healthspan", "vitalis lab"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, thumb_jpg, privacy=args.privacy, publish_at_iso=publish_at_iso) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Long Longevity Video.")
        podcast_url = ""
        try:
            from podcast_publisher import publish_podcast_episode
            podcast_url = publish_podcast_episode(
                root_dir=ROOT,
                source_media=audio_m4a,
                title=yt_title,
                description=yt_desc,
                duration_sec=total_dur,
                youtube_url=yt_url,
                config={
                    "slug": "vitalis-lab",
                    "title": "Vitalis Lab — Longevity, Biohacking & Brain Science",
                    "author": "Vitalis Lab",
                    "description": "Evidence-based deep dives on longevity, neuroscience, dopamine, sleep optimization, and human biology protocols to upgrade your healthspan.",
                    "category": "Science",
                    "language": "en-us",
                    "email": "pablogonzalez1515@gmail.com",
                    "github_repo": "HeatoX/vitalis-lab-auto",
                    "pages_base": "https://heatox.github.io/vitalis-lab-auto",
                    "website": "https://www.youtube.com/@VitalisLabScience",
                },
            ) or ""
        except Exception as _pe:
            logger.warning("Podcast hook skipped: %s", _pe)
        _notify_telegram(yt_title, yt_url, "long", total_dur / 60.0, podcast_url=podcast_url, publish_at_iso=publish_at_iso)
    else:
        pkg = generate_short_biotech_script(topic)
        narration = pkg["narration"]
        hook_banner = pkg.get("hook_banner") or "BRAIN PROTOCOL"
        stat_badge = pkg.get("stat_badge") or ""
        protocol_steps = pkg.get("protocol_steps") or []
        voice_mp3 = synthesize_vitalis_voice(narration, out_dir / "voice_s.mp3", is_short=True)
        audio_m4a, total_dur, v_dur = mix_biotech_audio(voice_mp3, out_dir / "master_s.m4a", is_short=True)
        ass_file = build_vitalis_short_ass(
            narration, v_dur, out_dir / "subs_s.ass",
            hook_banner=hook_banner, stat_badge=stat_badge, protocol_steps=protocol_steps,
        )
        clips = fetch_biotech_cinema_clips(pkg.get("video_queries") or [], topic.get("pillar", "brain_science"), out_dir / "clips_s", 1080, 1920, count=16)
        video_mp4, _ = render_vitalis_video(clips, audio_m4a, total_dur, out_dir / "vitalis_short.mp4", ass_file, 1080, 1920)

        yt_title = pkg.get("youtube_title") or f"{topic['title'][:58]} #Biohacking #Shorts"
        if "#shorts" not in yt_title.lower():
            yt_title = f"{yt_title[:86]} #Shorts"
        yt_desc = (
            f"🧬 {pkg.get('description_intro', topic['hook'])}\n\n"
            f"📘 Get The 30-Day Dopamine, Focus & Deep Sleep Protocol (PDF + Printable Tracker):\n"
            f"👉 https://pablogon4.gumroad.com/l/30-day-dopamine-sleep-protocol\n\n"
            f"⚡ Full longevity & neuroscience protocols on @VitalisLabScience.\n\n"
            f"#Biohacking #Longevity #BrainScience #VitalisLab #Shorts{ai_ht}"
        )
        tags = list(dict.fromkeys((pkg.get("tags") or []) + ["biohacking", "longevity", "brain science", "vitalis lab", "shorts"]))
        yt_url = _upload_to_youtube(video_mp4, yt_title, yt_desc, tags, None, privacy=args.privacy, publish_at_iso=publish_at_iso) if args.upload_youtube else ""
        if args.upload_youtube and TOKEN_FILE.is_file() and not yt_url:
            raise RuntimeError("Failed uploading Science Short.")
        _notify_telegram(yt_title, yt_url, "short", total_dur / 60.0, publish_at_iso=publish_at_iso)

    state.setdefault("used_titles", []).append(topic["title"])
    state["total_published"] = int(state.get("total_published", 0)) + 1
    _save_state(state)
    logger.info("✨ Vitalis Lab %s complete in %.1fs", args.mode, time.time() - t0)


if __name__ == "__main__":
    main()
