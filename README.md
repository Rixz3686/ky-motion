# KY Motion

Agent skill for creating vertical (9:16) Indonesian 3D animated storytelling, social-drama, speculative "what-if", and cutaway explainer videos using **Blender 5.x**, **Python/Pillow**, **Edge TTS**, and **FFmpeg**.

## About

`ky-motion` turns a topic or prompt into a complete short-form 9:16 production pipeline: hook-driven Indonesian narration, scene-by-scene storyboard, stylized low-poly/toon 3D renders, dynamic screen-space HUD & karaoke subtitles, normalized voice-over + ducked background music, and validated H.264/AAC MP4 output.

### Production Modes

| Mode | Camera Default | Cut Pace | Subtitle Style | Signature Elements |
|---|---|---|---|---|
| `story-drama` | Perspective 3D + ortho `ILUSTRASI` | 2.5–4s hard cuts | `karaoke_yellow` | Indonesian `gang`/`pos ronda`/`ruko`, floodwater reflections, callback ending |
| `explainer-cutaway` | Orthographic (`HORIZONTAL`) + 3/4 establishing | 4–7s smooth beats | `karaoke_pill` | Cross-sections, 3D yellow arrows, measurement brackets, citation placards |
| `what-if-doc` | Perspective 3D + schematic cards | 2–3.5s montage | `punch_caps` | `HARI N` progress counter, `Hari ke-N` cards, progressive palette decay |
| `ironic-fable` | Symmetrical / OTS 3D rooms + 2.5D cutouts | 3–4s hard cuts | `karaoke_yellow` | Top yellow hook banner, `SEKARANG` pill, flash/iris wipes, flashback |

### Key Features

- **Resilient Indonesian Edge TTS (`scripts/generate_tts.py`)**: Multi-scene (`--scenes`) & single-file (`--input`) synthesis using `id-ID-ArdiNeural` / `id-ID-GadisNeural` with 15s per-scene timeout, 4x retry backoff, clip caching, word-level `timings.json`, SRT subtitles, and optional procedural marimba BGM (`--bgm`).
- **Blender 5.x Compatible (`scripts/blender_scene_gen.py`)**: Auto-selects `BLENDER_EEVEE` (5.0+) or `BLENDER_EEVEE_NEXT` (4.x), preserves pastel/toon colors with `Standard` view transform + linear sRGB conversion, sets `sensor_fit = "HORIZONTAL"` for 9:16 ortho framing, and includes peg-character & primitive helpers.
- **Dynamic Pillow HUD & Karaoke (`scripts/hud_overlay.py`)**: Renders `ILUSTRASI`/`SEKARANG` status badges, `HARI N` counters, hook banners, callout pills, measurement brackets, and synced word-level subtitles (`karaoke_yellow`, `karaoke_pill`, `punch_caps`).
- **Direct FFmpeg Compositing & Validation (`scripts/render_video.py`, `scripts/validate_video.py`)**: Auto-detects `blender.exe` on Windows, pipes overlays via `rawvideo` stdin, normalizes VO to `-14 LUFS`, ducks BGM, and validates output streams with `ffprobe` + `ffmpeg -v error`.

## Installation

### Skills CLI

```bash
npx skills add Rixz3686/ky-motion
```

### Antigravity CLI (Manual)

Copy `skills/ky-motion` and `workflows/ky-motion.md` into your local Antigravity directories:

- Skill: `skills/ky-motion/` -> `~/.gemini/antigravity-cli/skills/ky-motion/`
- Slash command (`/ky-motion`): `workflows/ky-motion.md` -> `~/.agents/workflows/ky-motion.md`

### Claude Code / Project-Level

Copy `skills/ky-motion/` into `.claude/skills/ky-motion/` or `.agents/skills/ky-motion/` inside your project.

## Prerequisites

- **Python 3.10+**
- **Blender 4.x / 5.x** (on `PATH` or installed in `C:\Program Files\Blender Foundation\` on Windows)
- **FFmpeg & FFprobe** on `PATH`

Install Python dependencies:

```bash
python -m pip install -r skills/ky-motion/requirements.txt
```

## Usage

### Slash Command / Agent Invocation

```text
/ky-motion Buat video 75 detik mode story-drama tentang warga yang ngeyel soal saluran air mampet.
```

```text
/ky-motion Buat explainer cutaway 60 detik tentang cara kerja panel surya di atap rumah.
```

```text
/ky-motion Buat what-if-doc 90 detik: Semisal listrik seluruh Jawa mati selama 14 hari.
```

### Manual Demo Render

```bash
python skills/ky-motion/scripts/render_video.py --config skills/ky-motion/examples/demo-project.json
```

## Repository Structure

```text
ky-motion/
├── LICENSE
├── README.md
├── .gitignore
├── workflows/
│   └── ky-motion.md
└── skills/
    └── ky-motion/
        ├── SKILL.md
        ├── README.md
        ├── requirements.txt
        ├── examples/
        │   ├── demo-project.json
        │   └── scenes-sample.json
        ├── references/
        │   ├── audio-design.md
        │   ├── composition-patterns.md
        │   ├── rendering.md
        │   ├── style-dna.json
        │   └── visual-style.md
        ├── scripts/
        │   ├── blender_scene_gen.py
        │   ├── generate_tts.py
        │   ├── hud_overlay.py
        │   ├── render_video.py
        │   └── validate_video.py
        └── templates/
            └── storyboard-template.md
```

## License

See [LICENSE](./LICENSE).
