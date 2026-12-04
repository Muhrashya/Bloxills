---
name: bloxills-ui
description: >-
  Roblox UI/UX craft covering all visual archetypes (Glossy Simulator, Tactical
  Glass, Anime, Fantasy, Horror), full UI animations (popup, popout,
  `CanvasGroup` fade, 4-way slide, staggered cascades, volume-preserving jelly
  springs), `ViewportFrame`, `StyleSheet`, `UIDragDetector`, localization &
  mobile UX.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills UI — Production Roblox UI/UX & Jelly Motion Craft

Roblox UI fails when it looks like flat unstyled gray boxes, snaps abruptly with `.Visible = true`, OR breaks on phones. Build UI that feels **tactile, springy/jelly-alive, unmistakable at a glance, and rock-solid across Phone, Tablet, Console, and 4K Desktop**.

---

## 1. Pick the Right Visual Archetype First

NEVER default to generic dark boxes for every Roblox game. Match visual grammar to the genre (exact color tokens, gradients, strokes, and rarity tables in [references/style-archetypes.md](./references/style-archetypes.md)):

| Archetype | Where It Shines | Core Visual Grammar |
| :--- | :--- | :--- |
| **Glossy Cartoony / Simulator** | Simulators, Tycoons, Collectors, Pet/Hatch Games | Thick dark outer `UIStroke` (3–4px), top-gloss highlight overlay (`UIGradient`), high-saturation rarity sunburst cards, tilted pill badges (`FREE!`, `TODAY!`, `NEW!`), chunky `FredokaOne`/`LuckiestGuy` typography with dark stroke, 3D `ViewportFrame` previews, bouncy jelly motion |
| **Sleek Tactical / Modern Glass** | FPS, Extraction, Sci-Fi, Competitive, Clean Sim | Translucent dark slate (`0.12–0.28`), 1px hair-line border (`Transparency = 0.7`), `BuilderSans`/`GothamSSm` + monospace numbers, restrained accent color, crisp damped slide/fade motion |
| **Anime / Battlegrounds** | Fighting, Anime RPG, Arena Combat | Obsidian ink panels, diagonal/skewed accents, bold uppercase display type, dual-layer health bar (instant + white damage-lag trail), sweeping cooldown hotbars |
| **Fantasy / RPG / Stylized** | Adventure, MMO, Dungeon Crawlers | Deep charcoal/parchment surfaces, ornate 9-slice (`SliceCenter`), gold/bronze trim gradients, serif headers, clear stat deltas (`+12 ↑`) |
| **Diegetic / Horror / Minimal** | Horror, Survival, Immersive Sims | Minimal/hidden HUD, world-mounted `SurfaceGui` screens/notes, subtle edge vignettes, clean monochrome prompts |

---

## 2. Full UI Animation & Jelly Motion System

NEVER snap modals, toasts, cards, or buttons with bare `.Visible = true/false`. Every state transition should use our composable **`UiMotion` & `JellySpring`** patterns (complete drop-in `--!strict` Luau library in [references/motion-and-juice.md](./references/motion-and-juice.md)):

| Animation Pattern | Exact Technique | Best Used For |
| :--- | :--- | :--- |
| **Popup / Popout** | Elastic scale via `UIScale` (`0.05 → 1.12 → 0.97 → 1.0`, `Back`/`Elastic` Out, optional `-4° → 0°` playful tilt settle); close (`1.0 → 0.85` `Quad In`) | Modals (Shop, Daily Rewards, Index, Hatch Result, Level-Up banner) |
| **Fade In / Fade Out** | **`CanvasGroup.GroupTransparency`** (`1 → 0` / `0 → 1`) so complex multi-layer cards with icons, strokes, and text fade smoothly as ONE flat surface (swap back to `Frame` or disable when permanently static to save texture RAM!) | Dimmed backdrops, tooltips, HUD transitions, screen overlays, notifications |
| **Slide In / Slide Out** | Offset along Left/Right/Top/Bottom edge (`±0.15..1.0` Scale) + `Back Out` (enter) / `Quint In` (exit) + optional paired fade | Sidebars, unlock toasts (`NEW BOW UNLOCKED!`), top banners, drawers, killfeeds |
| **Staggered Cascade** | Animate child cards sequentially with `0.03–0.05s` delay per index (pop + subtle upward slide) | Daily Rewards 7-day grid, Shop shelves, Inventory slots, Quest lists |
| **Jelly / Squishy Movement** | **True volume-preserving Squash & Stretch** (`scaleX = 1 + j`, `scaleY = 1 / (1 + j)` via an under-damped harmonic spring!) driven on hover, press, click, reward claim, badge attention wiggle, or `UIDragDetector` drop! | Glossy simulator buttons, claimable rewards, egg wobble, bouncy HUD pills, coin counter pops |
| **Error / Locked Shake** | Damped horizontal sine wobble (`±10px`, 4 cycles, `0.28s`) + brief red flash + low thud SFX | Insufficient cash, locked day, invalid code |

