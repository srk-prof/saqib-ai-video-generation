---
name: semantic-video-timeline
description: Structured 12-field Visual Timeline JSON schema and CLI validator converting Whisper JSON into executable scene timings, layer assignments, SFX cues, transitions, and rendering engine selections.
---

# Semantic Video Timeline

CLI validator & generator: [`engines/spatial_talking_head/speech_to_graphics.py`](../../../engines/spatial_talking_head/speech_to_graphics.py).

```bash
# Convert Whisper JSON -> validated 9-layer visual timeline JSON
python3 engines/spatial_talking_head/speech_to_graphics.py -i transcript.json -o timeline.json

# Validate an Antigravity-authored creative timeline JSON
python3 engines/spatial_talking_head/speech_to_graphics.py -i timeline.json --validate
```

Enforces required fields (`start_time`, `end_time`, `spoken_phrase`, `visual_concept`, `graphic_component`, `animation_type`, `presenter_position`, `foreground_layers`, `background_layers`, `sound_effect_cue`, `transition`, `rendering_engine`), monotonic timing, and valid `left|center|right` presenter layouts.
