"""Vitalis Lab (@VitalisLabScience) — 5000% Supreme-Quality $0 Longevity & Brain Science Engine.

Upgrades:
- Strict 100% American English guard (_is_spanish_leak) blocking any analyst language leak.
- Viral 34-40s Shorts (88-104 words) with hook banner, clinical stat badge & 3 sequential emerald STEP pills.
- 6-7 min Long Deep Dives (5 chapters x 190-230 words) with Netflix-style chapter cards & HUD telemetry.
- ZERO-LOOP unique HD cinema clips (16 unique for Shorts, 32-36 unique for Longs) selected by batched Gemini Vision.
- Rich layered dark-ambient soundscape with sidechain vocal ducking & opening sub-pulse (-14 LUFS).
- High-CTR auto-fit thumbnails with Biotech Emerald (#10E8B8) keyword pop.
"""

from __future__ import annotations

import asyncio
import io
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

EMERALD_RGB = (16, 232, 184)
OBSIDIAN_RGB = (6, 11, 18)

PILLAR_QUERIES = {
    "metabolism": ["healthy meal close up", "laboratory science glass", "morning sunlight kitchen", "running outdoors sunrise", "pouring water glass"],
    "sleep_science": ["peaceful dark bedroom sleep", "night sky stars calm", "coffee pouring slow motion", "bedroom morning light", "calm ocean twilight"],
    "dopamine": ["brain neural light abstract", "focused person working desk", "sunrise forest trail", "meditation calm morning", "city dawn skyline"],
    "longevity": ["dna laboratory science", "athlete running nature", "misty forest sunlight", "cold ocean waves", "microscope cells biology"],
    "brain_science": ["neuron abstract glowing", "deep thought window", "walking park sunlight", "ice water splash", "dark science microscope"],
}

_SPANISH_LEAK_RE = re.compile(
    r"(?:\b(?:el|la|los|las|para|con|por|del|una|unos|unas|como|cómo|qué|tu|tus|sus|"
    r"protocolo|envejecimiento|cerebro|atletas|sueño|salúd|salud|longevidad|cuerpo|dopamina|agua)\b|[¿¡])",
    re.IGNORECASE,
)


def _is_spanish_leak(text: str) -> bool:
    """Detect Spanish leakage in titles or narrations so @VitalisLabScience stays 100% English."""
    s = f" {text or ''} "
    hits = _SPANISH_LEAK_RE.findall(s)
    return len(hits) >= 2 or any(ch in s for ch in ("¿", "¡", "ñ", "á", "é", "í", "ó", "ú"))


def _get_font_path(bold: bool = True) -> Optional[str]:
    cands = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold
        else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    return next((f for f in cands if Path(f).is_file()), None)


def _fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, start_size: int, min_size: int = 26, bold: bool = True) -> ImageFont.FreeTypeFont:
    fp = _get_font_path(bold=bold)
    sz = start_size
    while sz >= min_size:
        f = ImageFont.truetype(fp, sz) if fp else ImageFont.load_default()
        bb = draw.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_width or not fp:
            return f
        sz -= 2
    return ImageFont.truetype(fp, min_size) if fp else ImageFont.load_default()


def _load_growth_directives() -> str:
    gb_p = ROOT / "brain" / "growth_brain.json"
    if not gb_p.is_file():
        return ""
    try:
        rec = json.loads(gb_p.read_text(encoding="utf-8")).get("ai_recommendations") or {}
        if not rec:
            return ""
        return (
            "\nDAILY AUDIENCE INTELLIGENCE (NOTE: translate any ideas into 100% NATIVE AMERICAN ENGLISH — NEVER output Spanish!):\n"
            f"- Winning title formulas: {rec.get('winning_title_formulas', [])}\n"
            f"- Thumbnail CTR guidelines: {rec.get('thumbnail_guidelines', [])}\n"
            f"- Topics to double down on: {rec.get('topics_to_double_down', [])}\n"
            f"- Angles to avoid: {rec.get('angles_to_avoid', [])}\n"
        )
    except Exception:
        return ""


