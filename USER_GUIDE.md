# USER GUIDE — SAQIB AI VIDEO GENERATION 1.0

## Natural-Language Requests (Not Native Slash Commands)

Ask Antigravity naturally in **English, Hindi, or Hinglish**. The [`saqib-master-video-director`](.agents/skills/saqib-master-video-director/SKILL.md) skill routes each request via `scripts/master_director.py`:

| Example Request | Routed Mode / Action |
| --- | --- |
| "Edit my talking-head video." | `MODE 01` — Intelligent Talking Head |
| "Create a 3D motion graphics talking-head reel." | `MODE 02` — Advanced 3D Spatial Talking Head |
| "Create a faceless educational video." | `MODE 03` — Faceless Educational Video |
| "Create an AI tool explainer." | `MODE 04` — AI Tool & Software Explainer |
| "Add professional motion graphics." | `MODE 05` — Advanced Motion Graphics |
| "Remove the presenter background." | `MODE 02` — MediaPipe / Rembg segmentation |
| "Add floating 3D graphics around the presenter." | `MODE 02` — Dual `ThreeCanvas` 9-layer occlusion |
| "Convert this long video into shorts." | `MODE 07` — Claude Shorts vertical clipping |
| "Render the final MP4." | Final `1080×1920` `30 fps` H.264/AAC export + `final_qc.py` |
| "Revise only scene number 3." | Invalidates only `scene_03` checkpoint |
| "Improve animation and sound design." | Timing + `sound_design.py` / CC0 SFX pass |
| "Show available editing capabilities." | Live `master_director.py capabilities` check |

## Starting Your First Real Video Project

1. **Place your source clip** in `assets/raw-footage/` (gitignored — private footage stays local).
2. **Initialize a project:**
   ```bash
   python3 scripts/master_director.py init --name my_first_reel --mode MODE_02_SPATIAL_3D_TALKING_HEAD --objective "AI education reel"
   ```
3. **Transcribe locally** (English / Hindi / Hinglish):
   ```bash
   python3 scripts/transcribe_audio.py --input assets/raw-footage/clip.mp4 --output projects/my_first_reel/transcript.json
   ```
4. **Generate visual timeline JSON:**
   ```bash
   python3 engines/spatial_talking_head/speech_to_graphics.py -i projects/my_first_reel/transcript.json -o projects/my_first_reel/timeline.json
   ```
5. **Preview first (`540×960`), inspect frames, then render final (`1080×1920`)** and run:
   ```bash
   python3 scripts/final_qc.py -v exports/my_first_reel_1080x1920_30fps.mp4 -t projects/my_first_reel/timeline.json
   ```

## Restoring in a Fresh Cloud VM

```bash
bash scripts/setup.sh
```
