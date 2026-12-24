---
name: multilingual-transcription
description: Local CPU-compatible multilingual speech transcription using OpenAI Whisper for Hindi, English, and Hinglish (mixed-language) audio. Produces timestamped SRT, VTT, and JSON transcripts with segment-level and word-level timing. No paid APIs required.
---

# Multilingual Transcription (`openai/whisper`)

Local, zero-cost, open-source speech recognition powered by [`openai/whisper`](https://github.com/openai/whisper) (`MIT License`, commit `86098128c0b4f24f0e2aa2994de830614b474227`) running on CPU-only PyTorch.

## Hardware-Aware Model Selection (4 vCPU, 15 GiB RAM, No GPU)

| Model | Disk Size | RAM Use | Hindi / Hinglish Quality | Recommended Use |
| --- | --- | --- | --- | --- |
| `tiny` | ~75 MB | ~1 GB | Low (English only advised) | Ultra-fast smoke checks |
| `base` | ~145 MB | ~1 GB | Moderate (good English, basic Hindi) | Default fast CPU transcription |
| `small` | ~480 MB | ~2 GB | **Good (recommended for Hindi/Hinglish)** | Production Reels/Shorts captions |
| `medium` | ~1.5 GB | ~5 GB | High (slow on 4 vCPUs) | Final high-accuracy master transcripts |

> Model weights are cached in `~/.cache/whisper/` outside the repository. **Never commit `.pt` model weights to Git.**

## Reusable CLI Helper

Run [`scripts/transcribe_audio.py`](../../scripts/transcribe_audio.py):

```bash
# Auto-detect language (English, Hindi, Hinglish/mixed) with word timestamps
python3 scripts/transcribe_audio.py input.wav --model base --word-timestamps --out-dir reports/transcripts

# Force Hindi transcription (Devanagari script)
python3 scripts/transcribe_audio.py hindi.wav --model small --language hi --word-timestamps --out-dir reports/transcripts

# Force English transcription
python3 scripts/transcribe_audio.py english.wav --model base --language en --word-timestamps --out-dir reports/transcripts

# Hinglish / mixed-language prompt bias
python3 scripts/transcribe_audio.py hinglish.wav --model small --language hi \
  --initial-prompt "Namaste doston, aaj hum AI video generation seekhenge in Hindi and English." \
  --word-timestamps --out-dir reports/transcripts
```

Outputs written to `--out-dir`:
- `<stem>.srt` — SubRip subtitles for burn-in via `ffmpeg-skill` (`caption.py`)
- `<stem>.vtt` — WebVTT subtitles for web/HTML players
- `<stem>.json` — Full structured transcript containing `language`, `language_probability`, `text`, `segments[]` (start/end/text), and `words[]` (word-level start/end/probability when enabled)

## Integration Rules

- Default to CPU (`device="cpu"`, `fp16=False`) when no CUDA GPU is detected.
- Never call paid transcription APIs without explicit user approval.
- After generating `.srt`, verify timestamps are monotonic and non-empty before burning captions onto video with `.agents/skills/ffmpeg-skill/scripts/caption.py` or `ffmpeg -vf subtitles=...`.
