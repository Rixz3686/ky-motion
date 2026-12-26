"""Validate rendered MP4 streams and decode integrity via FFprobe + FFmpeg."""
import argparse
import json
import subprocess
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--no-audio", action="store_true", help="Allow video-only output")
    args = ap.parse_args()

    p = Path(args.video)
    if not p.exists() or p.stat().st_size == 0:
        raise SystemExit("FAIL: output file does not exist or is empty")

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
            "-of",
            "json",
            str(p),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(probe.stdout)
    print(json.dumps(data, indent=2))

    streams = data.get("streams", [])
    if not any(s.get("codec_type") == "video" for s in streams):
        raise SystemExit("FAIL: no video stream found")
    if not args.no_audio and not any(s.get("codec_type") == "audio" for s in streams):
        raise SystemExit("FAIL: no audio stream found")

    decode = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(p), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    if decode.returncode != 0 or decode.stderr.strip():
        raise SystemExit(f"FAIL: ffmpeg decode error: {decode.stderr.strip()}")

    print("PASS: video/audio streams valid and decode cleanly")


if __name__ == "__main__":
    main()
