# Audio Design

- Narration is the primary information channel. Keep it crisp and intelligible on phone speakers.
- Style: conversational Indonesian storyteller (`story-drama` / `ironic-fable`), grounded documentary (`what-if-doc`), or clear friendly educator (`explainer-cutaway`), optionally alternating with brief voiced character lines.
- Reference pacing: ~150–165 WPM (`-5%` rate in Edge TTS).
- Background music: light marimba/pentatonic pluck or soft ambient synth bed, clearly ducked under voice-over (`bgm_volume: 0.14`, VO normalized to `-14 LUFS`).
- Synchronize SFX with visible events: pop/thud for entrances, whoosh/iris for transitions, `Srek`/`Krek` for physical actions, rain/water ambience for flood scenes, chime for payoff.
- Only use royalty-free, synthesized, or properly licensed music/SFX.

## Integrated Resilient Edge TTS

- Use `scripts/generate_tts.py` with either `--scenes scenes.json` (recommended for multi-scene timing sync + procedural `--bgm`) or `--input narration.txt`.
- Default male voice: `id-ID-ArdiNeural`; female alternative: `id-ID-GadisNeural`.
- Built-in 15s per-scene timeout, 4x retry with backoff, and clip caching in `work/tts_clips/` so WebSocket drops do not lose progress.
- Generates `narration.mp3`, `narration.srt`, and `timings.json` (exact scene boundaries + word-level timestamps for karaoke subtitles).
- `edge-tts` requires internet access and is not an offline engine.
