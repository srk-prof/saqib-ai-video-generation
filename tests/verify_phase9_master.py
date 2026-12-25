#!/usr/bin/env python3
"""
Phase 9 Lightweight End-to-End Master Integration Verification Suite.

Reuses existing verified Phase 1–8 smoke outputs (zero redundant re-rendering,
zero reference downloads, zero model training) and validates:
1. Master skill discovery & 96/96 valid SKILL.md frontmatters with zero drift
2. Natural-language routing across EN/HI/Hinglish (12 sample user requests)
3. All 9 production modes & MODE 08 (NOT IMPLEMENTED) / MODE 09 (GPU BLOCKED) guards
4. Standard project JSON schema init, validation & scene-3-only revision checkpoint
5. Unified final QC CLI (scripts/final_qc.py) across real exported MP4s
6. Live Python + Node + FFmpeg dependency availability & setup.sh syntax check
7. Persistent JSON registries & docs presence
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_OUT = ROOT / "reports" / "phase9-tests.json"


def run_cmd(cmd: list[str]) -> tuple[int, str, str]:
    p = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    return p.returncode, p.stdout, p.stderr


def main() -> int:
    results = []

    def rec(tid: str, name: str, passed: bool, status: str, evidence: dict | str) -> None:
        results.append({"id": tid, "name": name, "passed": passed, "status": status, "evidence": evidence})
        print(f"[{tid}] {status}: {name}")

    # T1: 96/96 skills & exact registry sync (no duplicates, no orphans)
    skills_dir = ROOT / ".agents" / "skills"
    actual = sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md"))
    invalid = []
    for s in actual:
        txt = (skills_dir / s / "SKILL.md").read_text(encoding="utf-8")
        parts = txt.split("---", 2)
        if not (len(parts) >= 3 and re.search(r"^name:\s*\S+", parts[1], re.M) and re.search(r"^description:\s*\S+", parts[1], re.M)):
            invalid.append(s)
    sreg = json.loads((ROOT / "engines" / "skills-registry.json").read_text(encoding="utf-8"))
    listed = [x for items in sreg["groups"].values() for x in items]
    t1_ok = (
        len(actual) == 96
        and sreg["total_active_skills"] == 96
        and not invalid
        and len(listed) == len(set(listed))
        and set(actual) == set(listed)
        and "saqib-master-video-director" in actual
    )
    rec("T1", "Master skill discovery & 96/96 registry parity", t1_ok, "VERIFIED" if t1_ok else "FAILED", {
        "actual_skills": len(actual), "registry_total": sreg["total_active_skills"],
        "invalid": invalid, "drift": len(set(actual) ^ set(listed)),
    })

    # T2: Natural-language routing across 12 commands (EN + HI + Hinglish)
    route_cases = [
        ("Edit my talking-head video.", "MODE_01_INTELLIGENT_TALKING_HEAD"),
        ("Create a 3D motion graphics talking-head reel.", "MODE_02_SPATIAL_3D_TALKING_HEAD"),
        ("Create an AI tool explainer.", "MODE_04_AI_TOOL_EXPLAINER"),
        ("Create a faceless educational video.", "MODE_03_FACELESS_EDUCATIONAL"),
        ("Add professional motion graphics.", "MODE_05_ADVANCED_MOTION_GRAPHICS"),
        ("Remove the presenter background.", "MODE_02_SPATIAL_3D_TALKING_HEAD"),
        ("Add floating 3D graphics around the presenter.", "MODE_02_SPATIAL_3D_TALKING_HEAD"),
        ("Convert this long video into shorts.", "MODE_07_LONG_TO_SHORT"),
        ("3D reel banao aur background hatao", "MODE_02_SPATIAL_3D_TALKING_HEAD"),
        ("मोशन ट्रांसफर वीडियो बनाओ", "MODE_09_GENERATIVE_MOTION_TRANSFER"),
        ("Render the final MP4.", None),
        ("Revise only scene number 3.", None),
        ("Show available editing capabilities.", None),
    ]
    failures = []
    for req, expected_mode in route_cases:
        rc, out, _ = run_cmd([sys.executable, "scripts/master_director.py", "route", "--request", req])
        if rc != 0:
            failures.append(f"{req}: rc={rc}")
            continue
        d = json.loads(out)
        if expected_mode is not None and d.get("selected_mode") != expected_mode:
            failures.append(f"{req}: got {d.get('selected_mode')} != {expected_mode}")
        if req == "Revise only scene number 3." and d.get("scene_id") != "scene_03":
            failures.append(f"revise scene id mismatch: {d}")
        if expected_mode == "MODE_09_GENERATIVE_MOTION_TRANSFER":
            if not d.get("excluded_engines") or "GPU EXECUTION BLOCKED" not in (d.get("fallback_notice") or ""):
                failures.append(f"MODE_09 GPU guard missing: {d}")
    t2_ok = not failures
    rec("T2", "Natural-language EN/HI/Hinglish routing & GPU-blocked fallback", t2_ok, "VERIFIED" if t2_ok else "FAILED", {
        "tested_requests": len(route_cases), "failures": failures,
    })

    # T3: Production modes registry & MODE 08/09 honesty checks
    modes = json.loads((ROOT / "workflows" / "production_modes.json").read_text(encoding="utf-8"))["modes"]
    mmap = {m["id"]: m["status"] for m in modes}
    t3_ok = (
        len(modes) == 9
        and mmap.get("MODE_08_REFERENCE_BASED_EDITING") == "NOT IMPLEMENTED"
        and mmap.get("MODE_09_GENERATIVE_MOTION_TRANSFER") == "GPU EXECUTION BLOCKED"
    )
    rec("T3", "All 9 production modes configured honestly", t3_ok, "VERIFIED" if t3_ok else "FAILED", mmap)

    # T4: Project schema init, validate & single-scene revision checkpointing
    with tempfile.TemporaryDirectory(prefix="saqib_p9_proj_") as td:
        rc1, out1, _ = run_cmd([
            sys.executable, "scripts/master_director.py", "init",
            "--name", "smoke_p9_project", "--mode", "MODE_02_SPATIAL_3D_TALKING_HEAD",
            "--objective", "Integration check", "--projects-dir", td,
        ])
        proj_path = Path(json.loads(out1)["created"])
        rc2, out2, _ = run_cmd([sys.executable, "scripts/master_director.py", "validate-project", "--project", str(proj_path)])
        # Mark scenes 1 and 2 rendered, then revise ONLY scene 3
        p = json.loads(proj_path.read_text(encoding="utf-8"))
        p["checkpoints"]["scene_status"] = {
            "scene_01": {"state": "rendered"},
            "scene_02": {"state": "rendered"},
            "scene_03": {"state": "rendered"},
        }
        proj_path.write_text(json.dumps(p, indent=2), encoding="utf-8")
        rc3, out3, _ = run_cmd([
            sys.executable, "scripts/master_director.py", "revise-scene",
            "--project", str(proj_path), "--scene", "scene_03", "--note", "Adjust framing",
        ])
        rev = json.loads(out3)
        t4_ok = (
            rc1 == 0 and rc2 == 0 and json.loads(out2)["valid"] is True
            and rc3 == 0 and sorted(rev["preserved_rendered_scenes"]) == ["scene_01", "scene_02"]
        )
        rec("T4", "Standard project JSON schema & scene-level checkpoint revision", t4_ok, "VERIFIED" if t4_ok else "FAILED", rev)

    # T5: Unified final QC CLI across real existing verified exports (Phases 1, 2, 5, 6, 8)
    exports_to_check = [
        ("exports/saqib_phase1_verification_1080x1920_30fps.mp4", 1080, 1920, None, None),
        ("exports/saqib_phase2_demo_1080x1920_30fps.mp4", 1080, 1920, None, None),
        ("exports/smoke_phase5_motion_4s_1080x1920_30fps.mp4", 1080, 1920, None, None),
        ("exports/smoke_phase6_threejs_2p5s_540x960_30fps.mp4", 540, 960, None, None),
        (
            "exports/smoke_phase8_spatial_3s_540x960_30fps.mp4", 540, 960,
            "reports/phase8_frames/phase8_visual_timeline.json",
            "reports/phase8_frames/tracking_phase8.json",
        ),
    ]
    qc_summary = []
    t5_ok = True
    for vp, w, h, tl, tr in exports_to_check:
        cmd = [sys.executable, "scripts/final_qc.py", "-v", vp, "--width", str(w), "--height", str(h)]
        if tl and (ROOT / tl).is_file():
            cmd += ["--timeline", tl]
        if tr and (ROOT / tr).is_file():
            cmd += ["--tracking", tr]
        rc, out, _ = run_cmd(cmd)
        d = json.loads(out) if out.strip() else {"automated_passed": False, "issues": ["empty_output"]}
        ok = rc == 0 and d.get("automated_passed") is True
        if not ok:
            t5_ok = False
        qc_summary.append({"video": vp, "passed": ok, "issues": d.get("issues", []), "duration_s": d.get("video", {}).get("duration_s")})
    rec("T5", "Unified final QC across verified Phases 1/2/5/6/8 exports", t5_ok, "VERIFIED" if t5_ok else "FAILED", {"checks": qc_summary})

    # T6: Dependency & setup.sh availability check
    dep_code = (
        "import numpy, PIL, scipy, torch, whisper, faster_whisper, av, cv2, mediapipe, rembg, onnxruntime; "
        "print('OK', torch.__version__, cv2.__version__, mediapipe.__version__, rembg.__version__, onnxruntime.__version__)"
    )
    rc_py, out_py, err_py = run_cmd([sys.executable, "-c", dep_code])
    rc_sh, _, err_sh = run_cmd(["bash", "-n", "scripts/setup.sh"])
    node_bins = {
        "remotion": (ROOT / "engines/remotion/node_modules/.bin/remotion").is_file(),
        "hyperframes": (ROOT / "engines/hyperframes/node_modules/.bin/hyperframes").is_file(),
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
        "yt-dlp": bool(shutil.which("yt-dlp")),
    }
    t6_ok = rc_py == 0 and rc_sh == 0 and all(node_bins.values())
    rec("T6", "Live runtime availability & setup.sh syntax validation", t6_ok, "VERIFIED" if t6_ok else "FAILED", {
        "python_stack": out_py.strip() or err_py.strip(),
        "setup_sh_syntax_ok": rc_sh == 0,
        "binaries": node_bins,
    })

    # T7: Permanent documentation & JSON validity
    req_docs = [
        "README.md", "AGENTS.md", "MASTER_SYSTEM.md", "USER_GUIDE.md",
        "CAPABILITIES.md", "TROUBLESHOOTING.md",
        "templates/project-schema.json", "templates/project.template.json",
        "workflows/production_modes.json",
        "engines/registry.json", "engines/skills-registry.json",
        "engines/dependency-compatibility.json", "engines/video-skills-catalog.json",
    ]
    missing = [d for d in req_docs if not (ROOT / d).is_file()]
    bad_json = []
    for jf in [d for d in req_docs if d.endswith(".json")]:
        try:
            json.loads((ROOT / jf).read_text(encoding="utf-8"))
        except Exception as exc:
            bad_json.append(f"{jf}: {exc}")
    t7_ok = not missing and not bad_json
    rec("T7", "Permanent documentation & JSON manifest integrity", t7_ok, "VERIFIED" if t7_ok else "FAILED", {
        "missing": missing, "bad_json": bad_json,
    })

    overall = all(r["passed"] for r in results)
    report = {
        "suite": "phase9_final_master_integration",
        "overall_pass": overall,
        "passed_count": sum(1 for r in results if r["passed"]),
        "total_tests": len(results),
        "results": results,
    }
    REPORT_OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nOVERALL: {'PASS' if overall else 'FAIL'} ({report['passed_count']}/{report['total_tests']})")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
