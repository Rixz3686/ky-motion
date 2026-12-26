# KY Motion — Composition Patterns (Training Reference)

Distilled from 7 vertical (9:16) Indonesian 3D storytelling, social-drama, speculative documentary, and explainer videos.

## 1. The 4 Production Archetypes

| Mode | Camera Default | Cut Pace | Subtitle Style | Signature Elements |
|---|---|---|---|---|
| `story-drama` | Perspective 3D + ortho `ILUSTRASI` | 2.5–4s hard cuts | `karaoke_yellow` (1–3 words) | `gang`/`pos ronda`/`ruko`, floodwater reflections, callback ending |
| `explainer-cutaway` | Ortho (`sensor_fit='HORIZONTAL'`) + 3/4 establishing | 4–7s smooth beats | `karaoke_pill` (2–4 words) | Soil/pipe cross-sections, 3D yellow arrows, citation placard |
| `what-if-doc` | Perspective 3D + schematic 2D/3D cards | 2–3.5s montage | `punch_caps` (1–2 words ALL CAPS) | `HARI 10` counter, `Hari ke-N` cards, progressive palette decay |
| `ironic-fable` | Symmetrical / OTS 3D rooms + 2.5D cutouts | 3–4s hard cuts | `karaoke_yellow` or white stroke | Top yellow hook banner, `SEKARANG` pill, flash/iris wipes, flashback |

## 2. Camera & Shot Grammar

- **Perspective vs Orthographic**:
  - Use **Perspective** for human drama, dialogue, alley/room establishing shots, OTS framing, and prop inserts.
  - Use **Orthographic** (`cam.data.sensor_fit = "HORIZONTAL"`) for top-down clearance diagrams (`6 METER LEBIH`, `10 METER SNI`) and flat side-on cross-sections (soil layers, drain suction, septic chambers).
- **6 Core Shot Types**:
  1. **High-angle 3/4 establishing**: grounds the neighborhood/farm/street (`Gang Melati`, `Jakarta Utara`, farm beds).
  2. **Medium dialogue / reaction portrait**: upper torso + expressive face snaps (angry V-brows -> stunned O-mouth).
  3. **Tight prop / clue insert**: electric meter, water-depth ruler, floating styrofoam crumbs, iron hook, official letter.
  4. **Foreground-background depth shot**: main character acting in foreground while skeptic glares from background (or eavesdropping past a neighbor's shoulder).
  5. **`ILUSTRASI` / Cutaway reveal**: switches to clean bright studio/cross-section (blood vessel `PANGKALAN OJEK`, underground soil heat arrows, drain pressure flow) with top-center `ILUSTRASI` badge.
  6. **Ending anchor**: either aerial drone pull-back revealing the full world or a lingering static shot on a symbolic prop (unused iron hook in rain, `SEKARANG` `03:00` clock).
- **Cut Rhythm**: Default to clean hard cuts every 2.5–4 seconds. Reserve camera shake/blur for physical impacts (bridge crack) and slow push/pull for reveals.

## 3. Vertical Safe Zones (1080x1920)

- **Top 0–18% (`y=80–340`)**: Status/context HUD (`ILUSTRASI`, `HARI 90`, `JAKARTA UTARA`, hook banner) and diegetic architectural/street signs (`POS RONDA RT 05`, `JEMBATAN HARAPAN`).
- **Middle 18–65% (`y=350–1250`)**: Primary 3D characters, faces, props, and cutaways. Keep key faces above `y=1150`.
- **Lower-middle 65–76% (`y=1250–1480`)**: Centered subtitles (`y_center=1360` default), always above TikTok/Reels/Shorts bottom UI dead zones.
- **Bottom 76–100% (`y=1480–1920`)**: Ground plane, reflective floodwater puddles, river water, floor/furniture, platform UI clearance.

## 4. Character & Environment Grammar

- **Peg/Egg-Bean Characters**: Large rounded head with subtle dark outline, oval/pill torso, thin stick/capsule limbs with ball hands/feet.
- **Expressive 2D Face Decals**: Dot or almond eyes, reactive brows (angry V, worried arch), pink blush ovals, simple mouths (smile, frown, O-shock, wavy dizzy), plus prop states (dark eye-bags, sweat drops).
- **High-Contrast Focal Costumes**: Give the protagonist an unmistakable silhouette/color anchor against muted environments (bright yellow raincoat in dark rain, conical `caping` + green shoulder towel, orange shirt + red-grip hook, yellow moon pajamas).
- **Indonesian Diegetic Signage**: Embed story context into the 3D world instead of walls of HUD text (`GANG MELATI`, `POS RONDA RT 05`, `WARUNG NASI`, `LAS`, `IGD`, `BOS`, `TOL DITUTUP`).

## 5. Lighting, Weather & Mood Arcs

- **Daylight Village / Setup**: Warm directional sunlight, soft shadows, lush greens, terracotta roofs.
- **Night Rain / Flood Crisis**: Cool dark-navy sky, warm amber streetlight pools, planar glossy floodwater reflecting lights/strobes, continuous vertical white rain streaks + expanding concentric water ripples.
- **Explainer (`ILUSTRASI`)**: Clean bright clinical studio or cutaway lighting with high-contrast yellow/orange/red/blue diagram accents.
- **Flashback / Trauma**: Washed-out desaturated bright tint.
- **Danger / Overwork**: Red haze vignette or deep indigo `03:00` night interior.

## 6. Narrative Beat Formulas

- **Social-Drama / Irony**:
  1. *Hook (0–5s)*: Mid-action absurd behavior + immediate social judgment/mockery.
  2. *Setup (5–20s)*: Character role + practical context.
  3. *Escalating Skepticism (20–45s)*: Neighbors/boss/officials mock, ban, or punish the protagonist.
  4. *Crisis / Proof (45–65s)*: Shortcuts fail catastrophically (flood, collapse, CO poisoning, crop wilt).
  5. *Mechanism (`ILUSTRASI`, 65–85s)*: Visual metaphor or cutaway explains *why* it happened + real-world rule/study.
  6. *Callback Payoff (85–100s)*: Everyone adopts the protagonist's method, echoing the opening line with ironic reversal.
- **Speculative `Semisal` (`what-if-doc`)**:
  1. *Hook + Counter*: Second-person premise (`Semisal...`) over rising gauge + `HARI 10` counter.
  2. *Chronological Escalation*: `Hari ke-3` -> `Hari ke-7` -> `Hari ke-14` -> `Hari ke-30` -> `Hari ke-45`, mixing personal survival with dark-navy macro data cards.
  3. *Irreversible Twist*: Root problem reveals a permanent trap (`Hari ke-60`), ending on a chilling official announcement.
