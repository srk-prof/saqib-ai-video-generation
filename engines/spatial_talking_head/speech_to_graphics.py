#!/usr/bin/env python3
"""
Deterministic Speech-to-Graphics Visual Timeline Engine (Hindi / English / Hinglish).

Converts Whisper / faster-whisper JSON transcripts (segment- and word-level
timestamps) into a validated 9-layer Spatial Talking Head Visual Timeline JSON.
Requires ZERO external paid LLM APIs. Supports Antigravity-authored timeline
validation via --validate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

STOPWORDS = {
    # English
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "to", "of", "and",
    "or", "in", "on", "at", "for", "with", "that", "this", "it", "you", "your",
    "we", "our", "they", "them", "i", "my", "me", "so", "but", "not", "just",
    "very", "can", "will", "how", "what", "when", "where", "why", "from", "into",
    # Hindi / Hinglish (Latin + Devanagari)
    "hai", "hain", "ho", "tha", "thi", "the", "ka", "ki", "ke", "ko", "me", "mein",
    "se", "par", "pe", "aur", "ya", "bhi", "toh", "to", "hi", "ye", "yeh", "wo",
    "woh", "hum", "aap", "main", "maine", "ne", "ek", "kya", "kaise", "kyu", "kyon",
    "nahi", "kar", "karo", "karna", "hota", "hoti", "hote", "is", "us", "unka",
    "है", "हैं", "था", "थी", "थे", "का", "की", "के", "को", "में", "से", "पर",
    "और", "या", "भी", "तो", "ही", "यह", "वह", "हम", "आप", "मैं", "ने", "एक",
    "क्या", "कैसे", "क्यों", "नहीं", "कर", "करें", "होता",
}

CONCEPT_RULES = [
    ("cta", ["follow", "subscribe", "like", "share", "comment", "link", "bio", "save", "फॉलो", "सब्सक्राइब", "लाइक"], {
        "visual_concept": "call_to_action",
        "graphic_component": "AnimatedCTA",
        "animation_type": "spring_pop",
        "presenter_position": "center",
        "foreground_layers": ["L7_fg_motion_graphics", "L8_kinetic_captions"],
        "background_layers": ["L1_studio_bg", "L2_shadows_depth"],
        "sound_effect_cue": "pop_chime",
        "transition": "zoom_snap",
        "rendering_engine": "remotion",
    }),
    ("stats", [r"\d+%", r"\d+x", r"\$\d+", r"₹\d+", "percent", "million", "billion", "crore", "lakh", "growth", "data", "chart", "stats", "score", "number", "प्रतिशत", "करोड़", "लाख"], {
        "visual_concept": "data_metric",
        "graphic_component": "AnimatedChart",
        "animation_type": "count_up_stagger",
        "presenter_position": "left",
        "foreground_layers": ["L7_fg_motion_graphics", "L8_kinetic_captions"],
        "background_layers": ["L1_studio_bg", "L2_shadows_depth", "L3_bg_motion_graphics"],
        "sound_effect_cue": "tick_riser",
        "transition": "slide_left",
        "rendering_engine": "remotion",
    }),
    ("comparison", [" vs ", "versus", "compare", "better", "difference", "before", "after", "old", "new", "तुलना", "अंतर", "पहले", "बाद"], {
        "visual_concept": "comparison_carousel",
        "graphic_component": "CurvedCardCarousel3D",
        "animation_type": "orbit_swing",
        "presenter_position": "center",
        "foreground_layers": ["L8_kinetic_captions"],
        "background_layers": ["L1_studio_bg", "L2_shadows_depth", "L4_bg_3d_objects"],
        "sound_effect_cue": "whoosh_soft",
        "transition": "perspective_wipe",
        "rendering_engine": "threejs_remotion",
    }),
    ("device_app", ["app", "phone", "mobile", "instagram", "youtube", "reels", "shorts", "laptop", "website", "browser", "screen", "tool", "software", "code", "ai", "model", "gpu", "video", "ऐप", "फोन", "लैपटॉप", "वीडियो", "कोड"], {
        "visual_concept": "software_showcase",
        "graphic_component": "DeviceMockups3D",
        "animation_type": "float_tilt_enter",
        "presenter_position": "right",
        "foreground_layers": ["L6_fg_3d_objects", "L8_kinetic_captions"],
        "background_layers": ["L1_studio_bg", "L2_shadows_depth", "L4_bg_3d_objects"],
        "sound_effect_cue": "click_whoosh",
        "transition": "parallax_push",
        "rendering_engine": "threejs_remotion",
    }),
    ("steps", ["step", "first", "second", "third", "tip", "secret", "framework", "workflow", "rule", "point", "स्टेप", "पहला", "दूसरा", "तीसरा", "तरीका"], {
        "visual_concept": "step_card",
        "graphic_component": "FloatingMediaCard",
        "animation_type": "bezier_reveal",
        "presenter_position": "left",
        "foreground_layers": ["L7_fg_motion_graphics", "L8_kinetic_captions"],
        "background_layers": ["L1_studio_bg", "L2_shadows_depth", "L3_bg_motion_graphics"],
        "sound_effect_cue": "hit_subtle",
        "transition": "card_slide",
        "rendering_engine": "remotion",
    }),
]

DEFAULT_VISUAL = {
    "visual_concept": "emphasis_kinetic_text",
    "graphic_component": "KineticKeyword",
    "animation_type": "spring_fade_up",
    "presenter_position": "center",
    "foreground_layers": ["L8_kinetic_captions"],
    "background_layers": ["L1_studio_bg", "L2_shadows_depth", "L3_bg_motion_graphics"],
    "sound_effect_cue": "whoosh_light",
    "transition": "cut_soft",
    "rendering_engine": "remotion",
}

REQUIRED_FIELDS = [
    "start_time", "end_time", "spoken_phrase", "visual_concept",
    "graphic_component", "animation_type", "presenter_position",
    "foreground_layers", "background_layers", "sound_effect_cue",
    "transition", "rendering_engine",
]


def extract_keywords(text: str, max_keywords: int = 4) -> list[str]:
    tokens = re.findall(r"[\w\u0900-\u097F%₹$]+", text)
    seen = set()
    scored = []
    for tok in tokens:
        low = tok.lower()
        if low in STOPWORDS or len(low) < 2 or low in seen:
            continue
        seen.add(low)
        score = 3 if re.search(r"\d", tok) else (2 if len(tok) >= 6 else 1)
        scored.append((score, tok))
    scored.sort(key=lambda x: (-x[0], -len(x[1])))
    return [t for _, t in scored[:max_keywords]]


def match_concept(phrase: str) -> dict:
    low = f" {phrase.lower()} "
    for _, patterns, spec in CONCEPT_RULES:
        for pat in patterns:
            if pat.startswith("\\") or any(ch in pat for ch in r"\[]+?"):
                if re.search(pat, low):
                    return dict(spec)
            elif pat in low:
                return dict(spec)
    return dict(DEFAULT_VISUAL)


def detect_script_language_hint(text: str) -> str:
    dev = len(re.findall(r"[\u0900-\u097F]", text))
    lat = len(re.findall(r"[A-Za-z]", text))
    if dev > 0 and lat > 0:
        return "hinglish_mixed"
    if dev > 0:
        return "hindi"
    return "english_or_romanized_hinglish"


def transcript_to_timeline(transcript: dict, default_engine: str | None = None) -> dict:
    segments = transcript.get("segments", [])
    scenes = []
    for idx, seg in enumerate(segments):
        text = (seg.get("text") or "").strip()
        if not text:
            continue
        start = round(float(seg.get("start", 0.0)), 3)
        end = round(float(seg.get("end", start + 1.0)), 3)
        if end <= start:
            end = round(start + 0.5, 3)

        spec = match_concept(text)
        if default_engine:
            spec["rendering_engine"] = default_engine
        keywords = extract_keywords(text)
        words = []
        for w in seg.get("words") or []:
            wt = (w.get("word") or w.get("text") or "").strip()
            if not wt:
                continue
            words.append({
                "word": wt,
                "start": round(float(w.get("start", start)), 3),
                "end": round(float(w.get("end", end)), 3),
                "highlight": any(wt.lower().strip(".,!?") == k.lower() for k in keywords),
            })

        scenes.append({
            "scene_id": f"scene_{idx + 1:02d}",
            "start_time": start,
            "end_time": end,
            "duration": round(end - start, 3),
            "spoken_phrase": text,
            "language_hint": detect_script_language_hint(text),
            "keywords": keywords,
            "highlighted_words": words,
            "text_behind_presenter": spec["visual_concept"] in ("emphasis_kinetic_text", "comparison_carousel"),
            **spec,
        })

    return {
        "schema_version": "1.0",
        "timeline_type": "spatial_talking_head_visual_timeline",
        "source_language": transcript.get("language", "auto"),
        "planner_mode": "deterministic_rules_zero_paid_api",
        "total_scenes": len(scenes),
        "total_duration": round(max((s["end_time"] for s in scenes), default=0.0), 3),
        "scenes": scenes,
    }


def validate_timeline(timeline: dict) -> tuple[bool, list[str]]:
    errors = []
    scenes = timeline.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        return False, ["Timeline contains no scenes."]
    prev_end = -0.001
    for i, sc in enumerate(scenes):
        for field in REQUIRED_FIELDS:
            if field not in sc:
                errors.append(f"Scene {i}: missing required field '{field}'")
        st = float(sc.get("start_time", 0.0))
        en = float(sc.get("end_time", 0.0))
        if en <= st:
            errors.append(f"Scene {i}: end_time ({en}) <= start_time ({st})")
        if st < prev_end - 0.15:
            errors.append(f"Scene {i}: overlaps previous scene ({st} < {prev_end})")
        prev_end = max(prev_end, en)
        if sc.get("presenter_position") not in ("left", "center", "right"):
            errors.append(f"Scene {i}: invalid presenter_position '{sc.get('presenter_position')}'")
    return len(errors) == 0, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Whisper JSON transcript to Spatial Visual Timeline JSON")
    parser.add_argument("--input", "-i", required=True, help="Input Whisper JSON or timeline JSON (with --validate)")
    parser.add_argument("--output", "-o", help="Output timeline JSON path")
    parser.add_argument("--validate", action="store_true", help="Validate an existing timeline JSON")
    parser.add_argument("--engine", help="Override rendering engine (remotion, threejs_remotion, hyperframes, ffmpeg)")
    args = parser.parse_args()

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if args.validate:
        ok, errs = validate_timeline(payload)
        print(json.dumps({"valid": ok, "errors": errs, "scenes": len(payload.get("scenes", []))}, indent=2))
        return 0 if ok else 1

    timeline = transcript_to_timeline(payload, default_engine=args.engine)
    ok, errs = validate_timeline(timeline)
    if not ok:
        print(json.dumps({"valid": False, "errors": errs}, indent=2), file=sys.stderr)
        return 1
    out_str = json.dumps(timeline, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(out_str + "\n", encoding="utf-8")
    else:
        print(out_str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
