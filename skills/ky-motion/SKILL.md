---
name: ky-motion
description: Create vertical 9:16 Indonesian 3D animated storytelling, social-drama, speculative "what-if", and cutaway explainer videos using Blender 5.x, Python/Pillow dynamic HUD & karaoke subtitles, resilient Edge TTS, and FFmpeg.
---

# KY Motion

Director and technical producer for repeatable vertical (9:16) Indonesian 3D animated videos, combining stylized low-poly/toon 3D worlds with dynamic screen-space HUD, karaoke subtitles, and synced audio.

## Production Modes

Choose one primary mode per project (mix elements only when the story calls for an `ILUSTRASI` cutaway):

1. **`story-drama`** — Indonesian neighborhood fables & social irony (`gang`, `pos ronda`, `ruko`, `kali`, `jembatan`). Perspective 3D camera, 2.5–4s hard cuts, stylized 3D egg/bean peg-people with expressive 2D decal faces & high-contrast costume anchors, optional `ILUSTRASI` cutaway reveal, full-circle callback ending.
2. **`explainer-cutaway`** — Science/engineering mechanism explainer (septic tank, soil solarization, drain suction, blood vessel). Orthographic (`sensor_fit='HORIZONTAL'`) cross-sections & top-down clearance diagrams, 3D directional arrows, anthropomorphized elements/microbes, scientific citation placards.
3. **`what-if-doc`** — Second-person chronological simulation (`Semisal...`). Day milestone cards (`Hari ke-3`, `Hari ke-14`), top-right day/progress counter, dark-navy schematic/data cards, progressive mood-palette degradation.
4. **`ironic-fable`** — Enclosed 3D room comedy/twist (bedroom, office, cinema). Symmetrical & over-the-shoulder dialogue framing, top yellow hook banner, status pills (`SEKARANG`), diegetic wall clocks/calendars, graphic transitions (flash fade, iris wipe, desaturated flashback).

## Mandatory Workflow

1. **Clarify only essential missing info.** Defaults: Indonesian (`id-ID-ArdiNeural`, `-5%` rate), 60–100s, 9:16, 1080x1920, 30 fps.
2. **Select production mode & subtitle style.** Pick `story-drama`, `explainer-cutaway`, `what-if-doc`, or `ironic-fable`, and choose `karaoke_yellow`, `karaoke_pill`, or `punch_caps`.
3. **Fact-check when needed.** Separate verified facts from creative metaphors; never invent scientific/legal numbers.
4. **Write narration first.** Strong 0–5s hook (absurd action, contradiction, or `Semisal...`), clear escalation, mechanism/reveal, and ironic/educational payoff. Explain technical terms in everyday Indonesian.
5. **Generate resilient voice-over.** Use `scripts/generate_tts.py` (`--scenes` JSON or `--input` TXT) with per-scene timeouts, retries, caching, `WordBoundary` timings (`timings.json`), `narration.srt`, and optional procedural BGM (`--bgm`).
6. **Create storyboard.** Follow `templates/storyboard-template.md` and `references/composition-patterns.md` (specify mode, camera, vertical zones, lighting/mood, diegetic signs, HUD/subtitles, transitions, audio cues).
7. **Get user approval** before running a long final Blender render (draft preview allowed if requested).
8. **Build & render 3D scenes in Blender 5.x.** Use real 3D geometry, `Standard` view transform, linear sRGB-converted hex colors, `sensor_fit='HORIZONTAL'` for ortho shots, and procedural `update_scene(frame, t)` animation (avoid `action.fcurves` assumptions).
9. **Composite dynamic HUD + karaoke + audio via FFmpeg.** Use `scripts/render_video.py` / `scripts/hud_overlay.py` to pipe per-frame Pillow overlays (`rawvideo`) directly into FFmpeg with `-14 LUFS` normalized VO and ducked BGM.
10. **Validate output.** Run `scripts/validate_video.py` (FFprobe stream checks + `ffmpeg -v error` decode check). Clean temporary frames only after validation passes.
11. **Report honestly.** State exact outputs, duration, resolution, and any skipped/limited steps.

## References

- Visual & composition grammar (distilled from 7 training videos): `references/composition-patterns.md`
- Visual style & color tokens: `references/visual-style.md` and `references/style-dna.json`
- Audio & TTS pipeline: `references/audio-design.md`
- Blender 5.x & FFmpeg rendering rules: `references/rendering.md`
- Storyboard template: `templates/storyboard-template.md`

## Invocation Examples

`/ky-motion Buat video 75 detik mode story-drama tentang warga yang ngeyel soal saluran air mampet.`

`/ky-motion Buat explainer cutaway 60 detik tentang cara kerja panel surya di atap rumah.`

`/ky-motion Buat what-if-doc 90 detik: Semisal listrik seluruh Jawa mati selama 14 hari.`
