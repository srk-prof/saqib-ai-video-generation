---
name: intelligent-sound-design
description: Frame-accurate CC0 sound-effect synchronization and loudness-safe mixing using Barty-Bart's CC0 Freesound SFX library, scripts/sync_sfx_cues.py, and ffmpeg-skill loudness.py (-14 LUFS).
---

# Intelligent Sound Design

Backed by verified local assets & scripts (zero paid APIs):
- CC0 SFX Library: [`.agents/skills/sound-effects/sfx/`](../sound-effects/sfx/) (all bundled `.ogg` files verified CC0 1.0 Public Domain per [`LICENSES.md`](../sound-effects/LICENSES.md))
- Cue mixer CLI: [`scripts/sync_sfx_cues.py`](../../../scripts/sync_sfx_cues.py) — mixes `whoosh`, `pop`, `click`, `riser`, `impact`, `tick`, `ding` cues onto MP4 at exact millisecond delays (AAC `48000 Hz` stereo, video stream-copied)
- Upstream workflow: [`sound-effects`](../sound-effects/SKILL.md) (`scripts/sound_pass.py`)
- Loudness mastering: `.agents/skills/ffmpeg-skill/scripts/loudness.py -I -14 --tp -1.0`
- Keep Mixkit runtime URLs and paid ElevenLabs SFX disabled unless approved.
