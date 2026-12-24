#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Phase 4 Minimal Technical Verification Suite

Verifies:
  1. Dependencies (faster-whisper CPU int8, cv2, openai-whisper, ffmpeg, node)
  2. Python script syntax compile across Ghost Editor & Claude Shorts
  3. Node.js Remotion workspace checks
  4. Skill discovery & YAML frontmatter validation across .agents/skills/
  5. Transcription compatibility (Whisper->Shorts adapter + real faster-whisper CPU INT8)
  6. Synthetic segment-selection / boundary-snapping test (snap_boundaries.py)
  7. Ghost Editor 20 recipes, 7 style presets, and autocut.py execution check
  8. Claude Shorts 2-second Remotion caption template MP4 smoke render + FFprobe
"""

from __future__ import annotations

import json
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
GHOST_ROOT = REPO_ROOT / "engines" / "ghost-editor"
SHORTS_ROOT = REPO_ROOT / "engines" / "claude-shorts"
RESULTS_OUT = REPO_ROOT / "reports" / "phase4-tests.json"
SHORTS_FFPROBE_OUT = REPO_ROOT / "reports" / "phase4-claude-shorts-ffprobe.json"
SHORTS_SMOKE_MP4 = REPO_ROOT / "exports" / "smoke_claude_shorts_2s_1080x1920_30fps.mp4"


def run_cmd(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, check=check)


def check_dependencies() -> dict:
    import ctranslate2
    import cv2
    import faster_whisper
    import torch
    import whisper

    cpu_types = sorted(ctranslate2.get_supported_compute_types("cpu"))
    gpu_raw = run_cmd(["bash", str(SHORTS_ROOT / "scripts" / "detect_gpu.sh")]).stdout
    gpu_info = json.loads(gpu_raw)
    ok = ("int8" in cpu_types) and (not gpu_info["gpu_detected"] or True)
    return {
        "name": "Dependency & CPU compatibility check",
        "status": "PASS" if ok else "FAIL",
        "faster_whisper": faster_whisper.__version__,
        "ctranslate2": ctranslate2.__version__,
        "cpu_compute_types": cpu_types,
        "opencv_headless": cv2.__version__,
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "openai_whisper": whisper.__version__,
        "detect_gpu": gpu_info,
    }


def check_py_compile() -> dict:
    ghost_scripts = sorted((GHOST_ROOT / "scripts").glob("*.py"))
    shorts_scripts = sorted((SHORTS_ROOT / "scripts").glob("*.py"))
    errors = []
    for p in [*ghost_scripts, *shorts_scripts]:
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as exc:
            errors.append({"file": str(p.relative_to(REPO_ROOT)), "error": str(exc)})
    return {
        "name": "Python script syntax verification (py_compile)",
        "status": "PASS" if not errors else "FAIL",
        "ghost_editor_py_count": len(ghost_scripts),
        "claude_shorts_py_count": len(shorts_scripts),
        "errors": errors,
    }


def check_node_deps() -> dict:
    remotion_bin = SHORTS_ROOT / "remotion" / "node_modules" / ".bin" / "remotion"
    p3_remotion_bin = REPO_ROOT / "engines" / "remotion" / "node_modules" / ".bin" / "remotion"
    hf_bin = REPO_ROOT / "engines" / "hyperframes" / "node_modules" / ".bin" / "hyperframes"
    ok = remotion_bin.exists() and p3_remotion_bin.exists() and hf_bin.exists()
    hf_ver = run_cmd([str(hf_bin), "--version"]).stdout.strip()
    return {
        "name": "Node.js engine dependencies check",
        "status": "PASS" if ok else "FAIL",
        "claude_shorts_remotion_bin": remotion_bin.exists(),
        "phase3_remotion_bin": p3_remotion_bin.exists(),
        "phase3_hyperframes_version": hf_ver,
    }


def check_skills_discovery() -> dict:
    skills_dir = REPO_ROOT / ".agents" / "skills"
    found = []
    invalid = []
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        txt = skill_md.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---", txt, flags=re.S)
        if not m:
            invalid.append(skill_md.parent.name)
            continue
        fm = m.group(1)
        has_name = bool(re.search(r"^name:\s*\S+", fm, flags=re.M))
        has_desc = bool(re.search(r"^description:\s*\S+", fm, flags=re.M))
        if has_name and has_desc:
            found.append(skill_md.parent.name)
        else:
            invalid.append(skill_md.parent.name)

    required = ["ghost-intelligent-editor", "intelligent-shorts-editor", "intelligent-video-director"]
    ok = (not invalid) and all(r in found for r in required)
    return {
        "name": "Skill discovery & SKILL.md frontmatter check",
        "status": "PASS" if ok else "FAIL",
        "skill_count": len(found),
        "skills": found,
        "invalid": invalid,
        "phase4_required_present": all(r in found for r in required),
    }


def check_transcription_and_adapter(work: Path) -> dict:
    # 1. Test Phase 2 Whisper -> Claude Shorts JSON adapter
    src_json = REPO_ROOT / "reports" / "phase2_transcripts" / "phase2_demo_narration.json"
    out_shorts_json = REPO_ROOT / "reports" / "phase4_demo_shorts_transcript.json"
    run_cmd([
        sys.executable, str(REPO_ROOT / "scripts" / "whisper_to_shorts_json.py"),
        str(src_json), "-o", str(out_shorts_json),
    ])
    adapted = json.loads(out_shorts_json.read_text(encoding="utf-8"))

    # 2. Test real faster-whisper CPU INT8 via Claude Shorts transcribe.py on short 2.5s synthetic speech
    wav = work / "fw_test.wav"
    mp4 = work / "fw_test.mp4"
    run_cmd(["espeak-ng", "-v", "en-us", "-s", "150", "-w", str(wav), "Testing fast CPU captions."])
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", "color=c=#070a12:s=320x320:r=30:d=2.5",
        "-i", str(wav),
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", str(mp4),
    ])
    fw_out = work / "fw_transcript.json"
    res = run_cmd([
        sys.executable, str(SHORTS_ROOT / "scripts" / "transcribe.py"),
        str(mp4), "--output", str(fw_out), "--model", "tiny", "--device", "cpu", "--compute-type", "int8",
    ], check=False)
    fw_ok = res.returncode == 0 and fw_out.is_file()
    fw_data = json.loads(fw_out.read_text(encoding="utf-8")) if fw_ok else {"error": (res.stderr or res.stdout)[-300:]}

    ok = (
        len(adapted.get("captions", [])) >= 5
        and len(adapted.get("segments", [])) >= 1
        and fw_ok
        and fw_data.get("word_count", 0) >= 1
    )
    return {
        "name": "Transcription compatibility (adapter + faster-whisper CPU INT8)",
        "status": "PASS" if ok else "FAIL",
        "adapter_words": adapted.get("word_count", 0),
        "adapter_output": str(out_shorts_json.relative_to(REPO_ROOT)),
        "faster_whisper_model": "tiny (cpu int8)",
        "faster_whisper_ok": fw_ok,
        "faster_whisper_words": fw_data.get("word_count", 0) if fw_ok else 0,
        "faster_whisper_language": fw_data.get("language") if fw_ok else None,
        "faster_whisper_text": " ".join(s.get("text", "") for s in fw_data.get("segments", [])).strip() if fw_ok else fw_data.get("error"),
    }


def check_segment_snapping(work: Path) -> dict:
    transcript = REPO_ROOT / "reports" / "phase4_demo_shorts_transcript.json"
    src_video = REPO_ROOT / "exports" / "saqib_phase2_demo_1080x1920_30fps.mp4"
    segs_in = work / "candidates.json"
    segs_out = work / "snapped.json"
    # Candidate slightly misaligned mid-word -> snap_boundaries should snap to clean word/silence edges
    segs_in.write_text(json.dumps({
        "segments": [
            {"id": 1, "start": 0.4, "end": 7.6, "title": "Intro Hook", "score": 8.4}
        ]
    }, indent=2), encoding="utf-8")

    res = run_cmd([
        sys.executable, str(SHORTS_ROOT / "scripts" / "snap_boundaries.py"),
        "--segments", str(segs_in),
        "--transcript", str(transcript),
        "--input-video", str(src_video),
        "--output", str(segs_out),
    ], check=False)
    ok = res.returncode == 0 and segs_out.is_file()
    snapped = json.loads(segs_out.read_text(encoding="utf-8")) if ok else {"error": (res.stderr or res.stdout)[-300:]}
    return {
        "name": "Synthetic segment selection & audio-aware boundary snapping",
        "status": "PASS" if ok else "FAIL",
        "input_window": [0.4, 7.6],
        "snapped_result": snapped,
    }


def check_ghost_editor_assets() -> dict:
    recipes = sorted(p.name for p in (GHOST_ROOT / "recipes").iterdir() if p.is_dir())
    style_files = sorted((GHOST_ROOT / "styles").glob("*.json"))
    parsed_styles = []
    style_errors = []
    for sf in style_files:
        try:
            json.loads(sf.read_text(encoding="utf-8"))
            parsed_styles.append(sf.stem)
        except Exception as exc:
            style_errors.append({"file": sf.name, "error": str(exc)})

    # Execute autocut.py (read-only cut-plan) on Phase 2 demo video
    demo_mp4 = REPO_ROOT / "exports" / "saqib_phase2_demo_1080x1920_30fps.mp4"
    res = run_cmd([sys.executable, str(GHOST_ROOT / "scripts" / "autocut.py"), str(demo_mp4)], check=False)
    ok = len(recipes) >= 20 and len(parsed_styles) == 7 and not style_errors and res.returncode == 0
    return {
        "name": "Ghost Editor recipes, presets, and autocut.py check",
        "status": "PASS" if ok else "FAIL",
        "recipe_count": len(recipes),
        "recipes": recipes,
        "style_presets": parsed_styles,
        "style_errors": style_errors,
        "autocut_exit_code": res.returncode,
        "autocut_sample": (res.stdout or res.stderr).strip()[:220],
    }


def check_shorts_caption_render() -> dict:
    # Serve smoke_remotion_2s_1080x1920_30fps.mp4 over an ephemeral loopback HTTP server
    # (upstream VideoFrame.tsx passes clipSrc directly to <OffthreadVideo src={clipSrc} />)
    import functools
    import http.server
    import threading

    remotion_dir = SHORTS_ROOT / "remotion"
    src_bg = REPO_ROOT / "exports" / "smoke_remotion_2s_1080x1920_30fps.mp4"
    chrome_candidates = list((REPO_ROOT / "engines" / "remotion" / "node_modules" / ".remotion").rglob("chrome-headless-shell"))
    browser_exe = "/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").is_file() else (
        str(chrome_candidates[0]) if chrome_candidates else None
    )

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(src_bg.parent))
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(src_bg.parent), **kw)
        def log_message(self, *a):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    srv = threading.Thread(target=httpd.serve_forever, daemon=True)
    srv.start()

    props = {
        "clipSrc": f"http://127.0.0.1:{port}/{src_bg.name}",
        "sourceWidth": 1080,
        "sourceHeight": 1920,
        "crop": {"x": 0, "y": 0, "w": 1080, "h": 1920},
        "cropKeyframes": [],
        "captions": [
            {"text": "SAQIB", "startMs": 100, "endMs": 550},
            {"text": " PHASE", "startMs": 550, "endMs": 950},
            {"text": " FOUR", "startMs": 950, "endMs": 1350},
            {"text": " SHORTS", "startMs": 1350, "endMs": 1900},
        ],
        "captionStyle": "bold",
        "hookLine1": "INTELLIGENT SHORTS",
        "hookLine2": "CAPTION SMOKE TEST",
        "showProgressBar": True,
        "durationInSeconds": 2.0,
    }
    try:
        cmd = [
            str(remotion_dir / "node_modules" / ".bin" / "remotion"),
            "render", "src/index.ts", "ShortVideo", str(SHORTS_SMOKE_MP4),
            f"--props={json.dumps(props)}",
            "--codec=h264", "--pixel-format=yuv420p",
            "--concurrency=2", "--gl=swangle",
        ]
        if browser_exe:
            cmd.append(f"--browser-executable={browser_exe}")
        res = run_cmd(cmd, cwd=remotion_dir, check=False)
    finally:
        httpd.shutdown()
        httpd.server_close()

    if res.returncode != 0 or not SHORTS_SMOKE_MP4.is_file():
        return {
            "name": "Claude Shorts 2-second Remotion caption template render",
            "status": "FAIL",
            "exit_code": res.returncode,
            "error": (res.stderr or res.stdout)[-500:],
        }

    probe_raw = run_cmd(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(SHORTS_SMOKE_MP4)]).stdout
    probe = json.loads(probe_raw)
    SHORTS_FFPROBE_OUT.write_text(json.dumps(probe, indent=2) + "\n", encoding="utf-8")
    vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    w, h = vs["width"], vs["height"]
    ratio = Fraction(w, h)
    dur = float(probe["format"]["duration"])
    nb_frames = int(vs.get("nb_frames", "0"))
    fps = float(Fraction(vs["r_frame_rate"]))

    # Verify caption overlay actually changed pixels vs base smoke_remotion_2s
    def grab(p: Path, ts: float) -> np.ndarray:
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(p), "-frames:v", "1", "-vf", "scale=360:640", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True, check=True,
        )
        return np.frombuffer(r.stdout, dtype=np.uint8).reshape((640, 360, 3)).astype(np.float32)

    mad_vs_bg = round(float(np.mean(np.abs(grab(SHORTS_SMOKE_MP4, 1.0) - grab(src_bg, 1.0)))), 3)
    mad_motion = round(float(np.mean(np.abs(grab(SHORTS_SMOKE_MP4, 1.5) - grab(SHORTS_SMOKE_MP4, 0.3)))), 3)

    ok = (
        w == 1080 and h == 1920 and ratio == Fraction(9, 16)
        and abs(fps - 30.0) < 0.01 and 1.9 <= dur <= 2.1
        and vs.get("codec_name") == "h264" and vs.get("pix_fmt") in ("yuv420p", "yuvj420p")
        and mad_vs_bg > 2.0 and mad_motion > 1.0
    )
    return {
        "name": "Claude Shorts 2-second Remotion caption template render",
        "status": "PASS" if ok else "FAIL",
        "output_path": str(SHORTS_SMOKE_MP4.relative_to(REPO_ROOT)),
        "size_bytes": SHORTS_SMOKE_MP4.stat().st_size,
        "resolution": f"{w}x{h}",
        "aspect_ratio": f"{ratio.numerator}:{ratio.denominator}",
        "fps": round(fps, 3),
        "frames": nb_frames,
        "duration_s": round(dur, 3),
        "codec": vs.get("codec_name"),
        "pix_fmt": vs.get("pix_fmt"),
        "mad_vs_input_bg": mad_vs_bg,
        "motion_mad_0.3s_to_1.5s": mad_motion,
        "browser_reused": bool(browser_exe),
    }


def main() -> int:
    results = []
    with tempfile.TemporaryDirectory(prefix="saqib_p4_tests_") as td:
        work = Path(td)
        for fn in [
            check_dependencies,
            check_py_compile,
            check_node_deps,
            check_skills_discovery,
            lambda: check_transcription_and_adapter(work),
            lambda: check_segment_snapping(work),
            check_ghost_editor_assets,
            check_shorts_caption_render,
        ]:
            r = fn()
            results.append(r)
            print(f"[{r['status']}] {r['name']}")

    RESULTS_OUT.write_text(json.dumps({"tests": results}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Results written to {RESULTS_OUT.relative_to(REPO_ROOT)}")
    failed = [r for r in results if r["status"] != "PASS"]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
