#!/usr/bin/env python3
"""
Searchable CLI discovery tool for SAQIB AI Video Skills Catalog.

Reads engines/video-skills-catalog.json (CC0 1.0 selection sourced from
zhuyansen/awesome-claude-video-skills @ fb9d085d) and supports filtering by
category, keyword query, already-installed/tracked status, and Phase 8 Spatial
Talking Head priority.

IMPORTANT: Upstream security_grade metadata is NOT independently verified.
Always inspect LICENSE and source code before installing any candidate repo.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "engines" / "video-skills-catalog.json"


def load_catalog() -> dict:
    if not CATALOG_PATH.is_file():
        raise FileNotFoundError(f"Catalog not found: {CATALOG_PATH}")
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def filter_skills(
    skills: list[dict],
    category: str | None = None,
    query: str | None = None,
    installed_only: bool = False,
    exclude_installed: bool = False,
    phase8: bool = False,
    min_stars: int = 0,
    license_only: bool = False,
) -> list[dict]:
    results = []
    cat_l = category.lower() if category else None
    q_l = query.lower() if query else None

    for item in skills:
        if installed_only and item.get("project_status") == "NOT_INSTALLED_CANDIDATE":
            continue
        if exclude_installed and item.get("already_installed"):
            continue
        if phase8 and not item.get("phase8_spatial_priority"):
            continue
        if item.get("stars", 0) < min_stars:
            continue
        if license_only and item.get("license") in (None, "", "NOASSERTION"):
            continue
        if cat_l:
            cats = [c.lower() for c in item.get("categories", [])]
            if not any(cat_l in c for c in cats):
                continue
        if q_l:
            haystack = " ".join(
                [
                    str(item.get("repo_full_name") or ""),
                    str(item.get("description") or ""),
                    " ".join(item.get("categories") or []),
                    str(item.get("dependencies_hint") or ""),
                ]
            ).lower()
            if q_l not in haystack:
                continue
        results.append(item)

    results.sort(key=lambda x: x.get("stars", 0), reverse=True)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Search SAQIB AI Video Skills Catalog")
    parser.add_argument("--category", help="Filter by category substring (e.g. 'Talking-head', 'Three.js')")
    parser.add_argument("--query", "-q", help="Case-insensitive substring search in repo/description/deps")
    parser.add_argument("--installed-only", action="store_true", help="Show only repos already installed or tracked")
    parser.add_argument("--exclude-installed", action="store_true", help="Exclude already-installed repos")
    parser.add_argument("--phase8", action="store_true", help="Filter Phase 8 Spatial Talking Head priority candidates")
    parser.add_argument("--min-stars", type=int, default=0, help="Minimum GitHub star count")
    parser.add_argument("--license-only", action="store_true", help="Only show entries with explicit SPDX license")
    parser.add_argument("--stats", action="store_true", help="Print catalog summary statistics")
    parser.add_argument("--limit", type=int, default=20, help="Maximum results to print (default: 20)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    catalog = load_catalog()

    if args.stats:
        summary = {
            "source_repository": catalog["source_repository"],
            "source_pinned_commit": catalog["source_pinned_commit"],
            "license": catalog["license"],
            "total_entries": catalog["total_entries"],
            "known_installed_or_tracked_matches": catalog["known_installed_or_tracked_matches"],
            "phase8_spatial_priority_count": catalog["phase8_spatial_priority_count"],
            "category_count": len(catalog["categories"]),
            "category_counts": catalog["category_counts"],
            "upstream_security_grade_counts_unverified": catalog["upstream_security_grade_counts_unverified"],
            "duplicate_and_tracked_repos": catalog["duplicate_and_tracked_repos"],
        }
        if args.json:
            print(json.dumps(summary, indent=2, ensure_ascii=False))
        else:
            print(f"Catalog: {catalog['catalog_name']} ({catalog['total_entries']} entries)")
            print(f"Source:  {catalog['source_repository']} @ {catalog['source_pinned_commit'][:12]}")
            print(f"License: {catalog['license']}")
            print(f"Tracked/duplicate matches: {catalog['known_installed_or_tracked_matches']}")
            print(f"Phase 8 priority candidates: {catalog['phase8_spatial_priority_count']}")
            print("\nCategories (17):")
            for k, v in catalog["category_counts"].items():
                print(f"  - {k}: {v}")
            print("\nNOTICE: Upstream security_grade values are UNVERIFIED third-party metadata.")
        return 0

    matches = filter_skills(
        catalog["skills"],
        category=args.category,
        query=args.query,
        installed_only=args.installed_only,
        exclude_installed=args.exclude_installed,
        phase8=args.phase8,
        min_stars=args.min_stars,
        license_only=args.license_only,
    )
    limited = matches[: args.limit]

    if args.json:
        print(
            json.dumps(
                {
                    "total_matches": len(matches),
                    "returned": len(limited),
                    "security_notice": catalog["security_policy"],
                    "results": limited,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    print(f"Matches: {len(matches)} (showing {len(limited)})")
    print("NOTICE: Upstream security_grade is unverified; inspect LICENSE & code before installing.\n")
    for item in limited:
        lic = item.get("license") or "NONE"
        print(
            f"- {item['repo_full_name']} | ★{item['stars']} | lic={lic} | "
            f"status={item['project_status']} | hw={item['hardware_requirements']}"
        )
        print(f"  cats: {', '.join(item['categories'])}")
        print(f"  api:  {item['api_requirements']}")
        desc = (item.get("description") or "").replace("\n", " ").strip()
        if desc:
            print(f"  desc: {desc[:140]}{'...' if len(desc) > 140 else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
