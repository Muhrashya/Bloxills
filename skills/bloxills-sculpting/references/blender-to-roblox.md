# Blender-to-Roblox Studio Exact Export & Baking Reference

---

## 1. Blender Scene & Scale Calibration
- **Option A (Stud-Direct Workflow — Fastest for Architecture/Maps)**:
  - Set Blender Scene Units to `None` (1 Blender unit = 1 Roblox stud).
  - R6 dummy height = `5.0` units; R15 dummy height = `5.5` units.
  - When exporting `.fbx`, set **Scale = `0.01`** (since Roblox imports FBX assuming 1cm = 0.01m → 100cm = 1 stud? Wait: verify on import via Studio 3D Importer's `Scale Unit` dropdown — Studio 3D Importer lets you pick `Stud`, `Centimeter`, `Meter`, `Inch` explicitly!).
  - **Best Modern Practice (2026)**: Keep Blender in **Metric (`1.0` scale, `1 stud = 0.28 m`)** OR export `.glb`/`.fbx` and explicitly select the matching **Scale Unit** in Studio 3D Importer (`Rig Scale` / `File Dimensions`), then verify against a 5-stud R6 reference part in Studio.

## 2. Exact FBX Export Settings (Blender)
- **Include**: `Selected Objects` (checked); Object Types = `Armature` + `Mesh` (disable Camera/Light/Empty unless attachment nodes).
- **Transform**: Apply Scalings = `FBX Units Scale` (or `All Local`), Forward = `-Z Forward`, Up = `Y Up`, **`Apply Transform` = Checked** (for static meshes; test carefully for skinned rigs).
- **Geometry**: Smoothing = `Face` (or `Normals Only`), `Apply Modifiers` = Checked.
- **Armature (Rigged Meshes)**: `Add Leaf Bones` = **UNCHECKED** (prevents useless junk bones!), `Only Deform Bones` = Checked.
- **Bake Animation**: Only check when exporting animation clips; disable `NLA Strips` & `All Actions` if exporting a single clip cleanly.

## 3. Normal Map & PBR Baking Checklist
- **Swizzle / Coordinate System**: Roblox expects **OpenGL Normal Maps (`+X, +Y, +Z`)**.
  - In Blender Cycles Bake: `R: +X`, `G: +Y`, `B: +Z` (Blender's default!).
  - In Substance Painter: Export preset **Roblox PBR** or **OpenGL Normal** (NEVER DirectX `-Y`, or bumps will look inverted/pushed inward!).
- **Cage / Ray Distance**: Always bake with an inflated cage mesh (or small `Extrusion = 0.02–0.05`) so bevel seams never project dark rays onto opposite faces.
- **Padding / Dilation**: Set bake margin to **`8–16 px`** for 1024px textures so mipmaps don't bleed background colors across UV seams at distance.

## 4. Stylized vs Semi-Realistic Asset Checklist
- **Stylized Low-Poly / Simulator**:
  - Exaggerate silhouettes (chunkier handles, bold bevels, readable shapes from 40 studs away).
  - Use a shared **gradient color palette atlas (`256×256`)** + subtle baked AO/Curvature or clean `SurfaceAppearance` with restrained Roughness (`0.65–0.85` for matte wood/stone, `0.2–0.35` for shiny gems/gold).
- **Semi-Realistic / PBR**:
  - Maintain consistent **texel density** (e.g., `256–512 px per 4 studs`).
  - Use **Trim Sheets** (one 1024×1024 texture containing planks, stone borders, metal strips, rivets, vents) across an entire building kit so dozens of architectural meshes share ONE PBR material set!
