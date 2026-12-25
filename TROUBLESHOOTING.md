# TROUBLESHOOTING — SAQIB AI VIDEO GENERATION 1.0

| Issue | Cause | Fix |
| --- | --- | --- |
| `ImportError: mediapipe.solutions` | `mediapipe 1.5.0` removed legacy `mp.solutions` | Use `from mediapipe.tasks.python import BaseOptions, vision` (`engines/spatial_talking_head/`). |
| OpenCV conflict (`cv2` crash / duplicate wheels) | Installing `mediapipe` without `--no-deps` pulls `opencv-contrib-python` | Always keep `opencv-python-headless==5.1.0.95` and install `mediapipe==1.5.0 --no-deps` (`scripts/setup.sh`). |
| `faster-whisper` `TypeError: metadata_errors` | Incompatible `av>=16` | Keep `av>=12,<16` (`15.1.0` pinned in `requirements.txt`). |
| Remotion Three.js blank/black frame on Linux | No hardware GPU | Pass `--gl=swangle --concurrency=1` (SwiftShader software WebGL2). |
| `MotionClone` reports `GPU EXECUTION BLOCKED` | CPU-only VM, Python `3.12 != 3.11.3`, no upstream `LICENSE` | Expected behavior. Run on an isolated CUDA GPU host with `engines/motionclone/environment-gpu.yaml`. |
| Slow 3D rendering on CPU | Dual-`ThreeCanvas` SwiftShader takes ~`67s` for `3s` at `540×960` | Iterate at `540×960` preview first; render final `1080×1920` once approved. Use scene checkpoints. |
| Faint background halo in elbow/armpit gaps | Lightweight `selfie_segmenter.tflite` CPU trade-off | Try Rembg `u2netp` backend (`engine="rembg"`), tune `confidence_threshold`, or use a contrasting studio wall. |
| Ubuntu FFmpeg older than `8.0.3` | `apt` ships `6.1.1-3ubuntu5` | Noted CVE-2026-8461 MagicYUV advisory; avoid untrusted MagicYUV inputs. |
| Missing `.tflite` / `.task` models in fresh VM | Weights are gitignored | Run `python3 engines/spatial_talking_head/download_models.py` (or `bash scripts/setup.sh`). |
