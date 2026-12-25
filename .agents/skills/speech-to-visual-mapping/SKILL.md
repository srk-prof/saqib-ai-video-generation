---
name: speech-to-visual-mapping
description: Zero-cost deterministic Hindi, English, and Hinglish keyword extraction, concept detection, and component mapping from Whisper word-level transcripts via engines/spatial_talking_head/speech_to_graphics.py.
---

# Speech-to-Visual Mapping

Executable module: [`engines/spatial_talking_head/speech_to_graphics.py`](../../../engines/spatial_talking_head/speech_to_graphics.py).

Supports **Hindi (Devanagari)**, **English**, and **Hinglish (mixed Latin/Devanagari)** with bilingual stopword filtering, numeric/entity keyword scoring, and deterministic concept rules (`data_metric` → `AnimatedChart`, `comparison_carousel` → `CurvedCardCarousel3D`, `software_showcase` → `DeviceMockups3D`, `step_card` → `FloatingMediaCard`, `call_to_action` → `AnimatedCTA`, default → `KineticKeyword`). Zero paid LLM APIs required.
