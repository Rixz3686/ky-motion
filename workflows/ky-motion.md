---
description: Buat video animasi 3D vertikal 9:16 (story-drama, explainer-cutaway, what-if-doc, ironic-fable) menggunakan skill ky-motion
---

1. Aktifkan skill `ky-motion` (`skills/ky-motion/SKILL.md`).
2. Tentukan mode produksi (`story-drama`, `explainer-cutaway`, `what-if-doc`, atau `ironic-fable`) dan gaya subtitle (`karaoke_yellow`, `karaoke_pill`, atau `punch_caps`) sesuai topik user.
3. Tulis naskah + storyboard lengkap mengikuti `references/composition-patterns.md` (zona vertikal 9:16, kamera, lighting/mood, diegetic signs, audio cues), lalu minta persetujuan user sebelum render panjang.
4. Jalankan pipeline produksi: Edge TTS (`scripts/generate_tts.py`) -> Blender 5.x (`scripts/blender_scene_gen.py`) -> Pillow HUD/karaoke + FFmpeg (`scripts/render_video.py`) -> validasi (`scripts/validate_video.py`).
