"""KY Motion — End-to-end TTS, Blender 5.x render, dynamic HUD/karaoke compositing, and validation."""
import argparse
import glob
import json
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

from hud_overlay import build_subtitle_groups, render_overlay_frame


def run(cmd):
    print("+", " ".join(map(str, cmd)))
    subprocess.run(list(map(str, cmd)), check=True)


def resolve_blender(cfg: dict) -> str:
    explicit = cfg.get("blender_executable")
    if explicit and Path(explicit).exists():
        return str(explicit)
    on_path = shutil.which("blender")
    if on_path:
        return on_path
    win_candidates = sorted(
        glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"),
        reverse=True,
    )
    if win_candidates:
        return win_candidates[0]
    raise FileNotFoundError(
        "Blender executable not found on PATH or C:\\Program Files\\Blender Foundation\\. Set blender_executable in config."
    )


def find_frame_file(frames_dir: Path, idx: int) -> Path:
    for fmt in (f"frame_{idx:05d}.png", f"frame_{idx:04d}.png"):
        p = frames_dir / fmt
        if p.exists():
            return p
    raise FileNotFoundError(f"Missing Blender frame {idx} in {frames_dir}")


def main():
    ap = argparse.ArgumentParser(description="Render KY Motion project end-to-end.")
    ap.add_argument("--config", required=True)
    ap.add_argument("--skip-blender", action="store_true", help="Reuse existing frames in work/blender")
    args = ap.parse_args()

    cfg_path = Path(args.config).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    base_dir = cfg_path.parent.parent if cfg_path.parent.name == "config" else cfg_path.parent
    work = Path(cfg.get("work_dir", str(base_dir / "work")))
    work.mkdir(parents=True, exist_ok=True)
    frames_dir = work / "blender"
    frames_dir.mkdir(parents=True, exist_ok=True)
    cfg["blender_frames_dir"] = str(frames_dir.resolve())

    # 1. Auto-TTS if needed
    timings_path = work / "timings.json"
    voiceover_path = cfg.get("voiceover")
    has_vo = bool(voiceover_path and Path(voiceover_path).exists())
    tts_script = Path(__file__).with_name("generate_tts.py").resolve()

    if not has_vo and (cfg.get("scenes_file") or cfg.get("narration_text")):
        gen_vo = work / "narration.mp3"
        gen_srt = work / "narration.srt"
        tts_cmd = [
            sys.executable, str(tts_script),
            "--output", str(gen_vo),
            "--voice", cfg.get("tts_voice", "id-ID-ArdiNeural"),
            "--rate", cfg.get("tts_rate", "-5%"),
            "--pitch", cfg.get("tts_pitch", "+0Hz"),
            "--volume", cfg.get("tts_volume", "+0%"),
            "--subtitles", str(gen_srt),
            "--timings", str(timings_path),
        ]
        if cfg.get("scenes_file"):
            sf = Path(cfg["scenes_file"])
            if not sf.is_absolute():
                sf = (cfg_path.parent / sf).resolve()
            tts_cmd += ["--scenes", str(sf)]
        else:
            nf = Path(cfg["narration_text"])
            if not nf.is_absolute():
                nf = (cfg_path.parent / nf).resolve()
            tts_cmd += ["--input", str(nf)]

        if cfg.get("auto_bgm") and not cfg.get("music"):
            bgm_wav = work / "bgm.wav"
            tts_cmd += ["--bgm", str(bgm_wav)]
            cfg["music"] = str(bgm_wav)

        run(tts_cmd)
        cfg["voiceover"] = str(gen_vo)

    timings = json.loads(timings_path.read_text(encoding="utf-8")) if timings_path.exists() else None
    if timings and not cfg.get("duration_seconds"):
        cfg["duration_seconds"] = float(timings["duration"])

    # 2. Blender 3D render
    tmp_cfg = work / "runtime-config.json"
    tmp_cfg.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    if not args.skip_blender:
        blender_exe = resolve_blender(cfg)
        scene_script = Path(cfg.get("blender_script", str(Path(__file__).with_name("blender_scene_gen.py")))).resolve()
        run([blender_exe, "-b", "--python", str(scene_script), "--", str(tmp_cfg.resolve())])

    # 3. Dynamic Pillow overlay + FFmpeg rawvideo pipe
    w, h, fps = int(cfg.get("width", 1080)), int(cfg.get("height", 1920)), int(cfg.get("fps", 30))
    duration = float(cfg.get("duration_seconds", 4.0))
    total_frames = max(2, int(round(duration * fps)))
    max_words = 2 if cfg.get("subtitle_style") == "punch_caps" else 3
    groups = build_subtitle_groups(timings["words"], max_words=max_words) if timings and timings.get("words") else None

    out_mp4 = Path(cfg.get("output", str(base_dir / "output" / "final_video.mp4")))
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
    ]
    has_vo_final = bool(cfg.get("voiceover") and Path(cfg["voiceover"]).exists())
    has_bgm_final = bool(cfg.get("music") and Path(cfg["music"]).exists())

    if has_vo_final:
        ffmpeg_cmd += ["-i", str(cfg["voiceover"])]
    if has_bgm_final:
        ffmpeg_cmd += ["-i", str(cfg["music"])]

    bgm_vol = float(cfg.get("bgm_volume", 0.14))
    if has_vo_final and has_bgm_final:
        ffmpeg_cmd += [
            "-filter_complex",
            f"[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[vo];[2:a]volume={bgm_vol}[bg];[vo][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-b:a", "192k",
        ]
    elif has_vo_final:
        ffmpeg_cmd += [
            "-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[aout]",
            "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-b:a", "192k",
        ]
    elif has_bgm_final:
        ffmpeg_cmd += [
            "-filter_complex", f"[1:a]volume={bgm_vol}[aout]",
            "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-b:a", "192k",
        ]
    else:
        ffmpeg_cmd += ["-map", "0:v"]

    ffmpeg_cmd += [
        "-c:v", "libx264", "-crf", str(cfg.get("crf", 20)),
        "-pix_fmt", "yuv420p", "-r", str(fps), "-shortest", str(out_mp4),
    ]

    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for f in range(1, total_frames + 1):
        t = (f - 1) / fps
        frame_path = find_frame_file(frames_dir, f)
        base_im = Image.open(frame_path).convert("RGBA")
        overlay_im = render_overlay_frame(cfg, t, timings, groups)
        comp = Image.alpha_composite(base_im, overlay_im).convert("RGB")
        proc.stdin.write(comp.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg compositing failed")

    # 4. Validate output
    val_script = Path(__file__).with_name("validate_video.py").resolve()
    val_cmd = [sys.executable, str(val_script), str(out_mp4)]
    if not (has_vo_final or has_bgm_final):
        val_cmd.append("--no-audio")
    run(val_cmd)
    print("Rendered & validated:", out_mp4.resolve())


if __name__ == "__main__":
    main()
