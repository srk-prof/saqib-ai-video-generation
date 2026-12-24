#!/usr/bin/env python3
"""
Phase 7 Lightweight Technical Verification Suite.

Verifies without rendering videos, downloading reference media, or running GPU inference:
1. MotionClone isolated config & YAML manifest validity (and zero unlicensed source files vendored)
2. Hardware capability detection via engines/motionclone/check_compatibility.py (GPU EXECUTION BLOCKED)
3. Dependency compatibility manifest validation (engines/dependency-compatibility.json)
4. Knowledge registry schema, 17 categories, 746 entries, CC0 license & unverified security notices
5. Discovery CLI queries via scripts/discover_video_skills.py
6. Duplicate repository detection & mattypark BLOCKED guard
7. Complete .agents/skills/*/SKILL.md frontmatter discovery (80/80 active skills)
8. Advanced motion routing & GPU-blocked fallback policy verification
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_OUT = ROOT / "reports" / "phase7-tests.json"

REQUIRED_17_CATEGORIES = [
    "AI video generation",
    "Talking-head editing",
    "Short-form editing",
    "Motion graphics",
    "Kinetic typography",
    "Three.js animation",
    "3D video production",
    "Educational explainers",
    "Audio and sound design",
    "Voice-over generation",
    "Storyboarding",
    "Visual storytelling",
    "Presenter segmentation",
    "Rotoscoping",
    "Video compositing",
    "Automated rendering",
    "Video quality control",
]


def run_json_cmd(cmd: list[str]) -> tuple[int, dict, str]:
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    data = {}
    if proc.stdout.strip():
        data = json.loads(proc.stdout)
    return proc.returncode, data, proc.stderr.strip()


def validate_skill_frontmatters() -> tuple[int, list[str]]:
    skills_dir = ROOT / ".agents" / "skills"
    invalid = []
    valid = 0
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        txt = skill_md.read_text(encoding="utf-8")
        if not txt.startswith("---\n"):
            invalid.append(f"{skill_md.parent.name}: missing opening ---")
            continue
        parts = txt.split("---", 2)
        if len(parts) < 3:
            invalid.append(f"{skill_md.parent.name}: missing closing ---")
            continue
        fm = parts[1]
        has_name = bool(re.search(r"^name:\s*\S+", fm, re.MULTILINE))
        has_desc = bool(re.search(r"^description:\s*\S+", fm, re.MULTILINE))
        if not (has_name and has_desc):
            invalid.append(f"{skill_md.parent.name}: missing name or description")
            continue
        valid += 1
    return valid, invalid


def main() -> int:
    results = []

    def record(test_id: str, name: str, passed: bool, status: str, evidence: dict | str) -> None:
        results.append(
            {
                "id": test_id,
                "name": name,
                "passed": passed,
                "status": status,
                "evidence": evidence,
            }
        )

    # T1: MotionClone config & YAML manifest (no unlicensed upstream source vendored)
    mc_dir = ROOT / "engines" / "motionclone"
    mc_files = sorted(p.name for p in mc_dir.iterdir() if p.is_file())
    expected_mc = {"MODEL_SETUP.md", "check_compatibility.py", "config.template.json", "environment-gpu.yaml"}
    mc_cfg = json.loads((mc_dir / "config.template.json").read_text(encoding="utf-8"))
    mc_yaml = (mc_dir / "environment-gpu.yaml").read_text(encoding="utf-8")
    no_unlicensed_py = [f for f in mc_files if f.endswith(".py") and f != "check_compatibility.py"]
    t1_ok = (
        expected_mc.issubset(set(mc_files))
        and mc_cfg.get("pinned_commit") == "8b3d937f005a90c2950c2ec96332fa5c34190c70"
        and "pytorch-cuda=11.8" in mc_yaml
        and "python=3.11.3" in mc_yaml
        and not no_unlicensed_py
    )
    record(
        "T1",
        "MotionClone source/config & isolated manifest validation",
        t1_ok,
        "VERIFIED" if t1_ok else "FAILED",
        {"files": mc_files, "pinned_commit": mc_cfg.get("pinned_commit"), "unlicensed_py_vendored": no_unlicensed_py},
    )

    # T2: Hardware capability detection via check_compatibility.py
    rc, compat, stderr = run_json_cmd([sys.executable, "engines/motionclone/check_compatibility.py"])
    t2_ok = (
        rc == 0
        and compat.get("manifest_valid") is True
        and compat.get("status") == "GPU EXECUTION BLOCKED"
        and compat.get("integration_state") == "INTEGRATION PREPARED — GPU EXECUTION BLOCKED"
        and compat.get("environment", {}).get("torch_cuda_available") is False
        and len(compat.get("blockers", [])) >= 1
    )
    record(
        "T2",
        "Hardware detection & GPU-blocked enforcement",
        t2_ok,
        "GPU EXECUTION BLOCKED" if t2_ok else "FAILED",
        {"rc": rc, "status": compat.get("status"), "env": compat.get("environment"), "blockers": compat.get("blockers"), "stderr": stderr},
    )

    # T3: Dependency compatibility manifest validation
    dep_path = ROOT / "engines" / "dependency-compatibility.json"
    dep_cfg = json.loads(dep_path.read_text(encoding="utf-8"))
    p8_items = dep_cfg.get("phase8_planned_dependencies_not_installed", [])
    none_p8_installed = all(item.get("installed") is False for item in p8_items)
    t3_ok = (
        len(dep_cfg.get("cpu_verified_stacks", [])) == 5
        and dep_cfg.get("isolated_gpu_blocked_stacks", [{}])[0].get("installed_in_workspace") is False
        and len(p8_items) == 4
        and none_p8_installed
    )
    record(
        "T3",
        "Dependency compatibility matrix & Phase 8 isolation check",
        t3_ok,
        "VERIFIED" if t3_ok else "FAILED",
        {"cpu_stacks": len(dep_cfg.get("cpu_verified_stacks", [])), "phase8_planned": len(p8_items), "none_p8_installed": none_p8_installed},
    )

    # T4: Knowledge registry generation & CC0 license verification
    cat_path = ROOT / "engines" / "video-skills-catalog.json"
    lic_path = ROOT / ".agents" / "skills" / "video-skills-discovery" / "UPSTREAM_LICENSE_CC0"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    all_unverified = all(s.get("independent_security_verified") is False for s in cat["skills"])
    t4_ok = (
        cat.get("total_entries") == 746
        and cat.get("categories") == REQUIRED_17_CATEGORIES
        and lic_path.is_file()
        and "CC0 1.0 Universal" in lic_path.read_text(encoding="utf-8")
        and all_unverified
    )
    record(
        "T4",
        "Knowledge registry schema, 17 categories, CC0 license & unverified security flag",
        t4_ok,
        "VERIFIED" if t4_ok else "FAILED",
        {
            "total_entries": cat.get("total_entries"),
            "categories_count": len(cat.get("categories", [])),
            "cc0_license_present": lic_path.is_file(),
            "all_entries_marked_unverified_security": all_unverified,
        },
    )

    # T5: Discovery CLI queries
    rc1, stats_out, _ = run_json_cmd([sys.executable, "scripts/discover_video_skills.py", "--stats", "--json"])
    rc2, three_out, _ = run_json_cmd([sys.executable, "scripts/discover_video_skills.py", "--category", "Three.js animation", "--limit", "5", "--json"])
    rc3, p8_out, _ = run_json_cmd([sys.executable, "scripts/discover_video_skills.py", "--phase8", "--exclude-installed", "--license-only", "--limit", "5", "--json"])
    t5_ok = (
        rc1 == 0 and stats_out.get("total_entries") == 746
        and rc2 == 0 and three_out.get("total_matches", 0) > 0 and three_out.get("returned") == 5
        and rc3 == 0 and p8_out.get("total_matches", 0) > 0
        and all(r.get("already_installed") is False and r.get("phase8_spatial_priority") is True for r in p8_out.get("results", []))
    )
    record(
        "T5",
        "Skill discovery CLI queries (--stats, --category, --phase8)",
        t5_ok,
        "VERIFIED" if t5_ok else "FAILED",
        {
            "threejs_matches": three_out.get("total_matches"),
            "phase8_licensed_candidates": p8_out.get("total_matches"),
            "sample_p8_repos": [r["repo_full_name"] for r in p8_out.get("results", [])],
        },
    )

    # T6: Duplicate repository detection & mattypark BLOCKED check
    rc_dup, dup_out, _ = run_json_cmd([sys.executable, "scripts/discover_video_skills.py", "--installed-only", "--json"])
    dup_map = {r["repo_full_name"]: r["project_status"] for r in dup_out.get("results", [])}
    t6_ok = (
        rc_dup == 0
        and dup_out.get("total_matches") == 7
        and dup_map.get("heygen-com/hyperframes") == "VERIFIED"
        and dup_map.get("kurbaitaev/ghost-editor") == "VERIFIED"
        and dup_map.get("AgriciDaniel/claude-shorts") == "VERIFIED"
        and dup_map.get("iart-ai/motion-skills") == "VERIFIED"
        and dup_map.get("Barty-Bart/motion-graphics") == "PARTIALLY COMPATIBLE"
        and dup_map.get("mattypark/Motion-graphics-skill") == "BLOCKED"
    )
    record(
        "T6",
        "Duplicate repository detection & license-blocked guard",
        t6_ok,
        "VERIFIED" if t6_ok else "FAILED",
        dup_map,
    )

    # T7: Complete skill frontmatter discovery (80/80 active skills)
    valid_count, invalid = validate_skill_frontmatters()
    sreg = json.loads((ROOT / "engines" / "skills-registry.json").read_text(encoding="utf-8"))
    t7_ok = valid_count == 80 and not invalid and sreg.get("total_active_skills") == 80
    record(
        "T7",
        "Complete Antigravity skill discovery & frontmatter validation",
        t7_ok,
        "VERIFIED" if t7_ok else "FAILED",
        {"valid_skill_mds": valid_count, "registry_total": sreg.get("total_active_skills"), "invalid": invalid},
    )

    # T8: Engine routing & GPU-blocked fallback policy
    reg = json.loads((ROOT / "engines" / "registry.json").read_text(encoding="utf-8"))
    reg_map = {e["id"]: e["status"] for e in reg["engines"]}
    amr_txt = (ROOT / ".agents" / "skills" / "advanced-motion-router" / "SKILL.md").read_text(encoding="utf-8")
    vrr_txt = (ROOT / ".agents" / "skills" / "video-rendering-router" / "SKILL.md").read_text(encoding="utf-8")
    t8_ok = (
        reg_map.get("motionclone") == "GPU EXECUTION BLOCKED"
        and reg_map.get("awesome-claude-video-skills") == "REGISTERED"
        and "DO NOT auto-select MotionClone" in amr_txt
        and "GPU EXECUTION BLOCKED" in amr_txt
        and "NOT MotionClone inference" in amr_txt
        and "advanced-motion-router" in vrr_txt
    )
    record(
        "T8",
        "Advanced motion routing & GPU-blocked fallback handling",
        t8_ok,
        "VERIFIED" if t8_ok else "FAILED",
        {
            "registry_motionclone_status": reg_map.get("motionclone"),
            "registry_catalog_status": reg_map.get("awesome-claude-video-skills"),
            "router_blocks_cpu_motionclone": "DO NOT auto-select MotionClone" in amr_txt,
            "vrr_cross_references_amr": "advanced-motion-router" in vrr_txt,
        },
    )

    passed_all = all(r["passed"] for r in results)
    report = {
        "suite": "phase7_ai_skills_verification",
        "overall_pass": passed_all,
        "passed_count": sum(1 for r in results if r["passed"]),
        "total_tests": len(results),
        "note": "T2 reports status 'GPU EXECUTION BLOCKED' intentionally and passes because hardware blocking is accurately detected and enforced.",
        "results": results,
    }
    REPORT_OUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT_OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if passed_all else 1


if __name__ == "__main__":
    sys.exit(main())
