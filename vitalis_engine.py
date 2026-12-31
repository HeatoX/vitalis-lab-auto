"""Vitalis Lab — 1080p Cinema-Grade $0 Longevity, Biohacking & Brain Science Engine."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import random
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

logger = logging.getLogger("VitalisLab.Engine")
ROOT = Path(__file__).resolve().parent

PILLAR_QUERIES = {
    "metabolism": ["healthy food close up", "laboratory science glass", "morning sunlight kitchen", "running outdoors sunrise", "water glass light"],
    "sleep_science": ["sleeping peaceful dark room", "night sky stars calm", "coffee pouring slow motion", "bedroom morning sunlight", "ocean waves calm twilight"],
    "dopamine": ["brain neural light abstract", "person focus working desk", "sunrise nature trail", "meditation calm morning", "city morning light"],
    "longevity": ["dna science laboratory", "athlete running nature", "forest sunlight mist", "cold water ocean", "microscope cells biology"],
    "brain_science": ["neuron abstract science", "person thinking window", "walking park sunlight", "ice water splash", "laboratory microscope dark"],
}


def _load_growth_directives() -> str:
    gb_p = ROOT / "brain" / "growth_brain.json"
    if not gb_p.is_file():
        return ""
    try:
        rec = json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
        if not rec:
            return ""
        return (
            "\nDAILY AUDIENCE INTELLIGENCE (APPLY TO TITLE, THUMBNAIL & HOOK):\n"
            f"- Winning title formulas: {rec.get('winning_title_formulas', [])}\n"
            f"- Thumbnail CTR guidelines: {rec.get('thumbnail_guidelines', [])}\n"
            f"- Topics to double down on: {rec.get('topics_to_double_down', [])}\n"
            f"- Angles to avoid: {rec.get('angles_to_avoid', [])}\n"
        )
    except Exception:
        return ""


def _call_gemini_json(prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
    keys = [os.getenv(k, "").strip() for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3")]
    keys = [k for k in dict.fromkeys(keys) if k]
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY configured.")

    from google import genai
    from google.genai import types

    last_err: Optional[Exception] = None
    for round_idx in range(3):
        for model_id in ("gemini-flash-latest", "gemini-flash-lite-latest"):
            for key in keys:
                try:
                    client = genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=45_000))
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(temperature=temperature, response_mime_type="application/json"),
                    )
                    txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", (getattr(resp, "text", "") or "").strip(), flags=re.I)
                    if txt:
                        return json.loads(txt)
                except Exception as exc:
                    last_err = exc
                    logger.warning("Gemini (%s, r%d) error: %s", model_id, round_idx + 1, str(exc)[:110])
                    if "404" in str(exc):
                        break
        if round_idx < 2:
            time.sleep(15 * (round_idx + 1))
    raise RuntimeError(f"Gemini JSON failed: {last_err}")


def generate_long_biotech_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead science writer for 'Vitalis Lab', a prestigious English YouTube channel on Longevity, Biohacking, and Brain Science (style: Huberman Lab meets Veritasium & Netflix Explained).
Write an engaging, evidence-based, high-retention 8-to-10-minute deep dive about:
TOPIC: "{topic['title']}"
CORE SCIENCE: "{topic['hook']}"
{gb}
RULES:
1. COLD OPEN (first 25s): Start immediately with a shocking biological fact or timeline. NO "Hey guys".
2. STRUCTURE: 5 crisp, escalating chapters (The Hidden Mechanism, What Happens Hour by Hour / Day by Day, The Clinical Evidence, Common Mistakes, The Practical Protocol). Each chapter MUST be 260 to 320 words (~1,350-1,550 words total = 8-10 min spoken).
3. TONE: Clear, authoritative, calm, scientifically accurate, easy to understand, zero medical hype or fake cures.
4. VISUAL QUERIES: 8 short 2-3 word English stock-footage queries (biology, sunlight, sleep, running, brain, laboratory, coffee, nature).

Return ONLY valid JSON:
{{
  "youtube_title": "High-CTR English science/longevity title (max 74 chars)",
  "thumbnail_headline": "BOLD 2-4 WORD HOOK (e.g. '14 DAYS NO SUGAR')",
  "description_intro": "2 clear science sentences summarizing the protocol.",
  "tags": ["15 high-RPM English longevity & neuroscience SEO tags"],
  "video_queries": ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8"],
  "chapters": [{{"chapter_title": "1. ...", "narration": "260-320 words..."}}]
}}"""
    data = _call_gemini_json(prompt, temperature=0.7)
    if not data.get("chapters") or len(data["chapters"]) < 4:
        raise RuntimeError("Gemini returned insufficient chapters.")
    return data


