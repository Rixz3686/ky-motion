#!/usr/bin/env python3
"""Resilient Indonesian Edge TTS generator with scene caching, word timings, SRT, and optional BGM."""
import argparse
import asyncio
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

DEFAULT_VOICE = "id-ID-ArdiNeural"


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def format_srt_time(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt_from_words(words: list, max_words_per_cue: int = 4) -> str:
    if not words:
        return ""
    cues = []
    cur = []
    for w in words:
        if cur and (len(cur) >= max_words_per_cue or cur[-1].get("scene") != w.get("scene")):
            cues.append(cur)
            cur = []
        cur.append(w)
    if cur:
        cues.append(cur)

    lines = []
    for idx, cue in enumerate(cues, start=1):
        start = format_srt_time(cue[0]["start"])
        end = format_srt_time(max(cue[-1]["end"], cue[0]["start"] + 0.15))
        txt = " ".join(item["word"] for item in cue)
        lines.append(f"{idx}\n{start} --> {end}\n{txt}\n")
    return "\n".join(lines)


def build_bgm(out_wav: Path, duration: float, sr: int = 44100):
    n_samples = max(1, int(math.ceil(duration * sr)))
    freqs = [
        261.63, 329.63, 392.00, 440.00, 523.25, 440.00, 392.00, 329.63,
        293.66, 349.23, 440.00, 523.25, 587.33, 523.25, 440.00, 349.23,
    ]
    step_sec = 0.25
    audio = np.zeros(n_samples, dtype=np.float32)

    for i in range(int(math.ceil(duration / step_sec))):
        start_idx = int(i * step_sec * sr)
        note_len = min(int(0.45 * sr), n_samples - start_idx)
        if note_len <= 0:
            break
        lt = np.arange(note_len, dtype=np.float32) / sr
        f = freqs[i % len(freqs)]
        env = np.exp(-lt * 9.0) * (1.0 - np.exp(-lt * 180.0))
        tone = (
            np.sin(2 * np.pi * f * lt)
            + 0.25 * np.sin(2 * np.pi * 2 * f * lt) * np.exp(-lt * 18.0)
        ) * env
        audio[start_idx : start_idx + note_len] += 0.28 * tone

    bass_freqs = [130.81, 146.83, 164.81, 146.83]
    bass_step = 2.0
    for i in range(int(math.ceil(duration / bass_step))):
        start_idx = int(i * bass_step * sr)
        note_len = min(int(1.95 * sr), n_samples - start_idx)
        if note_len <= 0:
            break
        lt = np.arange(note_len, dtype=np.float32) / sr
        f = bass_freqs[i % len(bass_freqs)]
        env = np.exp(-lt * 1.4) * (1.0 - np.exp(-lt * 25.0))
        audio[start_idx : start_idx + note_len] += 0.20 * np.sin(2 * np.pi * f * lt) * env

    fade_in = min(int(0.5 * sr), n_samples)
    fade_out = min(int(1.2 * sr), n_samples)
    audio[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
    audio[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)

    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak * 0.75
    pcm = (audio * 32767.0).astype(np.int16)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


async def list_voices():
    import edge_tts

    voices = await edge_tts.list_voices()
    for v in voices:
        if v.get("Locale", "").lower().startswith(("id-id", "jv-id", "su-id")):
            print(f'{v.get("ShortName", "")} | {v.get("Gender", "")} | {v.get("Locale", "")}')
    print("\nIndonesian defaults: id-ID-ArdiNeural (male), id-ID-GadisNeural (female)")


async def synth_clip(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    volume: str,
    out_mp3: Path,
    words_json: Path,
    timeout_sec: float = 15.0,
    retries: int = 4,
):
    import edge_tts

    if out_mp3.exists() and out_mp3.stat().st_size > 1000 and words_json.exists():
        dur = probe_duration(out_mp3)
        words = json.loads(words_json.read_text(encoding="utf-8"))
        return dur, words

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    words = []
    last_err = None

    for attempt in range(retries):
        try:
            communicate = edge_tts.Communicate(
                text, voice, rate=rate, pitch=pitch, volume=volume
            )
            words = []

            async def _stream():
                with out_mp3.open("wb") as f:
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            f.write(chunk["data"])
                        elif chunk["type"] == "WordBoundary":
                            words.append(
                                {
                                    "word": chunk["text"],
                                    "offset": chunk["offset"] / 1e7,
                                    "duration": chunk["duration"] / 1e7,
                                }
                            )

            await asyncio.wait_for(_stream(), timeout=timeout_sec)
            if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                last_err = None
                break
        except Exception as exc:
            last_err = exc
            if out_mp3.exists():
                out_mp3.unlink()
            await asyncio.sleep(2.0 * (attempt + 1))

    if last_err is not None:
        raise last_err

    dur = probe_duration(out_mp3)
    if not words:
        raw_words = text.split()
        total_chars = max(1, sum(len(w) for w in raw_words))
        cur = 0.0
        for w in raw_words:
            wd = dur * (len(w) / total_chars)
            words.append({"word": w, "offset": cur, "duration": wd})
            cur += wd

    words_json.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    await asyncio.sleep(0.35)
    return dur, words


def concat_scenes_ffmpeg(clips_and_pauses: list, out_mp3: Path):
    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    inputs_count = 0

    for idx, (clip_path, pause_after) in enumerate(clips_and_pauses):
        cmd += ["-i", str(clip_path)]
        filter_parts.append(f"[{inputs_count}:a]")
        inputs_count += 1
        if pause_after > 0.01:
            cmd += [
                "-f", "lavfi",
                "-t", f"{pause_after:.3f}",
                "-i", "anullsrc=r=24000:cl=mono",
            ]
            filter_parts.append(f"[{inputs_count}:a]")
            inputs_count += 1

    concat_in = "".join(filter_parts)
    filter_complex = f"{concat_in}concat=n={inputs_count}:v=0:a=1[aout]"
    cmd += [
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        str(out_mp3),
    ]
    subprocess.run(cmd, check=True)


async def run_scenes(args):
    scenes_path = Path(args.scenes)
    scenes = json.loads(scenes_path.read_text(encoding="utf-8-sig"))
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Scenes JSON must be a non-empty list.")

    out_mp3 = Path(args.output)
    clips_dir = out_mp3.parent / "tts_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    timeline_scenes = []
    all_words = []
    clips_and_pauses = []
    cursor = 0.0

    for idx, sc in enumerate(scenes, start=1):
        sc_id = sc.get("id", idx)
        text = str(sc["text"]).strip()
        pause_after = float(sc.get("pause_after", 0.35))
        voice = sc.get("voice", args.voice)
        rate = sc.get("rate", args.rate)
        pitch = sc.get("pitch", args.pitch)
        volume = sc.get("volume", args.volume)

        clip_mp3 = clips_dir / f"scene_{idx:02d}.mp3"
        words_json = clips_dir / f"scene_{idx:02d}.words.json"
        dur, words = await synth_clip(text, voice, rate, pitch, volume, clip_mp3, words_json)

        sc_start = cursor
        sc_end = sc_start + dur + pause_after
        timeline_scenes.append(
            {
                "id": sc_id,
                "start": round(sc_start, 3),
                "speech_end": round(sc_start + dur, 3),
                "end": round(sc_end, 3),
                "text": text,
            }
        )
        for w in words:
            all_words.append(
                {
                    "scene": sc_id,
                    "word": w["word"],
                    "start": round(sc_start + w["offset"], 3),
                    "end": round(sc_start + w["offset"] + max(0.05, w["duration"]), 3),
                }
            )
        clips_and_pauses.append((clip_mp3, pause_after))
        cursor = sc_end

    concat_scenes_ffmpeg(clips_and_pauses, out_mp3)
    total_dur = probe_duration(out_mp3)

    if args.subtitles:
        srt_path = Path(args.subtitles)
        srt_path.parent.mkdir(parents=True, exist_ok=True)
        srt_path.write_text(build_srt_from_words(all_words), encoding="utf-8")
        print(f"Subtitles: {srt_path.resolve()}")

    if args.timings:
        timings_path = Path(args.timings)
        timings_path.parent.mkdir(parents=True, exist_ok=True)
        timings_path.write_text(
            json.dumps(
                {"duration": round(total_dur, 3), "scenes": timeline_scenes, "words": all_words},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Timings: {timings_path.resolve()}")

    if args.bgm:
        bgm_path = Path(args.bgm)
        build_bgm(bgm_path, total_dur + 0.5)
        print(f"BGM: {bgm_path.resolve()}")

    print(f"Audio: {out_mp3.resolve()} ({total_dur:.2f}s)")


async def run_single(args):
    source = Path(args.input)
    output = Path(args.output)
    if not source.is_file():
        raise FileNotFoundError(f"Input script not found: {source}")
    text = source.read_text(encoding="utf-8-sig").strip()
    if not text:
        raise ValueError("Input script is empty.")

    words_json = output.with_suffix(".words.json")
    dur, words = await synth_clip(
        text, args.voice, args.rate, args.pitch, args.volume, output, words_json
    )
    abs_words = [
        {
            "scene": 1,
            "word": w["word"],
            "start": round(w["offset"], 3),
            "end": round(w["offset"] + max(0.05, w["duration"]), 3),
        }
        for w in words
    ]

    if args.subtitles:
        srt_path = Path(args.subtitles)
        srt_path.parent.mkdir(parents=True, exist_ok=True)
        srt_path.write_text(build_srt_from_words(abs_words), encoding="utf-8")
        print(f"Subtitles: {srt_path.resolve()}")

    if args.timings:
        timings_path = Path(args.timings)
        timings_path.parent.mkdir(parents=True, exist_ok=True)
        timings_path.write_text(
            json.dumps(
                {
                    "duration": round(dur, 3),
                    "scenes": [{"id": 1, "start": 0.0, "speech_end": round(dur, 3), "end": round(dur, 3), "text": text}],
                    "words": abs_words,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Timings: {timings_path.resolve()}")

    if args.bgm:
        bgm_path = Path(args.bgm)
        build_bgm(bgm_path, dur + 0.5)
        print(f"BGM: {bgm_path.resolve()}")

    print(f"Audio: {output.resolve()} ({dur:.2f}s)")


def main():
    parser = argparse.ArgumentParser(description="Resilient Indonesian Edge TTS generator.")
    parser.add_argument("--input", help="UTF-8 narration text file")
    parser.add_argument("--scenes", help="JSON list of scenes [{id, text, pause_after}]")
    parser.add_argument("--output", help="Output MP3 path")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help=f"TTS voice (default: {DEFAULT_VOICE})")
    parser.add_argument("--rate", default="-5%", help="Speaking rate, e.g. -5%%, +0%%")
    parser.add_argument("--pitch", default="+0Hz", help="Voice pitch, e.g. +0Hz")
    parser.add_argument("--volume", default="+0%", help="Volume, e.g. +0%%")
    parser.add_argument("--subtitles", help="Optional output SRT path")
    parser.add_argument("--timings", help="Optional output timings.json path")
    parser.add_argument("--bgm", help="Optional procedural marimba BGM WAV path")
    parser.add_argument("--list-voices", action="store_true", help="List Indonesian voices")
    args = parser.parse_args()

    try:
        if args.list_voices:
            asyncio.run(list_voices())
            return
        if not args.output or (not args.input and not args.scenes):
            parser.error("--output and either --input or --scenes are required")
        if args.scenes:
            asyncio.run(run_scenes(args))
        else:
            asyncio.run(run_single(args))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