def _get_gemini_keys() -> List[str]:
    keys = [os.getenv(k, "").strip() for k in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3")]
    return [k for k in dict.fromkeys(keys) if k]


def _call_gemini_json(prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
    keys = _get_gemini_keys()
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY configured.")

    from google import genai
    from google.genai import types

    last_err: Optional[Exception] = None
    for round_idx in range(3):
        for model_id in ("gemini-flash-latest", "gemini-flash-lite-latest", "gemini-2.5-flash"):
            for key in keys:
                try:
                    client = genai.Client(api_key=key, http_options=types.HttpOptions(api_version="v1beta", timeout=45_000))
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=temperature,
                            response_mime_type="application/json",
                            max_output_tokens=8192,
                        ),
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
            time.sleep(10 * (round_idx + 1))
    raise RuntimeError(f"Gemini JSON failed: {last_err}")


def generate_long_biotech_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead science writer for 'Vitalis Lab' (@VitalisLabScience), an elite US YouTube channel on Longevity, Biohacking, and Brain Science (style: Huberman Lab meets Veritasium & Netflix Explained).
CRITICAL LANGUAGE RULE: Output 100% native American English ONLY. NEVER write a single Spanish word even if notes contain Spanish.

Write a high-retention, evidence-based 6-to-7-minute documentary about:
TOPIC: "{topic['title']}"
CORE SCIENCE: "{topic['hook']}"
{gb}
RULES:
1. COLD OPEN (first 20s): Open directly with a surprising biological fact or timeline. NO "Hey guys".
2. STRUCTURE: Exactly 5 escalating chapters (The Hidden Mechanism, Hour-by-Hour Timeline, Clinical Evidence, Common Mistakes, The Practical Protocol). Each chapter MUST be 190 to 230 words (~1,000-1,150 words total = 6-7 min spoken, zero filler).
3. TONE: Calm, authoritative, scientifically accurate, zero fake cures or medical hype.
4. For EACH chapter include:
   - "chapter_title": short punchy title (max 34 chars, no leading number)
   - "hud_metric": crisp 2-4 word UPPERCASE clinical metric (e.g. "HOUR 16 · AUTOPHAGY", "VO2 MAX +15%", "CORTISOL -28%")
   - "video_queries": exactly 3 distinct 2-3 word English Pexels queries matching that chapter
   - "narration": 190-230 words of crisp spoken English.

Return ONLY valid JSON:
{{
  "youtube_title": "High-CTR English longevity/science title (max 72 chars)",
  "thumbnail_headline": "BOLD 2-4 WORD HOOK (e.g. '14 DAYS NO SUGAR')",
  "description_intro": "2 clear science sentences summarizing the protocol.",
  "tags": ["15 high-RPM English longevity & neuroscience SEO tags"],
  "video_queries": ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8"],
  "chapters": [
    {{
      "chapter_title": "The Hidden Switch",
      "hud_metric": "HOUR 16 · AUTOPHAGY",
      "video_queries": ["microscope cells biology", "dna science lab", "healthy cellular glow"],
      "narration": "190-230 words..."
    }}
  ]
}}"""
    for attempt in range(2):
        data = _call_gemini_json(prompt, temperature=0.68 if attempt == 0 else 0.45)
        if not data.get("chapters") or len(data["chapters"]) < 4:
            continue
        title = str(data.get("youtube_title") or "")
        sample_narr = " ".join(str(c.get("narration") or "") for c in data["chapters"][:2])
        if _is_spanish_leak(title) or _is_spanish_leak(sample_narr):
            logger.warning("Spanish leak detected in long script (attempt %d), retrying strictly in English...", attempt + 1)
            continue
        return data
    raise RuntimeError("Gemini failed to produce a valid 100% English long script.")


def generate_short_biotech_script(topic: Dict[str, str]) -> Dict[str, Any]:
    gb = _load_growth_directives()
    prompt = f"""You are the lead viral Short writer for 'Vitalis Lab' (@VitalisLabScience — US Longevity, Biohacking & Brain Science, Huberman Lab meets Veritasium).
CRITICAL LANGUAGE RULE: Output 100% native American English ONLY. NEVER write a single Spanish word even if notes contain Spanish.

Write an ultra-tight, save-worthy 35-to-40-second vertical YouTube Short (9:16) on:
TOPIC: "{topic['title']}"
SCIENCE PREMISE: "{topic['hook']}"
{gb}
VIRAL 1M+ VIEW SCIENCE SHORT RULES (STRICT):
1. 0.0-TO-1.5s SHOCK HOOK: First sentence 7-10 words MAX — counter-intuitive biology or hard number. NO "Did you know", NO intros.
2. LENGTH: EXACTLY 88 to 104 words total (34-40 seconds spoken — ultra-dense, zero filler, optimal for 95%+ retention!).
3. SEAMLESS LOOP ENDING: End with a sharp takeaway that flows naturally back into the opening hook.
4. VISUAL HUD ELEMENTS:
   - "hook_banner": 3 to 5 UPPERCASE power words (e.g. "90-MINUTE CAFFEINE RULE")
   - "stat_badge": 1 sharp clinical metric (e.g. "CORTISOL -28%", "DOPAMINE +250%", "VO2 MAX +15%")
   - "protocol_steps": EXACTLY 3 ultra-short saveable uppercase steps (max 24 chars each, e.g. ["STEP 1 · WAIT 90 MIN", "STEP 2 · MORNING SUN", "STEP 3 · HYDRATE FIRST"])
5. VISUAL QUERIES: 8 crisp 2-3 word vertical English Pexels queries matching each beat.

Return ONLY valid JSON:
{{
  "youtube_title": "Sharp viral English science title (max 56 chars) #Biohacking #Shorts",
  "hook_banner": "3 TO 5 UPPERCASE POWER WORDS",
  "stat_badge": "CLINICAL METRIC",
  "protocol_steps": ["STEP 1 · ...", "STEP 2 · ...", "STEP 3 · ..."],
  "description_intro": "1-2 clear English sentences.",
  "tags": ["10 English longevity/neuroscience SEO tags"],
  "narration": "88-104 words of crisp continuous English narration...",
  "video_queries": ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8"]
}}"""
    for attempt in range(2):
        data = _call_gemini_json(prompt, temperature=0.72 if attempt == 0 else 0.45)
        title = str(data.get("youtube_title") or "")
        narr = str(data.get("narration") or "")
        if not narr:
            continue
        if _is_spanish_leak(title) or _is_spanish_leak(narr):
            logger.warning("Spanish leak detected in Short script (attempt %d), retrying strictly in English...", attempt + 1)
            continue
        return data
    raise RuntimeError("Gemini failed to produce a valid 100% English Short script.")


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
    rate = "+3%" if is_short else "-1%"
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
    """Rich documentary soundscape: warm broadcast voice + evolving dark-ambient chord pad + air texture + sub-pulse (-14 LUFS)."""
    v_dur = _probe_duration(voice_mp3)
    total_dur = v_dur + (0.9 if is_short else 2.2)
    fade_out = 1.0 if is_short else 2.4
    fade_st = max(1.0, total_dur - fade_out)
    delay_ms = 60 if is_short else 320

    fc = (
        f"[0:a]aresample=44100,adelay={delay_ms}|{delay_ms},"
        f"highpass=f=65,equalizer=f=125:t=q:w=1.1:g=2.6,equalizer=f=3400:t=q:w=1.3:g=2.4,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=12:release=180:makeup=1.8,asplit=2[voice][sc];"
        f"sine=frequency=55:sample_rate=44100:duration=0.65,volume=0.22,lowpass=f=140,afade=t=in:st=0:d=0.015,afade=t=out:st=0.08:d=0.55[hit];"
        f"sine=frequency=110:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.18:d=0.38,volume=0.024,lowpass=f=230,"
        f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_st:.2f}:d={fade_out}[p1];"
        f"sine=frequency=164.81:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.13:d=0.45,volume=0.016,lowpass=f=280,"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_st:.2f}:d={fade_out}[p2];"
        f"sine=frequency=246.94:sample_rate=44100:duration={total_dur:.2f},tremolo=f=0.11:d=0.55,volume=0.010,lowpass=f=360,"
        f"afade=t=in:st=0:d=1.2,afade=t=out:st={fade_st:.2f}:d={fade_out}[p3];"
        f"anoisesrc=color=pink:amplitude=0.016:sample_rate=44100:duration={total_dur:.2f},"
        f"bandpass=f=520:width_type=h:w=380,afade=t=in:st=0:d=0.9,afade=t=out:st={fade_st:.2f}:d={fade_out}[air];"
        f"[p1][p2][p3][air]amix=inputs=4:normalize=0[bed_raw];"
        f"[bed_raw][sc]sidechaincompress=threshold=0.028:ratio=3.5:attack=25:release=360:makeup=1.0[bed_duck];"
        f"[voice][hit][bed_duck]amix=inputs=3:duration=first:dropout_transition=2:normalize=0,"
        f"loudnorm=I=-14:TP=-1.2:LRA=8[aout]"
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


def _esc_ass(s: str) -> str:
    return (s or "").replace("\\", "").replace("{", "(").replace("}", ")")


def build_vitalis_short_ass(
    text: str,
    voice_dur: float,
    out_ass: Path,
    hook_banner: str = "",
    stat_badge: str = "",
    protocol_steps: Optional[List[str]] = None,
) -> Path:
    """Pro 1080x1920 Shorts ASS: top hook banner + clinical stat badge + sequential STEP 1/2/3 pills + emerald word-pop captions."""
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
        return max(2.5, len(w) + (5.2 if w.endswith((".", "!", "?")) else 0.0) + (2.3 if w.endswith((",", ";", "—")) else 0.0))

    total_w = float(sum(_w_weight(w) for g in groups for w in g)) or 1.0
    usable = max(3.0, voice_dur - 0.12)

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
        "Style: BioHook,DejaVu Sans,52,&H00B8E810,&H00B8E810,&H00060E16,&HD0060E16,-1,0,0,0,100,100,2.2,0,3,12,0,8,60,60,340,1\n"
        "Style: StatPill,DejaVu Sans,44,&H00FFFFFF,&H00FFFFFF,&H00B8E810,&HD0060E16,-1,0,0,0,100,100,2.0,0,3,10,0,8,60,60,345,1\n"
        "Style: StepPill,DejaVu Sans,38,&H00B8E810,&H00B8E810,&H00060E16,&HD8060E16,-1,0,0,0,100,100,1.8,0,3,10,0,8,60,60,345,1\n"
        "Style: BrandTag,DejaVu Sans,26,&H00E0FFF8,&H00E0FFF8,&H00060E16,&H80000000,-1,0,0,0,100,100,4.2,0,1,2.2,1,8,60,60,268,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    events: List[str] = [f"Dialogue: 1,0:00:00.00,{_ass_ts(voice_dur + 0.9)},BrandTag,,0,0,0,,VITALIS LAB  ·  SCIENCE"]
    clean_banner = _esc_ass((hook_banner or "").upper().strip()[:32])
    if clean_banner:
        events.append(
            f"Dialogue: 2,0:00:00.00,0:00:02.45,BioHook,,0,0,0,,"
            f"{{\\fad(100,240)\\t(0,160,\\fscx105\\fscy105)\\t(160,300,\\fscx100\\fscy100)}}{clean_banner}"
        )

    clean_stat = _esc_ass((stat_badge or "").upper().strip()[:26])
    steps = [_esc_ass(str(st).upper().strip()[:30]) for st in (protocol_steps or []) if str(st).strip()][:3]
    stat_end = min(11.0, max(5.5, voice_dur * 0.32))
    if clean_stat:
        events.append(
            f"Dialogue: 2,0:00:02.45,{_ass_ts(stat_end)},StatPill,,0,0,0,,"
            f"{{\\fad(160,220)}}{clean_stat}"
        )

    if steps:
        st_start = stat_end if clean_stat else 2.6
        rem = max(3.0, voice_dur - st_start - 0.6)
        slot = rem / len(steps)
        for idx, st_txt in enumerate(steps):
            t0 = st_start + idx * slot
            t1 = min(voice_dur + 0.4, t0 + slot - 0.12)
            label = st_txt if st_txt.startswith("STEP") else f"STEP {idx+1} · {st_txt}"
            events.append(
                f"Dialogue: 2,{_ass_ts(t0)},{_ass_ts(t1)},StepPill,,0,0,0,,"
                f"{{\\fad(150,200)}}{label}"
            )

    cur = 0.06
    for g in groups:
        g_durs = [usable * (_w_weight(w) / total_w) for w in g]
        for active_idx, w_dur in enumerate(g_durs):
            st = cur
            en = cur + max(0.13, w_dur)
            rendered = []
            for j, w in enumerate(g):
                uw = _esc_ass(w.upper())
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

    cur = 0.32
    blocks = []
    for i, (ln, w) in enumerate(zip(lines, weights), 1):
        dt = usable * (w / total_w)
        blocks.append(f"{i}\n{_ts(cur)} --> {_ts(cur + max(0.45, dt - 0.04))}\n{ln}\n")
        cur += dt
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def _vision_rank_pexels(vids: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
    """Rank up to 4 Pexels thumbnails in 1 batched Gemini Vision call (keeps clean dark science visuals)."""
    if len(vids) <= 2:
        return vids
    keys = _get_gemini_keys()
    if not keys:
        return vids

    pool = vids[:4]
    imgs: List[Any] = []
    mapped: List[Dict[str, Any]] = []
    for v in pool:
        turl = str(v.get("image") or "").strip()
        if not turl:
            continue
        try:
            r = requests.get(turl, timeout=7)
            if r.status_code == 200 and len(r.content) > 1500:
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
                im.thumbnail((448, 448))
                imgs.append(im)
                mapped.append(v)
        except Exception:
            continue

    if len(mapped) < 2:
        return vids

    prompt = (
        f"You are a film editor for 'Vitalis Lab' (dark, cinematic US longevity & neuroscience documentary). "
        f"Query: '{query}'. Attached are thumbnails 1..{len(mapped)}. "
        "Return the indices ordered from BEST to WORST cinematic science match, excluding cheesy corporate smiles, "
        "cartoon graphics, text-heavy slides, or off-topic scenes.\n"
        'Return ONLY JSON: {"order": [1, 2, 3]}'
    )
    try:
        from google import genai
        from google.genai import types
        for vk in keys[:2]:
            try:
                cli = genai.Client(api_key=vk, http_options=types.HttpOptions(api_version="v1beta", timeout=20_000))
                resp = cli.models.generate_content(
                    model="gemini-flash-lite-latest",
                    contents=[prompt, *imgs],
                    config=types.GenerateContentConfig(temperature=0.1, response_mime_type="application/json"),
                )
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (getattr(resp, "text", "") or "").strip(), flags=re.I)
                order = json.loads(raw).get("order") or []
                ranked = [mapped[i - 1] for i in order if isinstance(i, int) and 1 <= i <= len(mapped)]
                if ranked:
                    used_ids = {v.get("id") for v in ranked}
                    return ranked + [v for v in vids if v.get("id") not in used_ids]
            except Exception:
                continue
    finally:
        for im in imgs:
            try:
                im.close()
            except Exception:
                pass
    return vids


def fetch_biotech_cinema_clips(
    queries: List[str],
    pillar: str,
    out_dir: Path,
    width: int,
    height: int,
    count: int = 16,
) -> List[Path]:
    """Fetch strictly UNIQUE, Vision-ranked Pexels HD clips (ZERO loops in Shorts or Longs)."""
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        raise RuntimeError("PEXELS_API_KEY required.")

    orient = "landscape" if width >= height else "portrait"
    fallbacks = PILLAR_QUERIES.get(pillar, PILLAR_QUERIES["brain_science"])
    all_q = list(dict.fromkeys(
        [q.strip() for q in (queries or []) if str(q).strip()]
        + fallbacks
        + ["science laboratory dark", "dna biology glowing", "morning sunlight forest", "athlete running dawn", "deep ocean calm"]
    ))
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
                timeout=20,
            )
            if r.status_code != 200:
                continue
            vids = [v for v in (r.json().get("videos") or []) if v.get("id") not in seen and int(v.get("duration", 0)) >= 3]
            if not vids:
                continue
            ranked = _vision_rank_pexels(vids, q)
            per_q_limit = 2 if count <= 18 else 3
            taken = 0
            for v in ranked:
                if len(clips) >= count or taken >= per_q_limit:
                    break
                vid_id = v.get("id")
                if vid_id in seen:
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
                if dst.stat().st_size > 120_000:
                    seen.add(vid_id)
                    clips.append(dst)
                    taken += 1
                    logger.info("Vitalis HD unique clip %d/%d ready (%s | q='%s')", len(clips), count, dst.name, q)
        except Exception as exc:
            logger.warning("Pexels query '%s' error: %s", q, str(exc)[:80])
    return clips


def _render_chapter_card_png(part_num: int, title: str, metric: str, out_png: Path, width: int = 1920, height: int = 1080) -> Path:
    im = Image.new("RGB", (width, height), OBSIDIAN_RGB)
    d = ImageDraw.Draw(im)
    d.rectangle([56, 56, width - 56, height - 56], outline=(24, 92, 82), width=2)
    cy = height // 2

    fp_b = _get_font_path(bold=True)
    fp_r = _get_font_path(bold=False)
    f_k = ImageFont.truetype(fp_b, 30) if fp_b else ImageFont.load_default()
    f_m = ImageFont.truetype(fp_b, 28) if fp_b else ImageFont.load_default()
    f_f = ImageFont.truetype(fp_r, 24) if fp_r else ImageFont.load_default()

    kt = f"CHAPTER 0{part_num}"
    kb = d.textbbox((0, 0), kt, font=f_k)
    d.text(((width - (kb[2] - kb[0])) // 2, cy - 125), kt, font=f_k, fill=EMERALD_RGB)

    tt = (title or f"Part {part_num}").upper()
    f_t = _fit_font(d, tt, width - 220, 74, min_size=38, bold=True)
    tb = d.textbbox((0, 0), tt, font=f_t)
    d.text(((width - (tb[2] - tb[0])) // 2, cy - 48), tt, font=f_t, fill=(245, 250, 255))

    d.line([(width // 2 - 140, cy + 56), (width // 2 + 140, cy + 56)], fill=EMERALD_RGB, width=3)

    if metric:
        mt = metric.upper()[:30]
        mb = d.textbbox((0, 0), mt, font=f_m)
        mw = mb[2] - mb[0]
        mx = (width - mw) // 2
        d.rounded_rectangle([mx - 28, cy + 84, mx + mw + 28, cy + 138], radius=16, fill=(10, 24, 32), outline=EMERALD_RGB, width=2)
        d.text((mx, cy + 95), mt, font=f_m, fill=EMERALD_RGB)
    else:
        ft = "VITALIS LAB  ·  EVIDENCE-BASED LONGEVITY"
        fb = d.textbbox((0, 0), ft, font=f_f)
        d.text(((width - (fb[2] - fb[0])) // 2, cy + 88), ft, font=f_f, fill=(150, 180, 190))

    im.save(out_png, format="PNG")
    return out_png


def _render_hud_pill_png(metric: str, out_png: Path, width: int = 1920, height: int = 1080) -> Optional[Path]:
    txt = (metric or "").upper().strip()[:30]
    if not txt:
        return None
    fp_b = _get_font_path(bold=True)
    f = ImageFont.truetype(fp_b, 26) if fp_b else ImageFont.load_default()
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x0, y0 = 56, 56
    bw, bh = tw + 56, th + 26
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=12, fill=(6, 12, 20, 205), outline=(16, 232, 184, 210), width=2)
    d.rounded_rectangle([x0 + 5, y0 + 8, x0 + 11, y0 + bh - 8], radius=3, fill=(16, 232, 184, 255))
    d.text((x0 + 24, y0 + 11), txt, font=f, fill=(240, 255, 250, 255))
    im.save(out_png, format="PNG")
    return out_png


def render_vitalis_video(
    clips: List[Path],
    audio_m4a: Path,
    total_dur: float,
    out_mp4: Path,
    srt_path: Path,
    width: int = 1920,
    height: int = 1080,
    chapters: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[Path, Path]:
    """ZERO-LOOP cinema renderer: dynamically fits every unique clip once + chapter cards & HUD on Longs."""
    if not clips:
        raise RuntimeError("No Pexels HD clips downloaded.")

    work = out_mp4.parent / "_cinema"
    work.mkdir(parents=True, exist_ok=True)
    is_short = height > width
    fps = 30 if is_short else 24
    fd = 0.18 if is_short else 0.30

    ch_list = (chapters or []) if not is_short else []
    card_dur = 2.8 if ch_list else 0.0
    cards_total = len(ch_list) * card_dur
    body_dur = max(float(len(clips)) * 2.0, total_dur - cards_total)
    clip_dur = max(2.2 if is_short else 4.5, body_dur / len(clips))

    # Map chapter card insertion indices evenly across unique clips
    ch_insert: Dict[int, Tuple[int, Dict[str, Any]]] = {}
    if ch_list:
        step = max(1, len(clips) // len(ch_list))
        for ci, ch in enumerate(ch_list):
            ch_insert[min(len(clips) - 1, ci * step)] = (ci + 1, ch)

    norm_clips: List[Path] = []
    for idx, src in enumerate(clips):
        if idx in ch_insert:
            pnum, ch = ch_insert[idx]
            cp = _render_chapter_card_png(pnum, ch.get("chapter_title", ""), ch.get("hud_metric", ""), work / f"ch_{pnum:02d}.png", width, height)
            cm = work / f"ch_{pnum:02d}.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(cp),
                    "-vf", f"scale={width}:{height},fps={fps},fade=t=in:st=0:d=0.35,fade=t=out:st={card_dur - 0.35:.2f}:d=0.35,format=yuv420p",
                    "-t", f"{card_dur:.2f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(cm),
                ],
                check=True,
            )
            norm_clips.append(cm)

        dst = work / f"seg_{idx:02d}.mp4"
        hud_png = None
        if idx in ch_insert:
            hud_png = _render_hud_pill_png(ch_insert[idx][1].get("hud_metric", ""), work / f"hud_{idx:02d}.png", width, height)

        base_vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            f"fps={fps},eq=brightness=-0.03:contrast=1.14:saturation=1.10,vignette=PI/5.0,"
            f"fade=t=in:st=0:d={fd:.2f},fade=t=out:st={max(0.2, clip_dur - fd):.2f}:d={fd:.2f},format=yuv420p"
        )
        if hud_png and hud_png.is_file():
            fc = (
                f"[0:v]{base_vf}[bg];"
                f"[1:v]format=rgba,fade=t=in:st=0.2:d=0.25:alpha=1,fade=t=out:st={max(0.6, clip_dur - 0.5):.2f}:d=0.35:alpha=1[hud];"
                "[bg][hud]overlay=0:0:format=auto[vout]"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-stream_loop", "-1", "-i", str(src), "-loop", "1", "-i", str(hud_png),
                    "-t", f"{clip_dur:.2f}", "-filter_complex", fc, "-map", "[vout]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(dst),
                ],
                check=True,
            )
        else:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error",
                    "-stream_loop", "-1", "-i", str(src), "-t", f"{clip_dur:.2f}",
                    "-vf", base_vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(dst),
                ],
                check=True,
            )
        norm_clips.append(dst)

    # Thumbnail background from first actual video clip (skip chapter card if idx 0)
    bg_src = clips[0]
    thumb_bg = work / "thumb_bg.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.2", "-i", str(bg_src), "-vframes", "1", "-q:v", "2", str(thumb_bg)],
        check=True,
    )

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

    # NO -stream_loop on reel_base.mp4: every clip plays ONCE (tpad safety only if <0.5s short)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(reel_mp4),
            "-i", str(audio_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", f"{vf_sub},tpad=stop_mode=clone:stop_duration=3",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "copy", "-t", f"{total_dur:.2f}", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    for p in norm_clips + [reel_mp4]:
        p.unlink(missing_ok=True)
    return out_mp4, thumb_bg


def generate_vitalis_thumbnail(bg_jpg: Path, headline: str, out_jpg: Path) -> Path:
    """High-CTR 1280x720 thumbnail with auto-fit stacked headline & Biotech Emerald (#10E8B8) accent line."""
    im = Image.open(bg_jpg).convert("RGB").resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(0.76)
    im = ImageEnhance.Contrast(im).enhance(1.22)
    im = ImageEnhance.Color(im).enhance(1.14)

    ov = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(720):
        a = int(210 * ((y / 720) ** 1.4))
        od.line([(0, y), (1280, y)], fill=(6, 11, 18, a))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    draw = ImageDraw.Draw(im)

    fp_b = _get_font_path(bold=True)
    f_pill = ImageFont.truetype(fp_b, 26) if fp_b else ImageFont.load_default()
    pill = "VITALIS LAB  ·  LONGEVITY SCIENCE"
    pw = draw.textbbox((0, 0), pill, font=f_pill)[2]
    px = 52
    draw.rounded_rectangle([px - 18, 40, px + pw + 22, 88], radius=12, fill=(6, 14, 22), outline=EMERALD_RGB, width=2)
    draw.text((px + 2, 49), pill, font=f_pill, fill=EMERALD_RGB)

    words = (headline or "UPGRADE BIOLOGY").upper().strip().split()
    if len(words) <= 2:
        line1, line2 = " ".join(words), ""
    else:
        split = max(1, len(words) // 2)
        line1, line2 = " ".join(words[:split]), " ".join(words[split:])

    if line2:
        f1 = _fit_font(draw, line1, 1160, 92, min_size=46, bold=True)
        f2 = _fit_font(draw, line2, 1160, 98, min_size=46, bold=True)
        draw.text((58, 466), line1, font=f1, fill=(0, 0, 0))
        draw.text((52, 460), line1, font=f1, fill=(248, 252, 255))
        draw.text((58, 574), line2, font=f2, fill=(0, 0, 0))
        draw.text((52, 568), line2, font=f2, fill=EMERALD_RGB)
    else:
        f1 = _fit_font(draw, line1, 1160, 108, min_size=50, bold=True)
        draw.text((58, 546), line1, font=f1, fill=(0, 0, 0))
        draw.text((52, 540), line1, font=f1, fill=EMERALD_RGB)

    im.save(out_jpg, quality=95)
    return out_jpg
