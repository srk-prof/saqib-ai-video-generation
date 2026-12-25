#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Master Engine Router & Project Orchestrator.

Unifies Phases 1–8 under one hardware-aware CLI supporting:
- Natural-language intent routing in English, Hindi, and Hinglish
- Live engine availability & GPU-blocked gating (excludes BLOCKED / GPU EXECUTION BLOCKED)
- Standard project JSON initialization (templates/project.template.json)
- Scene-level revision invalidation & resume-from-checkpoint state management
- Preview vs. final CPU-safe export profiles & temp cache cleanup
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = ROOT / "engines" / "registry.json"
MODES_PATH = ROOT / "workflows" / "production_modes.json"
TEMPLATE_PATH = ROOT / "templates" / "project.template.json"
SCHEMA_PATH = ROOT / "templates" / "project-schema.json"


def detect_gpu_available() -> bool:
    if not shutil.which("nvidia-smi"):
        return False
    try:
        import torch  # type: ignore
        return bool(torch.cuda.is_available())
    except Exception:
        return False


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def get_engine_status_map() -> dict[str, str]:
    reg = load_json(REGISTRY_PATH)
    status_map = {e["id"]: e["status"] for e in reg.get("engines", [])}
    for lib in reg.get("phase8_spatial_libraries", []):
        status_map[lib["id"]] = lib["status"]
    return status_map


def route_request(text: str) -> dict:
    low = f" {text.lower()} "
    modes = {m["id"]: m for m in load_json(MODES_PATH)["modes"]}
    engine_status = get_engine_status_map()
    gpu_ok = detect_gpu_available()

    # Check special utility commands first
    if any(k in low for k in ["show available", "capabilities", "what can you do", "engines", "क्षमता"]):
        return {
            "intent": "show_capabilities",
            "language_detected": "hinglish_or_hi" if re.search(r"[\u0900-\u097F]", text) else "en",
            "action": "run `python3 scripts/master_director.py capabilities`",
            "selected_mode": None,
            "excluded_engines": [k for k, v in engine_status.items() if v in ("BLOCKED", "GPU EXECUTION BLOCKED")],
        }
    if any(k in low for k in ["revise", "redo scene", "only scene", "fix scene", "बदलो", "सिर्फ सीन", "सीन "]):
        m = re.search(r"(?:scene|सीन)\s*(?:number|no\.?|#)?\s*(\d+)", low)
        scene_id = f"scene_{int(m.group(1)):02d}" if m else "scene_01"
        return {
            "intent": "revise_single_scene",
            "scene_id": scene_id,
            "action": f"Invalidate only {scene_id} checkpoint and keep other scenes cached.",
            "selected_mode": None,
        }
    if any(k in low for k in ["render the final", "export final", "final mp4", "फाइनल"]):
        return {
            "intent": "render_final_mp4",
            "profile": "final",
            "output_defaults": {"width": 1080, "height": 1920, "fps": 30, "codec": "libx264", "pix_fmt": "yuv420p", "audio": "aac 48kHz stereo"},
            "required_qc": "scripts/final_qc.py",
        }
    if any(k in low for k in ["improve animation and sound", "polish sound", "sound design", "sfx"]):
        return {
            "intent": "enhance_animation_and_audio",
            "selected_mode": "MODE_05_ADVANCED_MOTION_GRAPHICS",
            "selected_engines": ["remotion", "ffmpeg-skill"],
            "selected_skills": ["professional-animation-timing", "spatial-sound-design", "intelligent-sound-design"],
        }

    # Mode selection (ordered most specific -> general, supporting EN/HI/Hinglish)
    if any(k in low for k in ["motionclone", "motion transfer", "generative video", "ai video generate", "diffusion", "मोशन ट्रांसफर"]):
        mode_id = "MODE_09_GENERATIVE_MOTION_TRANSFER"
    elif any(k in low for k in ["reference video", "reference-based", "copy style", "like this reel", "रेफरेंस"]):
        mode_id = "MODE_08_REFERENCE_BASED_EDITING"
    elif any(k in low for k in ["long video", "convert this long", "podcast to short", "clip", "shorts banao", "लंबे वीडियो"]):
        mode_id = "MODE_07_LONG_TO_SHORT"
    elif any(k in low for k in ["remove the presenter background", "remove background", "बैकग्राउंड हटाओ", "background hatao", "floating 3d graphics around", "3d motion graphics talking-head", "spatial talking", "3d reel", "presenter background"]):
        mode_id = "MODE_02_SPATIAL_3D_TALKING_HEAD"
    elif any(k in low for k in ["ai tool explainer", "software explainer", "screen recording", "browser window", "app demo", "टूल एक्सप्लेनर"]):
        mode_id = "MODE_04_AI_TOOL_EXPLAINER"
    elif any(k in low for k in ["faceless", "educational video", "explainer", "infographic", "बिना चेहरे"]):
        mode_id = "MODE_03_FACELESS_EDUCATIONAL"
    elif any(k in low for k in ["3d animation", "three.js", "3d scene", "3d mockup", "3d camera", "3d एनीमेशन"]):
        mode_id = "MODE_06_3D_ANIMATION"
    elif any(k in low for k in ["motion graphics", "kinetic typography", "animated chart", "मोशन ग्राफिक्स"]):
        mode_id = "MODE_05_ADVANCED_MOTION_GRAPHICS"
    else:
        mode_id = "MODE_01_INTELLIGENT_TALKING_HEAD"

    mode = modes[mode_id]
    active_engines = []
    excluded = []
    for eid in mode["primary_engines"]:
        st = engine_status.get(eid, "UNKNOWN")
        if st in ("BLOCKED", "GPU EXECUTION BLOCKED") and not gpu_ok:
            excluded.append({"engine": eid, "reason": st})
        elif st == "BLOCKED":
            excluded.append({"engine": eid, "reason": st})
        else:
            active_engines.append({"engine": eid, "status": st})

    fallback_notice = None
    if mode_id == "MODE_09_GENERATIVE_MOTION_TRANSFER" and not gpu_ok:
        fallback_notice = (
            "MotionClone is GPU EXECUTION BLOCKED on this CPU-only VM (and lacks upstream LICENSE). "
            "Do NOT silently substitute keyframe animation as generative AI inference. Ask user before offering deterministic Remotion/Three.js."
        )
    elif mode_id == "MODE_08_REFERENCE_BASED_EDITING":
        fallback_notice = "MODE 08 is prepared as a placeholder only (no reference analysis/training implemented)."

    return {
        "intent": "production_mode_route",
        "request": text,
        "selected_mode": mode_id,
        "mode_label": mode["label"],
        "mode_status": mode["status"],
        "gpu_available": gpu_ok,
        "active_engines": active_engines,
        "excluded_engines": excluded,
        "selected_skills": mode["primary_skills"],
        "fallback_notice": fallback_notice,
        "render_profile_default": "preview (540x960, --gl=swangle --concurrency=1)" if "cpu-ok-software-webgl" in mode["compute_tier"] else "preview-then-final (1080x1920, 30fps)",
    }


