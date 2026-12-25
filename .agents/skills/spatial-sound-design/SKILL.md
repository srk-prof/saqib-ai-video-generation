---
name: spatial-sound-design
description: Local FFmpeg voice cleanup/normalization (-14 LUFS), clarity EQ, music ducking, procedural royalty-free SFX synthesis (whoosh/pop/click/impact), and clipping checks via engines/spatial_talking_head/sound_design.py.
---

# Spatial Sound Design

Executable CLI: [`engines/spatial_talking_head/sound_design.py`](../../../engines/spatial_talking_head/sound_design.py).

```bash
python3 engines/spatial_talking_head/sound_design.py sfx --kind whoosh -o /tmp/whoosh.wav
python3 engines/spatial_talking_head/sound_design.py filterchain --lufs -14
python3 engines/spatial_talking_head/sound_design.py check -i final_audio.wav
```

Complements Phase 5 [`intelligent-sound-design`](../intelligent-sound-design/SKILL.md) (`scripts/sync_sfx_cues.py` + Barty-Bart CC0 `.ogg` library). Zero unauthorized audio assets.