def generate_short_biotech_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead viral Short writer for 'Vitalis Lab' (English Longevity, Biohacking & Neuroscience — Huberman Lab meets Veritasium).
Write a viral, save-worthy 48-second vertical YouTube Short (9:16) on:
TOPIC: "{topic['title']}"
SCIENCE PREMISE: "{topic['hook']}"
{gb}
VIRAL 500K+ VIEW SCIENCE SHORT RULES (STRICT):
1. 0.0-TO-1.5 SECOND SHOCK HOOK: The VERY FIRST sentence (7 to 11 words MAX) MUST be a counter-intuitive biological alert or hard number — e.g.:
   - "Stop drinking coffee in the first ninety minutes after waking up."
   - "One two-minute breathing pattern drops cortisol faster than meditation."
   - "Your brain flushes toxic proteins only during one specific sleep window."
   NO slow intros, NO "Did you know", NO "Today we'll talk about".
2. MID-VIDEO MECHANISM TWIST (~second 20): Include a crisp pivot like "Here is what actually happens inside your brain..."
3. LENGTH: Exact spoken narration of 115 to 132 words in English (46-52 seconds spoken — dense, zero filler, 1 concrete actionable protocol viewers will save & share).
4. HOOK BANNER: 3 to 5 UPPERCASE clinical power words for the 2.6-second top banner (e.g. "90-MINUTE CAFFEINE RULE", "RESET YOUR DOPAMINE", "DEEP SLEEP PROTOCOL").
5. VISUAL QUERIES: 7 short 2-3 word vertical science/lifestyle stock queries (brain neuron, morning sunlight, athlete running, coffee slow motion, laboratory microscope, cold water, peaceful sleep).

