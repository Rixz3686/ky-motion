"""KY Motion — Dynamic Pillow HUD, badges, measurement brackets, and karaoke subtitle engine."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def load_font(size: int, bold: bool = True):
    candidates = [
        "assets/fonts/PlusJakartaSans-ExtraBold.ttf" if bold else "assets/fonts/PlusJakartaSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_pill(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font,
    bg: str = "#F7C948",
    fg: str = "#181818",
    border: str = "#181818",
    pad_x: int = 28,
    pad_y: int = 14,
):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rw, rh = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = cx - rw // 2, cy - rh // 2
    x1, y1 = x0 + rw, y0 + rh
    r = rh // 2
    draw.rounded_rectangle((x0 + 4, y0 + 6, x1 + 4, y1 + 6), radius=r, fill=(0, 0, 0, 75))
    draw.rounded_rectangle((x0, y0, x1, y1), radius=r, fill=bg, outline=border, width=4)
    draw.text((cx - tw // 2 - bbox[0], cy - th // 2 - bbox[1]), text, font=font, fill=fg)


def draw_status_badge(
    draw: ImageDraw.ImageDraw,
    text: str,
    width: int,
    y: int = 130,
    bg=(24, 24, 24, 225),
    fg: str = "#FFFFFF",
):
    font = load_font(max(14, int(30 * (width / 1080.0))))
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 26, 12
    rw, rh = tw + pad_x * 2, th + pad_y * 2
    x0 = (width - rw) // 2
    y0 = y - rh // 2
    draw.rounded_rectangle((x0, y0, x0 + rw, y0 + rh), radius=rh // 2, fill=bg)
    draw.text((width // 2 - tw // 2 - bbox[0], y - th // 2 - bbox[1]), text, font=font, fill=fg)


def draw_day_counter(draw: ImageDraw.ImageDraw, label: str, progress: float, width: int):
    scale = width / 1080.0
    card_w, card_h = int(230 * scale), int(84 * scale)
    x0 = width - card_w - int(48 * scale)
    y0 = int(84 * scale)
    draw.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=int(18 * scale), fill=(20, 24, 34, 215))
    font = load_font(max(12, int(30 * scale)))
    draw.text((x0 + int(20 * scale), y0 + int(14 * scale)), label, font=font, fill="#FFFFFF")
    bar_x0 = x0 + int(20 * scale)
    bar_x1 = x0 + card_w - int(20 * scale)
    bar_y0 = y0 + int(56 * scale)
    bar_y1 = bar_y0 + int(10 * scale)
    draw.rounded_rectangle((bar_x0, bar_y0, bar_x1, bar_y1), radius=5, fill=(255, 255, 255, 65))
    fill_w = max(8, int((bar_x1 - bar_x0) * max(0.0, min(1.0, progress))))
    draw.rounded_rectangle((bar_x0, bar_y0, bar_x0 + fill_w, bar_y1), radius=5, fill="#F7C948")


def draw_hook_banner(draw: ImageDraw.ImageDraw, title: str, subtitle: str, width: int):
    scale = width / 1080.0
    x, y, cw = int(70 * scale), int(90 * scale), int(940 * scale)
    box_h = int(150 * scale)
    radius = int(24 * scale)
    draw.rounded_rectangle((x + 4, y + 7, x + cw + 4, y + box_h + 7), radius=radius, fill=(0, 0, 0, 45))
    draw.rounded_rectangle((x, y, x + cw, y + box_h), radius=radius, fill="#FFFFFF", outline="#181818", width=max(1, int(3 * scale)))
    draw.text((x + int(28 * scale), y + int(22 * scale)), title, font=load_font(max(12, int(36 * scale))), fill="#181818")
    if subtitle:
        draw.rounded_rectangle(
            (x + int(28 * scale), y + int(82 * scale), x + cw - int(28 * scale), y + int(128 * scale)),
            radius=int(12 * scale),
            fill="#F7C948",
            outline="#181818",
            width=max(1, int(2 * scale)),
        )
        draw.text((x + int(44 * scale), y + int(88 * scale)), subtitle, font=load_font(max(10, int(26 * scale))), fill="#181818")


def draw_measurement_bracket(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, label: str, font):
    draw.line([(x0, y), (x1, y)], fill="#F7C948", width=6)
    draw.line([(x0, y - 18), (x0, y + 18)], fill="#F7C948", width=6)
    draw.line([(x1, y - 18), (x1, y + 18)], fill="#F7C948", width=6)
    draw_pill(draw, (x0 + x1) // 2, y - 44, label, font, pad_x=22, pad_y=10)


def build_subtitle_groups(words: list, max_words: int = 3):
    groups = []
    cur = []
    for w in words:
        if cur and (len(cur) >= max_words or cur[-1].get("scene") != w.get("scene")):
            groups.append(cur)
            cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    return groups


def draw_karaoke_subtitles(
    draw: ImageDraw.ImageDraw,
    t: float,
    groups: list,
    font,
    width: int,
    y_center: int,
    style: str = "karaoke_yellow",
):
    active_group = None
    for g in groups:
        if g[0]["start"] - 0.05 <= t <= g[-1]["end"] + 0.12:
            active_group = g
            break
    if not active_group:
        return

    display_words = [
        w["word"].upper() if style == "punch_caps" else w["word"]
        for w in active_group
    ]
    space_w = draw.textlength(" ", font=font)
    word_widths = [draw.textlength(txt, font=font) for txt in display_words]
    total_w = sum(word_widths) + space_w * (len(display_words) - 1)

    if total_w > width - 100 and len(active_group) > 1:
        mid = len(active_group) // 2
        lines = [list(zip(active_group[:mid], display_words[:mid], word_widths[:mid])),
                 list(zip(active_group[mid:], display_words[mid:], word_widths[mid:]))]
    else:
        lines = [list(zip(active_group, display_words, word_widths))]

    line_h = int(72 * (width / 1080.0))
    start_y = y_center - (len(lines) - 1) * line_h // 2
    stroke_w = max(2, int(7 * (width / 1080.0)))

    for li, line in enumerate(lines):
        ltot = sum(item[2] for item in line) + space_w * (len(line) - 1)
        x = (width - ltot) / 2.0
        yc = start_y + li * line_h

        for w_meta, txt, ww in line:
            is_active = w_meta["start"] - 0.04 <= t <= w_meta["end"] + 0.06
            bbox = draw.textbbox((0, 0), txt, font=font)
            th = bbox[3] - bbox[1]
            ty = yc - th / 2 - bbox[1]

            if style == "karaoke_pill" and is_active:
                draw.rounded_rectangle(
                    (x - 12, yc - th / 2 - 10, x + ww + 12, yc + th / 2 + 12),
                    radius=14,
                    fill="#F7C948",
                )
                draw.text((x, ty), txt, font=font, fill="#181818")
            elif style == "karaoke_yellow" and is_active:
                draw.text((x, ty), txt, font=font, fill="#F7C948", stroke_width=stroke_w, stroke_fill="#181818")
            else:
                draw.text((x, ty), txt, font=font, fill="#FFFFFF", stroke_width=stroke_w, stroke_fill="#181818")

            x += ww + space_w


def render_overlay_frame(cfg: dict, t: float, timings: dict | None = None, groups: list | None = None) -> Image.Image:
    w, h = int(cfg.get("width", 1080)), int(cfg.get("height", 1920))
    scale = w / 1080.0
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if cfg.get("title"):
        draw_hook_banner(d, cfg["title"], cfg.get("hud_value", ""), w)

    for ov in cfg.get("overlays", []):
        if float(ov.get("start", 0)) <= t < float(ov.get("end", 9999)):
            kind = ov.get("type", "pill")
            if kind == "badge":
                draw_status_badge(d, ov["text"], w, y=int(ov.get("y", 130) * scale))
            elif kind == "day_counter":
                draw_day_counter(d, ov["text"], float(ov.get("progress", 0.5)), w)
            elif kind == "bracket":
                draw_measurement_bracket(
                    d,
                    int(ov.get("x0", 160) * scale),
                    int(ov.get("x1", 920) * scale),
                    int(ov.get("y", 690) * scale),
                    ov["text"],
                    load_font(max(12, int(36 * scale))),
                )
            else:
                draw_pill(
                    d,
                    int(ov.get("cx", 540) * scale),
                    int(ov.get("cy", 260) * scale),
                    ov["text"],
                    load_font(max(12, int(40 * scale))),
                )

    sub_style = cfg.get("subtitle_style", "karaoke_yellow")
    y_center = int(cfg.get("subtitle_y_center", 1360) * scale)
    font_sub = load_font(max(14, int(cfg.get("subtitle_font_size", 56) * scale)))

    if groups:
        draw_karaoke_subtitles(d, t, groups, font_sub, w, y_center, style=sub_style)
    elif cfg.get("subtitle"):
        txt = cfg["subtitle"].upper() if sub_style == "punch_caps" else cfg["subtitle"]
        bbox = d.textbbox((0, 0), txt, font=font_sub, stroke_width=max(2, int(6 * scale)))
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(
            ((w - tw) // 2, y_center - th // 2),
            txt,
            font=font_sub,
            fill="#FFFFFF",
            stroke_width=max(2, int(6 * scale)),
            stroke_fill="#181818",
        )
    return im


def main():
    ap = argparse.ArgumentParser(description="Render a single KY Motion HUD/subtitle PNG frame.")
    ap.add_argument("--config", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--timings", help="Optional timings.json path")
    ap.add_argument("--time", type=float, default=0.5, help="Timestamp in seconds")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    timings = json.loads(Path(args.timings).read_text(encoding="utf-8")) if args.timings else None
    groups = build_subtitle_groups(timings["words"]) if timings and timings.get("words") else None
    im = render_overlay_frame(cfg, args.time, timings, groups)
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print("HUD overlay:", out)


if __name__ == "__main__":
    main()