def init_project(name: str, mode_id: str, objective: str, out_dir: Path) -> Path:
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()).strip("_") or "video_project"
    pdir = out_dir / safe
    pdir.mkdir(parents=True, exist_ok=True)
    proj = load_json(TEMPLATE_PATH)
    proj["project_name"] = safe
    proj["video_objective"] = objective
    proj["production_mode"] = mode_id
    proj["output_specifications"]["output_path"] = f"exports/{safe}_1080x1920_30fps.mp4"
    proj["rendering_configuration"]["engines_selected"] = [
        e["engine"] for e in route_request(mode_id).get("active_engines", [])
    ]
    out_file = pdir / "project.json"
    out_file.write_text(json.dumps(proj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_file


def validate_project_file(project_path: Path) -> tuple[bool, list[str]]:
    proj = load_json(project_path)
    schema = load_json(SCHEMA_PATH)
    errs = []
    for req in schema["required"]:
        if req not in proj:
            errs.append(f"Missing required field: {req}")
    valid_modes = schema["properties"]["production_mode"]["enum"]
    if proj.get("production_mode") not in valid_modes:
        errs.append(f"Invalid production_mode: {proj.get('production_mode')}")
    return len(errs) == 0, errs


def revise_scene(project_path: Path, scene_id: str, note: str) -> dict:
    proj = load_json(project_path)
    sc_status = proj.setdefault("checkpoints", {}).setdefault("scene_status", {})
    sc_status[scene_id] = {"state": "needs_revision", "note": note}
    proj["checkpoints"]["last_completed_stage"] = f"revision_requested:{scene_id}"
    project_path.write_text(json.dumps(proj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    preserved = [k for k, v in sc_status.items() if k != scene_id and v.get("state") == "rendered"]
    return {"revised_scene": scene_id, "preserved_rendered_scenes": preserved, "project": str(project_path)}


def main() -> int:
    parser = argparse.ArgumentParser(description="SAQIB Master Video Director CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_rt = sub.add_parser("route", help="Route a natural-language EN/HI/Hinglish request")
    p_rt.add_argument("--request", "-r", required=True)

    p_init = sub.add_parser("init", help="Initialize a reusable project JSON")
    p_init.add_argument("--name", required=True)
    p_init.add_argument("--mode", default="MODE_02_SPATIAL_3D_TALKING_HEAD")
    p_init.add_argument("--objective", default="Educational vertical reel")
    p_init.add_argument("--projects-dir", default=str(ROOT / "projects"))

    p_val = sub.add_parser("validate-project", help="Validate project JSON against standard schema")
    p_val.add_argument("--project", required=True)

    p_rev = sub.add_parser("revise-scene", help="Mark one scene for revision while keeping other checkpoints")
    p_rev.add_argument("--project", required=True)
    p_rev.add_argument("--scene", required=True)
    p_rev.add_argument("--note", default="Requested revision")

    sub.add_parser("capabilities", help="Print live hardware-checked engines, modes, and blocked items")

    args = parser.parse_args()
    if args.cmd == "route":
        print(json.dumps(route_request(args.request), indent=2, ensure_ascii=False))
    elif args.cmd == "init":
        p = init_project(args.name, args.mode, args.objective, Path(args.projects_dir))
        print(json.dumps({"created": str(p)}, indent=2))
    elif args.cmd == "validate-project":
        ok, errs = validate_project_file(Path(args.project))
        print(json.dumps({"valid": ok, "errors": errs}, indent=2))
        return 0 if ok else 1
    elif args.cmd == "revise-scene":
        print(json.dumps(revise_scene(Path(args.project), args.scene, args.note), indent=2))
    elif args.cmd == "capabilities":
        reg = load_json(REGISTRY_PATH)
        modes = load_json(MODES_PATH)["modes"]
        print(json.dumps({
            "cpu_count": os.cpu_count(),
            "gpu_available": detect_gpu_available(),
            "total_tracked_entries": len(reg["engines"]),
            "status_summary": reg.get("status_summary"),
            "phase8_spatial_libraries": [f"{l['id']}=={l['version']} ({l['status']})" for l in reg.get("phase8_spatial_libraries", [])],
            "modes": [{"id": m["id"], "status": m["status"]} for m in modes],
            "excluded_on_cpu": [e["id"] for e in reg["engines"] if e["status"] in ("BLOCKED", "GPU EXECUTION BLOCKED")],
        }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