Return ONLY valid JSON:
{{
  "youtube_title": "Sharp viral English science Short title (max 58 chars) #Biohacking #Shorts",
  "hook_banner": "3 TO 5 UPPERCASE POWER WORDS",
  "description_intro": "1-2 clear sentences.",
  "tags": ["10 English longevity/neuroscience SEO tags"],
  "narration": "115-132 words of crisp continuous narration...",
  "video_queries": ["q1", "q2", "q3", "q4", "q5", "q6", "q7"]
}}"""
    data = _call_gemini_json(prompt, temperature=0.74)
    if not data.get("narration"):
        raise RuntimeError("Gemini returned empty Short narration.")
    return data


def _clean_tts(text: str) -> str:
    txt = re.sub(r"\[[^\]]*\]", " ", text).replace("*", "").replace("#", "")
    return re.sub(r"\s+", " ", txt).strip()


async def _edge_tts_save(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await asyncio.wait_for(comm.save(str(out_mp3)), timeout=180)


def synthesize_vitalis_voice(text: str, out_mp3: Path, is_short: bool = False) -> Path:
    clean = _clean_tts(text)
    voice = "en-US-AndrewMultilingualNeural" if is_short else "en-US-BrianMultilingualNeural"
    rate = "+2%" if is_short else "-2%"
    pitch = "-2Hz"

    sentences = re.split(r"(?<=[.!?])\s+", clean)
    chunks: List[str] = []
    buf = ""
    for s in sentences:
        if len(buf) + len(s) + 1 > 2000 and buf:
            chunks.append(buf.strip())
            buf = s
        else:
            buf = f"{buf} {s}".strip()
    if buf:
        chunks.append(buf.strip())

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    parts: List[Path] = []
    for idx, ch in enumerate(chunks, 1):
        p = out_mp3.parent / f"_tts_{idx:02d}.mp3"
        ok = False
        for attempt in range(3):
            try:
                v_use = voice if attempt == 0 else ("en-GB-RyanNeural" if attempt == 1 else "en-US-ChristopherNeural")
                asyncio.run(_edge_tts_save(ch, p, v_use, rate, pitch))
                if p.is_file() and p.stat().st_size > 2000:
                    ok = True
                    break
            except Exception as exc:
                logger.warning("TTS chunk %d attempt %d error: %s", idx, attempt + 1, exc)
                time.sleep(2)
        if not ok:
            raise RuntimeError(f"Edge-TTS failed on chunk {idx}")
        parts.append(p)

    if len(parts) == 1:
        parts[0].replace(out_mp3)
    else:
        ct = out_mp3.parent / "_tts_concat.txt"
        ct.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in parts), encoding="utf-8")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(ct), "-c", "copy", str(out_mp3)], check=True)
        for p in parts:
            p.unlink(missing_ok=True)
        ct.unlink(missing_ok=True)
    return out_mp3


def _probe_duration(p: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
            text=True,
        ).strip()
        or 0.0
    )


def mix_biotech_audio(voice_mp3: Path, out_m4a: Path, is_short: bool = False) -> Tuple[Path, float, float]:
    """Crisp broadcast science voice + futuristic ambient harmonic bed (-14 LUFS).
    For Shorts: instant 80ms vocal entry + clean biotech sub-pulse on frame 1."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + (1.2 if is_short else 2.2)
    fade_out = 1.3 if is_short else 2.5
    fade_st = max(1.0, total_dur - fade_out)
    delay_ms = 80 if is_short else 350

    if is_short:
        fc = (
            f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},"
            f"equalizer=f=130:t=q:w=1.2:g=2.6,equalizer=f=3500:t=q:w=1.4:g=2.4[v];"
            f"sine=frequency=65:sample_rate=44100:duration=0.85,volume=0.20,lowpass=f=150,afade=t=in:st=0:d=0.02,afade=t=out:st=0.10:d=0.72[hit];"
            f"sine=frequency=110:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.28:d=0.40,volume=0.025,lowpass=f=220,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={fade_st:.2f}:d={fade_out}[pad1];"
            f"sine=frequency=164.81:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.19:d=0.45,volume=0.017,lowpass=f=280,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_st:.2f}:d={fade_out}[pad2];"
            f"[v][hit][pad1][pad2]amix=inputs=4:duration=first:dropout_transition=2,"
            f"loudnorm=I=-14:TP=-1.2:LRA=7[aout]"
        )
    else:
        fc = (
            f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},"
            f"equalizer=f=130:t=q:w=1.2:g=2.2,equalizer=f=3500:t=q:w=1.4:g=2.0[v];"
            f"sine=frequency=110:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.22:d=0.40,volume=0.022,lowpass=f=220,"
            f"afade=t=in:st=0:d=2,afade=t=out:st={fade_st:.2f}:d=2.5[pad1];"
            f"sine=frequency=164.81:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.16:d=0.45,volume=0.015,lowpass=f=280,"
            f"afade=t=in:st=0:d=2.5,afade=t=out:st={fade_st:.2f}:d=2.5[pad2];"
            f"[v][pad1][pad2]amix=inputs=3:duration=first:dropout_transition=2,"
            f"loudnorm=I=-14:TP=-1.5:LRA=8[aout]"
        )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(voice_mp3),
            "-filter_complex", fc,
            "-map", "[aout]",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{total_dur:.2f}",
            str(out_m4a),
        ],
        check=True,
    )
    return out_m4a, total_dur, v_dur


