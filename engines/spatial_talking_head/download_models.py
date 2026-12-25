#!/usr/bin/env python3
"""
Idempotent downloader & SHA-256 verifier for lightweight Phase 8 MediaPipe models.

Reads engines/spatial_talking_head/model_manifest.json and saves files into
engines/spatial_talking_head/models/ (gitignored). Does NOT download heavyweight
GPU models or optional models unless --include-optional is passed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST_PATH = HERE / "model_manifest.json"
MODELS_DIR = HERE / "models"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download_models(include_optional: bool = False, update_checksums: bool = False) -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    report = []

    for m in manifest["models"]:
        if not m.get("required") and not include_optional:
            report.append({"id": m["id"], "status": "SKIPPED_OPTIONAL"})
            continue
        dest = MODELS_DIR / m["filename"]
        action = "CACHED"
        if not dest.is_file() or dest.stat().st_size == 0:
            tmp = dest.with_suffix(dest.suffix + ".part")
            urllib.request.urlretrieve(m["url"], tmp)
            tmp.replace(dest)
            action = "DOWNLOADED"
        digest = sha256_file(dest)
        size_mb = round(dest.stat().st_size / (1024 * 1024), 3)
        expected = m.get("sha256")
        if expected and digest != expected:
            raise RuntimeError(f"Checksum mismatch for {m['id']}: got {digest}, expected {expected}")
        if update_checksums and not expected:
            m["sha256"] = digest
        report.append(
            {
                "id": m["id"],
                "filename": m["filename"],
                "action": action,
                "size_mb": size_mb,
                "sha256": digest,
                "verified_match": True if not expected else (digest == expected),
            }
        )

    if update_checksums:
        MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    return {"models_dir": str(MODELS_DIR), "results": report}


def main() -> int:
    parser = argparse.ArgumentParser(description="Download lightweight Phase 8 MediaPipe models")
    parser.add_argument("--include-optional", action="store_true", help="Also download optional multiclass segmenter")
    parser.add_argument("--update-checksums", action="store_true", help="Record SHA-256 digests into model_manifest.json")
    args = parser.parse_args()
    out = download_models(include_optional=args.include_optional, update_checksums=args.update_checksums)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
