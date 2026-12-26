# Rendering and Compositing (Blender 5.x + FFmpeg)

## Pipeline

1. `generate_tts.py` creates `work/narration.mp3`, `work/narration.srt`, `work/timings.json`, and optional `work/bgm.wav`.
2. Blender renders 3D scene frames (`frame_00001.png` or `frame_0001.png`) to `work/blender/`.
3. `render_video.py` pipes each Blender frame + dynamic per-frame Pillow HUD/karaoke overlay (`hud_overlay.py`) directly into FFmpeg `rawvideo` stdin and mixes normalized VO + ducked BGM.
4. `validate_video.py` checks streams with `ffprobe` and decode integrity with `ffmpeg -v error`.

## Blender 5.x Compatibility Rules

- **Render engine**: Use `"BLENDER_EEVEE"` on Blender 5.0+ and `< 4.0`, and `"BLENDER_EEVEE_NEXT"` only on Blender `4.x`.
- **Color fidelity**: Set `scene.view_settings.view_transform = "Standard"` and convert hex sRGB colors to linear RGB before setting Principled BSDF `Base Color`.
- **Portrait Orthographic Framing**: Set `cam.data.sensor_fit = "HORIZONTAL"` so `ortho_scale` directly equals horizontal width in Blender units on 1080x1920 frames.
- **Animation**: Prefer procedural per-frame updates (`for frame in range(1, total_frames + 1): update_scene(frame, t); render`) instead of mutating `action.fcurves` (changed in Blender 5.x layered actions).
- **Cylinder scaling**: Create cylinders with exact `radius` and `depth`, or scale `(1.0, 1.0, k)` — never apply `(r, r, k)` scale on a cylinder already created with `radius=r`.
- **Windows discovery**: `render_video.py` auto-detects `C:\Program Files\Blender Foundation\Blender *\blender.exe` when `blender` is not on `PATH`.

## Performance & Cleanup

- Draft previews: `720x1280`, `24 fps`, `12–16` Eevee samples.
- Final output: `1080x1920`, `30 fps`, `H.264` (`crf 20`, `yuv420p`), `AAC 192k`.
- Clean `work/blender/` PNG sequences only after `validate_video.py` passes.
