# Roblox UI Visual Archetypes — Production Recipes

Use these exact visual token sheets to eliminate generic, amateur UI. Pick ONE cohesive archetype per experience and stick to it across HUD, modals, toasts, and world signs.

---

## Archetype 1: Glossy Cartoony / Top-Chart Simulator
*(Ideal for Pet/Animal Collectors, Training Simulators, Tycoons, Clickers, Obby Cash Games)*

### Anatomy of a Glossy Card / Button
Build every primary button and modal container with **4 crisp layers**:
1. **Base Drop Shadow (`Frame`)**: Offset `+4px Y`, `BackgroundColor3 = Color3.fromRGB(15, 20, 35)`, `BackgroundTransparency = 0.25`, matching `UICorner`.
2. **Main Fill (`Frame`)**: Vibrant 2-stop `UIGradient` (Rotation `90`: brighter top → slightly richer bottom) + `UICorner (0, 14)` + **thick outer `UIStroke`** (`Color = RGB(18, 22, 34)`, `Thickness = 3.5`, `ApplyStrokeMode = Border`).
3. **Top Gloss Sheen (`Frame`)**: Child pinned to top 42% height, `BackgroundColor3 = White`, `UIGradient` transparency `0.55 → 1.0`, inset `4px` left/right, `UICorner (0, 10)` — creates that unmistakable glossy toy bevel!
4. **Content + Crisp Text (`TextLabel`)**: `Font = Enum.Font.FredokaOne` (or `LuckiestGuy` / `GothamBlack` for headers), white fill, `UIStroke (Thickness = 2.5, Color = RGB(18, 22, 34))` + optional `UIGradient` (warm gold `#FFE85C → #FF9E1B` for rewards/titles, bright green `#8BFF5E → #23C947` for cash/Claim).

### Rarity Color System (Cards, Sunbursts & Badges)
| Rarity | Card Top → Bottom Gradient | Sunburst Glow | Badge Text |
| :--- | :--- | :--- | :--- |
| **Common** | `#B8C7D9 → #7E92A8` | Subtle white 12% | `#E2ECF5` |
| **Uncommon** | `#6CF278 → #1FAD46` | `#A9FFB0` 25% | `#B6FFBE` |
| **Rare** | `#4EDBFF → #1977F2` | `#8CEEFF` 30% | `#9CF0FF` |
| **Epic** | `#D56BFF → #7A1EE6` | `#EB9EFF` 35% | `#F0B5FF` |
| **Legendary** | `#FFE959 → #FF8C14` | `#FFF39C` 45% | `#FFF07A` |
| **Mythic / Secret** | `#FF4D8D → #8B11F5` | Animated rotating starburst | `#FF75B5` |
| **Rainbow / Prismatic** | Animated hue-cycling `UIGradient` (`ColorSequence` offset loop) | Rotating rainbow rays | Animated rainbow stroke |

### High-Converting Simulator Components
- **7-Day Daily Rewards Grid**: 3×2 grid for Days 1–6 + **tall 2-row Hero Card on right for Day 7** (e.g., Rainbow pet + bonus perks). Highlight current claimable day with glowing cyan/gold border + tilted pink `"TODAY!"` pill badge + bright green `"CLAIM!"` CTA. Dim claimed days (`ImageColor3` / overlay + green checkmark). Locked days show red padlock button. Footer bar: gold `"UNLOCK ALL [Robux Icon] 90"` + blue `"DETAILS"` button.
- **Shop / Gear Carousel**: Horizontal scrolling card shelf with left/right `<` `>` chevron buttons, Tier badge (`TIER 1`), Rarity pill, centered 3D item preview, 2-row stat box (`Catch Power: 1`, `Best for: Forest`), green `EQUIP` / blue `EQUIPPED` / gold `$556K BUY` CTA, and bottom progress bar (`BOWS 3 / 102`).
- **Contextual Unlock Banner**: Compact dark-slate rounded card pinned top-center with tilted cyan/magenta header pill (`NEW GEAR!` / `NEW BOW UNLOCKED!`), square icon preview on left, bold item name + price + stat delta in middle, bright green `UPGRADE` / `SHOP` button on right, and red `X` dismiss.
- **Training / Action Active HUD**: Bottom-center curved level bar (`LEVEL 53` circular gold badge + cyan-fill progress bar `36/47` + gear name label), bold red `STOP` pill below, top hint `JUMP TO STOP`, and floating `+64 XP` / `LEVEL UP!` world-to-screen bursts.

---

## Archetype 2: Sleek Tactical / Sci-Fi / Modern Minimal
*(Ideal for FPS, Extraction, Competitive, Driving, Modern Simulators)*

- **Palette**: Surface `#0E1117` (`BackgroundTransparency = 0.18`), Elevated `#161B26`, Hairline Stroke `#FFFFFF` (`Transparency = 0.84`, `Thickness = 1`), Primary Accent `#38BDF8` (cyan) or `#F59E0B` (tactical amber), Danger `#EF4444`.
- **Typography**: `Enum.Font.BuilderSansBold` / `GothamSSm` headers (all-caps with `0.08` letter-spacing feel via space/font weight), `RobotoMono` for ammo/speed/timer/coordinates so digits never jitter horizontally.
- **Layout Discipline**: Generous padding (`16–24px`), sharp `4–6px` corners, asymmetric HUD anchoring (ammo/weapon silhouette bottom-right, squad/health bottom-left, compass bar top-center), zero drop-shadow cartoon outlines.

---

## Archetype 3: Anime / Battlegrounds / Action RPG
*(Ideal for Fighting, Arena Combat, Shonen RPGs)*

- **Palette**: Deep obsidian `#0A0B10`, crimson/gold/electric-violet energy accents, stark white impact accents.
- **Key Widgets**:
  - **Dual-Layer Health Bar**: Instant red/green fill + slower tweened white/gold **damage-lag trail bar** underneath so every combo hit feels visceral.
  - **Bottom Hotbar (`1–4`, `G` Awakening)**: Dark bordered squares with crisp move icon, bold keybind pill in top-left corner, sweeping translucent dark cooldown curtain + decimal countdown (`2.4s`), and subtle golden glow frame when Awakening meter reaches 100%.
  - **Combo Counter**: Anchored mid-right, scales up on each hit (`12 HITS!`), shifts color white → gold → crimson at high chains, decays cleanly after combo drop.

---

## Archetype 4: Atmospheric Horror / Immersive Diegetic
*(Ideal for Story Horror, Survival, Escape Games)*

- **Rule**: Less HUD = more fear. Hide health/inventory unless relevant or toggled.
- **Techniques**: Screen-edge blood/heartbeat vignette (`ImageLabel` transparency pulsed with `math.sin`), subtle flashlight battery icon bottom-right (`Transparency = 0.35`), clean monochrome subtitles bottom-center with soft dark scrim, world-mounted `SurfaceGui` monitors/keypads/notes.
