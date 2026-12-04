---
name: bloxills-input
description: >-
  Roblox cross-platform input skill covering the 2026 Input Action System
  (`InputContext`, `InputAction`, `InputBinding`, `UIButton`, `Priority`,
  `Sink`, `PreferredBinding`), `UserInputService.PreferredInput`,
  `gameProcessedEvent`, gamepad deadzones & `HapticEffect`, and touch parity.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills Input — 2026 Input Action System & Cross-Platform Parity

Hardcoding `KeyCode.E` or `MouseButton1` locks out 75%+ of Roblox players (mobile & console). Build every control scheme on Roblox's **Input Action System (IAS)** with seamless automatic switching across Keyboard/Mouse, Touch, and Gamepad.

---

## 1. Default to the 2026 Input Action System (`InputContext` → `InputAction` → `InputBinding`)

Audit visually inside Studio via **Window → Input → Input Action Manager** (flags duplicate keys & missing device bindings!). Enable **`Workspace.PlayerScriptsUseInputActionSystem = Enabled`** (also required for Server Authority).

```text
PlayerScripts (or ReplicatedStorage.Inputs cloned per client)
├── GameplayContext (InputContext, Priority = 1000, Enabled = true)
│   ├── PrimaryAttack (InputAction, Type = Bool)
│   │   ├── MouseBinding   (InputBinding, KeyCode = MouseLeftButton)
│   │   ├── GamepadBinding (InputBinding, KeyCode = ButtonR2)
│   │   └── TouchBinding   (InputBinding, UIButton = Hud.ActionBtn)
│   ├── Sprint (InputAction, Type = Bool)
│   └── AimZoom (InputAction, Type = Bool)
├── VehicleContext (InputContext, Priority = 1500, Sink = true, Enabled = false)
└── ModalMenuContext (InputContext, Priority = 2000, Sink = true, Enabled = false)
    └── CloseMenu (InputAction, Type = Bool: Escape / ButtonB)
```

### Key IAS Mechanics
- **`InputAction.Type`**: `Bool` (`Pressed`/`Released`/`StateChanged`), `Direction1D` (throttle, zoom), `Direction2D` (move, aim), `Direction3D` (flight), `ViewportPosition` (pointer).
- **`InputContext.Enabled` + `Priority` + `Sink`**: Flip ONE boolean (`ModalMenuContext.Enabled = true`) when opening a shop or entering a car — higher priority with `Sink = true` automatically swallows overlapping combat keys cleanly!
- **`InputBinding.UIButton`**: Wires an on-screen mobile `GuiButton` directly into the exact same `InputAction` as Keyboard and Gamepad — zero duplicate click handlers!
- **Dynamic Prompt Labels**: Use `InputActionLabel` (or read `action.PreferredBinding` + `UserInputService:GetStringForKeyCode` / `GetImageForKeyCode`, listening to `GetPropertyChangedSignal("PreferredBinding")`) so prompts live-swap `[E]` ↔ `(X)` ↔ `[Tap]` the instant a player plugs in a controller!
- Note: Always call **`InputBinding:Fire()`** (NOT deprecated `InputAction:Fire()`).

---

## 2. `UserInputService` Rules (Raw Input & Device Detection)

1. **Always check `gameProcessedEvent`**: Ignore `InputBegan` when `gameProcessedEvent == true` (prevents casting skills while typing in chat or a feedback box!).
2. **Use `UserInputService.PreferredInput` (`KeyboardAndMouse` | `Touch` | `Gamepad`)**: Listen to `GetPropertyChangedSignal("PreferredInput")` — NEVER branch solely on `TouchEnabled` (breaks tablets with keyboards & phones with Bluetooth controllers!).
3. **Gamepad Ergonomics**:
   - Apply a thumbstick **deadzone (`0.15`)** on analog axes.
   - Add subtle tactile feedback via **`HapticEffect`** / `HapticService` on weapon recoil, parry, or level-up!
   - Never override Roblox reserved keys (`Esc`/`ButtonStart`, `F9`, `F11`, `F12`, `/`, `Tab`).
4. **Mouse Lock (FPS / Shift-Lock)**: Set `UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter` (re-assert cleanly when closing modals).

---

## 3. Cross-Platform Parity Checklist
- [ ] Every gameplay action binds Keyboard/Mouse + Gamepad + Touch (`UIButton` or `ProximityPrompt`).
- [ ] On-screen prompts dynamically update on `PreferredInput` change.
- [ ] Zero hover-only mechanics (mobile/console have no hover!).
- [ ] Opening any modal enables `ModalMenuContext` (`Sink = true`), assigns `GuiService.SelectedObject` for Gamepad D-pad, and closes cleanly on `Escape` / `ButtonB`.
- [ ] Verified in Studio **Device Simulator** + **Controller Emulator**.
