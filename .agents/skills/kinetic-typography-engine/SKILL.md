---
name: kinetic-typography-engine
description: Programmatic kinetic typography using Remotion KineticKeyword.tsx, @remotion/captions, and Claude Shorts Bold/Bounce/Clean caption components with Whisper word-level timing.
---

# Kinetic Typography Engine

Backed by verified Remotion components and caption pipelines:
- [`engines/remotion/src/components/spatial/KineticKeyword.tsx`](../../../engines/remotion/src/components/spatial/KineticKeyword.tsx) — staggered spring reveal + active-word highlight pill driven by `SpeechWordCue[]`
- [`engines/claude-shorts/remotion/src/components/`](../../../engines/claude-shorts/remotion/src/components/) — `BoldCaptions.tsx`, `BounceCaptions.tsx`, `CleanCaptions.tsx`
- [`scripts/transcribe_audio.py`](../../../scripts/transcribe_audio.py) & [`scripts/whisper_to_shorts_json.py`](../../../scripts/whisper_to_shorts_json.py) — generate real word-level timestamps

Companion skills: [`remotion-captions`](../remotion-captions/SKILL.md), [`animation-principles`](../animation-principles/SKILL.md), [`professional-animation-timing`](../professional-animation-timing/SKILL.md).

Rules: Keep hero cues short (≤ 5–6 words per beat), maintain 9:16 title-safe margins, and pair Devanagari/Hindi text with installed `Lohit Devanagari` or bundled Inter/Roboto for Latin scripts.
