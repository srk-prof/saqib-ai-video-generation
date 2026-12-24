#!/usr/bin/env python3
"""
MotionClone Hardware & Configuration Compatibility Checker.

Validates config.template.json and environment-gpu.yaml, probes actual local
CPU/RAM/disk/Python/PyTorch/CUDA/VRAM availability, and honestly reports
`GPU EXECUTION BLOCKED` when CUDA GPU requirements are not met.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "config.template.json"
ENV_YAML_PATH = HERE / "environment-gpu.yaml"


def detect_gpu() -> dict:
    smi = shutil.which("nvidia-smi")
    if not smi:
        return {"gpu_detected": False, "reason": "nvidia-smi not found"}
    try:
        out = subprocess.check_output(
            [smi, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
            text=True,
            timeout=5,
        ).strip()
        if not out:
            return {"gpu_detected": False, "reason": "no GPU returned by nvidia-smi"}
        name, vram_mb, driver = [x.strip() for x in out.splitlines()[0].split(",")]
        return {
            "gpu_detected": True,
            "name": name,
            "vram_gb": round(float(vram_mb) / 1024.0, 2),
            "driver": driver,
        }
    except Exception as exc:
        return {"gpu_detected": False, "reason": str(exc)}


def main() -> int:
    assert CONFIG_PATH.is_file(), f"Missing {CONFIG_PATH}"
    assert ENV_YAML_PATH.is_file(), f"Missing {ENV_YAML_PATH}"
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    env_text = ENV_YAML_PATH.read_text(encoding="utf-8")

    # Disk & RAM
    usage = shutil.disk_usage(HERE)
    free_disk_gb = round(usage.free / (1024 ** 3), 2)
    py_ver = platform.python_version()
    cuda_torch = False
    torch_ver = None
    try:
        import torch  # type: ignore

        torch_ver = torch.__version__
        cuda_torch = bool(torch.cuda.is_available())
    except Exception:
        pass

    gpu = detect_gpu()
    blockers = []
    if not gpu.get("gpu_detected"):
        blockers.append("No NVIDIA GPU detected (CUDA unavailable)")
    elif gpu.get("vram_gb", 0) < cfg["requirements"]["recommended_vram_gb"]:
        blockers.append(
            f"GPU VRAM {gpu.get('vram_gb')} GB < recommended {cfg['requirements']['recommended_vram_gb']} GB"
        )
    if not cuda_torch:
        blockers.append(f"Current PyTorch ({torch_ver}) has cuda=False")
    if not py_ver.startswith("3.11."):
        blockers.append(
            f"Workspace Python {py_ver} differs from MotionClone's pinned Python 3.11.3 (requires isolated conda env)"
        )
    if free_disk_gb < cfg["requirements"]["min_free_disk_gb"]:
        blockers.append(f"Free disk {free_disk_gb} GB < {cfg['requirements']['min_free_disk_gb']} GB")

    manifest_ok = all(
        token in env_text for token in ["python=3.11.3", "pytorch=2.0.1", "pytorch-cuda=11.8", "diffusers==0.16.0", "transformers==4.28.1"]
    )

    report = {
        "engine": cfg["engine_id"],
        "repository": cfg["repository"],
        "pinned_commit": cfg["pinned_commit"],
        "manifest_valid": manifest_ok and bool(cfg.get("required_models")),
        "status": "READY_FOR_GPU_INFERENCE" if not blockers else "GPU EXECUTION BLOCKED",
        "integration_state": "READY" if not blockers else "INTEGRATION PREPARED — GPU EXECUTION BLOCKED",
        "environment": {
            "python": py_ver,
            "torch": torch_ver,
            "torch_cuda_available": cuda_torch,
            "free_disk_gb": free_disk_gb,
            "cpu_count": os.cpu_count(),
            "gpu": gpu,
        },
        "blockers": blockers,
    }
    print(json.dumps(report, indent=2))
    return 0 if manifest_ok else 1


if __name__ == "__main__":
    sys.exit(main())
