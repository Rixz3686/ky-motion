# KY Motion

Vertical (9:16) Indonesian 3D animated storytelling, social-drama, speculative "what-if", and cutaway explainer pipeline powered by Blender 5.x, Python/Pillow, Edge TTS, and FFmpeg.

## Features

- 4 production modes distilled from real vertical 3D shorts: `story-drama`, `explainer-cutaway`, `what-if-doc`, `ironic-fable`.
- Resilient multi-scene Indonesian `edge-tts` (`id-ID-ArdiNeural` / `id-ID-GadisNeural`) with 15s timeout, 4x retry, clip caching, word-level `timings.json`, SRT output, and procedural marimba BGM.
- Blender 5.x compatible scene generator (`BLENDER_EEVEE`, `Standard` view transform, linear sRGB hex helper, `HORIZONTAL` ortho framing, peg-character & rain helpers).
- Dynamic per-frame Pillow compositor: `ILUSTRASI` / `SEKARANG` status badges, `HARI N` counters, hook banners, yellow callout pills, measurement brackets, and synced karaoke subtitles (`karaoke_yellow`, `karaoke_pill`, `punch_caps`).
- Direct FFmpeg `rawvideo` stdin piping + `-14 LUFS` audio normalization + FFprobe/FFmpeg validation.

## Requirements

- Python 3.10+ (`Pillow>=10.0`, `numpy>=1.26`, `edge-tts>=7.0.0`)
- Blender 4.x / 5.x (auto-detected on Windows under `C:\Program Files\Blender Foundation\`)
- FFmpeg & FFprobe on `PATH`

```bash
python -m pip install -r requirements.txt
```

## Quick Start

Invoke via `/ky-motion <topik video>` or run the demo pipeline manually:

```bash
python scripts/render_video.py --config examples/demo-project.json
```
