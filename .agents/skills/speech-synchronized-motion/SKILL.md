---
name: speech-synchronized-motion
description: Connects Whisper / faster-whisper word-level timestamps to Remotion KineticKeyword, AudioWaveform, Barty-Bart motion-broll, and iart-ai talking-head-b-roll workflows without paid transcription APIs.
---

# Speech-Synchronized Motion

Backed by real local pipelines:
- Transcription: [`scripts/transcribe_audio.py`](../../../scripts/transcribe_audio.py) (`openai-whisper 20250625`, CPU) or [`engines/claude-shorts/scripts/transcribe.py`](../../../engines/claude-shorts/scripts/transcribe.py) (`faster-whisper 1.2.1` CPU `int8`, `av 15.1.0`)
- Format adapter: [`scripts/whisper_to_shorts_json.py`](../../../scripts/whisper_to_shorts_json.py) (`{segments[], captions[]}`)
- Cue lookup: `activeWordIndex()` in [`engines/remotion/src/components/spatial/timing.ts`](../../../engines/remotion/src/components/spatial/timing.ts)
- Motion receivers: `KineticKeyword.tsx`, `AudioWaveform.tsx`
- Upstream workflows: [`motion-broll`](../motion-broll/SKILL.md), [`talking-head-b-roll`](../talking-head-b-roll/SKILL.md) (keep optional `ELEVENLABS_API_KEY` disabled)
