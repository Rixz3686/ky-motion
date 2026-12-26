# KY Motion — Visual Style Reference

## Style Category

Stylized 3D Low-Poly / Toon Miniature Diorama & Neighborhood Storytelling combined with 3D Kinetic Cutaways and 2D Screen-Space HUD/Karaoke Subtitles.

## Visual Language

- Toy-like Indonesian architectural & neighborhood environments (`gang`, `pos ronda`, `ruko`, `kali`, `kebun`, `kamar/kantor`).
- Clean cubic and primitive geometry with subtle bevels (`WeightedNormal` + `Bevel`).
- Stylized egg/bean peg-people: spherical heads, capsule/oval torsos, thin stick/capsule limbs, expressive 2D decal faces, and high-contrast costume anchors.
- Matte clay/plastic shaders (`Roughness ~0.82`) paired with glossy reflective floodwater/puddles when raining.
- Soft directional sunlight + ambient fill + soft shadows, shifting to dark-navy + amber streetlamps for night rain or bright clean studio light for `ILUSTRASI` cutaways.
- Use `Standard` view transform and linear sRGB-converted hex colors so pastel/toon tones stay faithful.

## Core Palette

| Role | Color |
|---|---|
| Grass | `#B8D89A`, `#9CC37D` |
| Asphalt / Road | `#7D8287`, `#4A4E54` |
| Floodwater (muddy) | `#5A4E42`, `#3F3A34` |
| Night sky | `#141D2E` |
| Warm walls | `#D8C6A6`, `#E6E2D8` |
| Terracotta roof | `#9E6B4B`, `#E86A38` |
| Studio background | `#EFEFEF` |
| HUD yellow | `#F7C948` |
| Gold / revenue | `#F6C844` |
| Expense / danger red | `#E54D3E` |
| Asset / water blue | `#3B66B8`, `#5299D3` |
| Profit green | `#2E9E5B`, `#68C182` |
| Primary ink / outline | `#181818` |
| Muted text | `#7A7A7A` |

## Composition for 1080x1920

- Top HUD region: `y=80–340` (`ILUSTRASI` badge, `HARI 90` counter, hook banner, diegetic signs).
- Main 3D stage: `y=350–1250`.
- Subtitle region: `y_center=1360` (~71% height, safe zone `1250–1480`).
- Bottom clearance: `y=1480–1920` (reflective water/ground, clear of Shorts/Reels/TikTok UI).

## Typography & Subtitles

- Bold geometric/humanist sans-serif (`Plus Jakarta Sans`, `Arial Bold`, `Segoe UI Bold`).
- **3 Subtitle Presets**:
  - `karaoke_yellow`: 1–4 words per screen, bold white + thick `#181818` stroke, active spoken word turns `#F7C948`.
  - `karaoke_pill`: 2–4 words per screen, active spoken word gets a rounded `#F7C948` background pill with `#181818` text.
  - `punch_caps`: 1–2 words per screen, ALL CAPS bold white + thick `#181818` stroke for rapid montage beats.

## Adaptation Rule

Preserve the visual grammar, never copy another video's exact story or numbers. Match props, environments, and lighting shifts to the topic.
