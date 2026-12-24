---
name: video-skills-discovery
description: Searchable project knowledge registry covering 746 video skills from zhuyansen/awesome-claude-video-skills (CC0 1.0, pinned fb9d085d), organized into 17 categories with duplicate detection, license tracking, unverified security notices, and Phase 8 Spatial Talking Head prioritization via scripts/discover_video_skills.py.
---

# Video Skills Discovery

Queries the local searchable knowledge catalog [`engines/video-skills-catalog.json`](../../../engines/video-skills-catalog.json) sourced from [`zhuyansen/awesome-claude-video-skills`](https://github.com/zhuyansen/awesome-claude-video-skills) (`fb9d085d33ef2e03629d3073eb99ea75df8d30f9`, CC0 1.0 Universal — see [`UPSTREAM_LICENSE_CC0`](UPSTREAM_LICENSE_CC0)).

## CLI Usage

```bash
# Summary statistics across all 17 categories and duplicate matches
python3 scripts/discover_video_skills.py --stats

# Search Phase 8 Spatial Talking Head priority candidates with explicit SPDX licenses
python3 scripts/discover_video_skills.py --phase8 --exclude-installed --license-only --limit 15

# Search by category or keyword
python3 scripts/discover_video_skills.py --category "Presenter segmentation"
python3 scripts/discover_video_skills.py --category "Three.js animation" --query "shader" --limit 10

# Inspect already-installed and blocked matches (deduplication audit)
python3 scripts/discover_video_skills.py --installed-only --json
```

## 17 Organized Categories

`AI video generation` · `Talking-head editing` · `Short-form editing` · `Motion graphics` · `Kinetic typography` · `Three.js animation` · `3D video production` · `Educational explainers` · `Audio and sound design` · `Voice-over generation` · `Storyboarding` · `Visual storytelling` · `Presenter segmentation` · `Rotoscoping` · `Video compositing` · `Automated rendering` · `Video quality control`

## Mandatory Security & License Governance

1. **Do NOT bulk-install repositories** from this catalog. Only install a repository when explicitly required by a phase or user request.
2. **Do NOT trust upstream `security_grade` blindly.** All entries carry `independent_security_verified: false`. Notably, `mattypark/Motion-graphics-skill` is labeled `"safe"` upstream yet has **no `LICENSE` file** and is `BLOCKED` in this project.
3. **Check deduplication first.** Always run `--installed-only` or inspect `already_installed` / `project_status` before evaluating a repo to prevent duplicates with Phases 2–6.
4. **Preserve per-repo licenses.** CC0 1.0 covers only the list/grouping/text of `awesome-claude-video-skills`; every listed GitHub repository has its own license that must be inspected before copying code.
5. **No paid APIs without approval.** Check `api_requirements` and verify source code does not mandate paid API keys.