---

## 3. Structural & 2026 Platform Non-Negotiables

1. **Responsive Safe Scaling**:
   - Set `ScreenGui.ResetOnSpawn = false`, `ZIndexBehavior = Enum.ZIndexBehavior.Sibling`, `ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets` (use `None`/`DeviceSafeInsets` only for full-bleed dark backdrops).
   - Size/position with **Scale** + `UIListLayout` (`HorizontalFlex`/`VerticalFlex`, `Wraps`, `UIFlexItem`) + `UIAspectRatioConstraint` + adaptive viewport `UIScale` (`math.clamp(viewportY / 1080, 0.52, 1.30)`).
   - Pair `TextScaled = true` with `UITextSizeConstraint` (or prefer fixed `TextSize` + `AutomaticSize`).
   - Check text contrast with **`Color3:GetContrastingColor()`** / **`a:GetContrastRatio(b)`** (WCAG >= 4.5 for body text).
   - **Localization & Accessibility**: Leave `+30%` horizontal breathing room (`AutomaticSize`) for auto-translated languages; NEVER branch gameplay on `button.Text == "Buy"` (use `button:GetAttribute("ActionId")`); never rely on color alone for rarities/locked states (pair with icons/badges); include Settings toggles for Reduced VFX/Flash and Reduced Camera Shake.
2. **Modern 2026 UI Primitives**:
   - **Styling**: Native `StyleSheet` / `StyleRule` / `StyleLink` / `StyleDerive` + tokens (`$Primary`) + style queries (`@Compact`) for instant theme & breakpoint adaptation.
   - **Visual Effects**: `UIGradient` (`Type = Linear | Radial | Conical | Elliptical` — radial/conical gradients make native circular glow & cooldown sweeps without extra textures!), `UIShadow`, and Studio beta `ParticleEmitter2D`.
   - **Drag & Drop**: Always use **`UIDragDetector`** — NEVER deprecated `GuiObject.Draggable`!
   - **Rotation Clipping Rule (Nov 2026)**: `ClipsDescendants` now clips rotated children and `Path2D`! For tilted badges (`FREE!`, `TODAY!`) overflowing a card corner, make the badge a **sibling with higher `ZIndex`** (or disable `ClipsDescendants` on the immediate wrapper)!
3. **Cross-Platform Input Parity**:
   - Listen to **`UserInputService.PreferredInput`** (`KeyboardAndMouse`, `Touch`, `Gamepad`) — NEVER branch solely on `TouchEnabled`!
   - Always connect **`GuiButton.Activated`** (not `MouseButton1Click`) so Mouse, Touch, and Gamepad work identically.
   - Minimum touch target `>= 44×44` logical px; reserve mobile thumb zones; set `Selectable`, `SelectionGroup`, `GuiService.SelectedObject` on modal open, and `ButtonB` / `Escape` to close.
   - Any player-authored text displayed in UI (pet names, guild names, signs, trade notes) MUST be server-filtered via `TextService:FilterStringAsync` (`bloxills-chat`).
4. **3D `ViewportFrame` & Diegetic World UI**:
   - Frame `ViewportFrame` models via `WorldModel` + `GetBoundingBox()` + explicit lighting; pause spin loops whenever hidden!
   - Keep `BillboardGui` (`MaxDistance`, `LightInfluence = 0`) & `SurfaceGui` in `PlayerGui` via `Adornee` for per-player state, paired with `ProximityPrompt`.

---

## 4. Frameworks & Performance Hygiene
- Choose **Studio + Native `StyleSheet`**, **Vide**, **Fusion**, or **React-Lua** (blueprints in [references/responsive-and-frameworks.md](./references/responsive-and-frameworks.md)).
- NEVER run `TweenService:Create()` inside `RenderStepped` (use spring integration for per-frame jelly/physics motion!).
- Hide closed menus with `Visible = false` / `ScreenGui.Enabled = false` rather than destroying/rebuilding every open; keep `CanvasGroup` strictly for active fade transitions (not massive permanent static trees).
- Verify visually across Phone Landscape, Phone Portrait, Tablet 4:3, Console 10-foot, and Desktop 1080p using Studio Device Simulator (`rbx-device-simulator-lua`).