def build_vitalis_short_ass(text: str, voice_dur: float, out_ass: Path, hook_banner: str = "") -> Path:
    """Pro 1080x1920 centered Biotech-Emerald (#10E8B8) & Pure-White word-pop ASS captions for Vitalis Lab Shorts."""
    words = _clean_tts(text).split()
    if not words:
        return out_ass

    groups: List[List[str]] = []
    i = 0
    while i < len(words):
        chunk = words[i : i + 3]
        if len(chunk) == 3 and sum(len(w) for w in chunk) > 19:
            chunk = words[i : i + 2]
        groups.append(chunk)
        i += len(chunk)

    def _w_weight(w: str) -> float:
        return max(2.5, len(w) + (5.5 if w.endswith((".", "!", "?")) else 0.0) + (2.5 if w.endswith((",", ";", "—")) else 0.0))

    total_w = float(sum(_w_weight(w) for g in groups for w in g)) or 1.0
    usable = max(3.0, voice_dur - 0.15)

    def _ass_ts(sec: float) -> str:
        sec = max(0.0, sec)
        cs = int(round((sec - int(sec)) * 100))
        if cs >= 100:
            sec += 1
            cs = 0
        s = int(sec)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    def _esc(s: str) -> str:
        return s.replace("\\", "").replace("{", "(").replace("}", ")")

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n"
        "ScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: BioCap,DejaVu Sans,68,&H00FFFFFF,&H00FFFFFF,&H00060B12,&H96000000,-1,0,0,0,100,100,1.4,0,1,5.2,3,5,70,70,0,1\n"
        # Biotech Emerald #10E8B8 -> ASS BGR &H00B8E810
        "Style: BioHook,DejaVu Sans,54,&H00B8E810,&H00B8E810,&H00060E16,&HC8060E16,-1,0,0,0,100,100,2.2,0,3,12,0,8,60,60,340,1\n"
        "Style: BrandTag,DejaVu Sans,28,&H00E0FFF8,&H00E0FFF8,&H00060E16,&H80000000,-1,0,0,0,100,100,4.0,0,1,2.2,1,8,60,60,280,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = [f"Dialogue: 1,0:00:00.00,{_ass_ts(voice_dur + 1.0)},BrandTag,,0,0,0,,VITALIS LAB"]
    clean_banner = _esc((hook_banner or "").upper().strip()[:32])
    if clean_banner:
        events.append(
            f"Dialogue: 2,0:00:00.00,0:00:02.60,BioHook,,0,0,0,,"
            f"{{\\fad(120,280)\\t(0,180,\\fscx105\\fscy105)\\t(180,350,\\fscx100\\fscy100)}}{clean_banner}"
        )

    cur = 0.08
    for g in groups:
        g_durs = [usable * (_w_weight(w) / total_w) for w in g]
        for active_idx, w_dur in enumerate(g_durs):
            st = cur
            en = cur + max(0.14, w_dur)
            rendered = []
            for j, w in enumerate(g):
                uw = _esc(w.upper())
                if j == active_idx:
                    rendered.append(f"{{\\c&H00B8E810&\\fscx108\\fscy108}}{uw}{{\\c&H00FFFFFF&\\fscx100\\fscy100}}")
                else:
                    rendered.append(uw)
            events.append(f"Dialogue: 3,{_ass_ts(st)},{_ass_ts(en)},BioCap,,0,0,0,,{' '.join(rendered)}")
            cur = en

    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def build_synced_srt(text: str, voice_dur: float, out_srt: Path, words_per_line: int = 6) -> Path:
    words = _clean_tts(text).split()
    lines = [" ".join(words[i : i + words_per_line]) for i in range(0, len(words), words_per_line)]
    if not lines:
        return out_srt
    weights = [max(5, len(ln) + ln.count(".") * 6 + ln.count(",") * 3) for ln in lines]
    total_w = float(sum(weights))
    usable = max(3.0, voice_dur - 0.3)

    def _ts(sec: float) -> str:
        sec = max(0.0, sec)
        ms = int(round((sec - int(sec)) * 1000))
        if ms >= 1000:
            sec += 1
            ms = 0
        s = int(sec)
        h, s = divmod(s, 3600)
        m, s = divmod(s, 60)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    cur = 0.35
    blocks = []
    for i, (ln, w) in enumerate(zip(lines, weights), 1):
        dt = usable * (w / total_w)
        blocks.append(f"{i}\n{_ts(cur)} --> {_ts(cur + max(0.45, dt - 0.04))}\n{ln}\n")
        cur += dt
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def fetch_biotech_cinema_clips(queries: List[str], pillar: str, out_dir: Path, width: int, height: int, count: int = 10) -> List[Path]:
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        raise RuntimeError("PEXELS_API_KEY required.")

    orient = "landscape" if width >= height else "portrait"
    all_q = list(dict.fromkeys((queries or []) + PILLAR_QUERIES.get(pillar, PILLAR_QUERIES["brain_science"]) + ["science laboratory", "nature sunrise", "fitness running"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    clips: List[Path] = []
    seen = set()

    for q in all_q:
        if len(clips) >= count:
            break
        try:
            r = requests.get(
                "https://api.pexels.com/videos/search",
                headers={"Authorization": pexels_key},
                params={"query": q, "orientation": orient, "per_page": 10, "size": "medium"},
                timeout=25,
            )
            if r.status_code != 200:
                continue
            vids = r.json().get("videos") or []
            random.shuffle(vids)
            for v in vids:
                if len(clips) >= count:
                    break
                vid_id = v.get("id")
                if vid_id in seen or int(v.get("duration", 0)) < 4:
                    continue
                files = [f for f in (v.get("video_files") or []) if f.get("file_type") == "video/mp4" and 720 <= int(f.get("width", 0)) <= 1920]
                if not files:
                    files = [f for f in (v.get("video_files") or []) if f.get("file_type") == "video/mp4"]
                if not files:
                    continue
                files.sort(key=lambda x: abs(int(x.get("width", 0)) - width))
                dl_url = files[0].get("link")
                if not dl_url:
                    continue
                dst = out_dir / f"vit_{len(clips)+1:02d}_{vid_id}.mp4"
                with requests.get(dl_url, stream=True, timeout=45) as dr:
                    dr.raise_for_status()
                    with open(dst, "wb") as fp:
                        shutil.copyfileobj(dr.raw, fp)
                if dst.stat().st_size > 150_000:
                    seen.add(vid_id)
                    clips.append(dst)
                    logger.info("🧬 Vitalis HD cinema clip %d/%d ready (%s)", len(clips), count, dst.name)
        except Exception as exc:
            logger.warning("Pexels query '%s' error: %s", q, str(exc)[:80])
    return clips


def render_vitalis_video(
    clips: List[Path],
    audio_m4a: Path,
    total_dur: float,
    out_mp4: Path,
    srt_path: Path,
    width: int = 1920,
    height: int = 1080,
) -> Tuple[Path, Path]:
    if not clips:
        raise RuntimeError("No Pexels HD clips downloaded.")

    work = out_mp4.parent / "_cinema"
    work.mkdir(parents=True, exist_ok=True)
    is_short = height > width
    fps = 30 if is_short else 24
    clip_dur = 3.2 if is_short else 6.5
    fd = 0.22 if is_short else 0.35

    norm_clips: List[Path] = []
    for idx, src in enumerate(clips):
        dst = work / f"seg_{idx:02d}.mp4"
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fps={fps},eq=brightness=-0.03:contrast=1.14:saturation=1.08,vignette=PI/5.0,"
            f"fade=t=in:st=0:d={fd:.2f},fade=t=out:st={clip_dur - fd:.2f}:d={fd:.2f},format=yuv420p"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-stream_loop", "-1", "-i", str(src),
                "-t", f"{clip_dur:.2f}",
                "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an",
                str(dst),
            ],
            check=True,
        )
        norm_clips.append(dst)

    thumb_bg = work / "thumb_bg.jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(norm_clips[0]), "-vframes", "1", "-q:v", "2", str(thumb_bg)], check=True)

    concat_txt = work / "reel.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in norm_clips), encoding="utf-8")
    reel_mp4 = work / "reel_base.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(reel_mp4)], check=True)

    sub_esc = srt_path.resolve().as_posix().replace(":", r"\:")
    if srt_path.suffix.lower() == ".ass":
        vf_sub = f"ass='{sub_esc}'"
    else:
        fsize = 20 if width >= height else 18
        margin_v = 56 if width >= height else 112
        style = (
            f"FontName=DejaVu Sans,FontSize={fsize},Bold=1,PrimaryColour=&H00F2FFF8,"
            f"OutlineColour=&H00060B12,BorderStyle=1,Outline=2.2,Shadow=1,Alignment=2,MarginV={margin_v}"
        )
        vf_sub = f"subtitles='{sub_esc}':force_style='{style}'"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-stream_loop", "-1", "-i", str(reel_mp4),
            "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", vf_sub,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "copy", "-shortest", "-t", f"{total_dur:.2f}", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    for p in norm_clips + [reel_mp4]:
        p.unlink(missing_ok=True)
    return out_mp4, thumb_bg


def generate_vitalis_thumbnail(bg_jpg: Path, headline: str, out_jpg: Path) -> Path:
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.74)
    im = ImageEnhance.Contrast(im).enhance(1.18)

    ov = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(720):
        a = int(190 * ((y / 720) ** 1.55))
        od.line([(0, y), (1280, y)], fill=(6, 11, 18, a))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    draw = ImageDraw.Draw(im)

    font_cands = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    fp = next((f for f in font_cands if Path(f).is_file()), None)
    f_big = ImageFont.truetype(fp, 82) if fp else ImageFont.load_default()
    f_pill = ImageFont.truetype(fp, 28) if fp else ImageFont.load_default()

    pill = "VITALIS LAB  ·  BRAIN & LONGEVITY SCIENCE"
    pw = draw.textbbox((0, 0), pill, font=f_pill)[2]
    px = (1280 - pw) // 2
    draw.rounded_rectangle([px - 24, 44, px + pw + 24, 94], radius=24, fill=(6, 14, 22), outline=(16, 232, 184), width=2)
    draw.text((px, 53), pill, font=f_pill, fill=(16, 232, 184))

    hl = headline.upper().strip()[:26]
    tw = draw.textbbox((0, 0), hl, font=f_big)[2]
    tx = max(40, (1280 - tw) // 2)
    draw.text((tx + 5, 535), hl, font=f_big, fill=(0, 0, 0))
    draw.text((tx, 530), hl, font=f_big, fill=(245, 250, 255))

    im.save(out_jpg, quality=95)
    return out_jpg
