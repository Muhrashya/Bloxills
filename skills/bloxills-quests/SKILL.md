---
name: bloxills-quests
description: >-
  Roblox quest, achievement, collection Index, battlepass, and progression
  skill. Covers server-authoritative event tracking, data-driven quest
  definitions decoupled from `ProfileStore` progress, mutex-locked idempotent
  claiming, UTC daily/weekly resets, and Day-1/3/7 retention ladders.
license: MIT
metadata:
  author: Bloxills
  version: "3.0.0"
---

# Bloxills Quests — Progression Ladders, Collections & Retention Goals

Players quit when they ask *"what am I supposed to do now?"* Great Roblox progression layers **instant 30-second wins** on top of **session quests**, **multi-day streaks**, and **long-term Index/prestige mastery** — all tracked authoritatively on the server.

---

## 1. The 4-Tier Retention Progression Ladder

| Horizon | Retention Target | Concrete Roblox Systems |
| :--- | :--- | :--- |
| **Immediate (0–5 min)** | Hook new players before bounce | Onboarding 3-step micro-quest (*Train 5 reps → Buy Plum Bench → Hatch 1st Egg*), instant popup rewards + floating arrow breadcrumbs |
| **Session (10–60 min)** | Sustain Session Length | Active HUD milestone tracker (`"Desert in 13 levels"`), Biome/Zone unlock quests, Playtime Gift chests (`5m, 15m, 30m, 60m`) |
| **Multi-Day (Day 1 → Day 7)** | Crush the **Day-3 Churn Wall** | 7-Day Daily Rewards (visible Hero Day-7 Rainbow Pet/Weapon!), rotating Daily & Weekly Quests, **new mechanic unlock at ~2–3 hours** (Crafting, Enchanting, Pets Fusion, or Guilds!) |
| **Long-Term (Weeks+)** | Veteran status & social flex | Collection **Index** (`Bows 3 / 102`, silhouette `???`, Shiny/Gold/Rainbow tiers + Index milestone buff like `+1 Equip Slot`), Prestige/Rebirth Mastery, Seasonal Battlepass, Titles/Badges (`BadgeService:AwardBadgeAsync`) |

---

## 2. Clean Data-Driven Server Architecture (`--!strict`)

**Separate static Quest Definitions from dynamic Player Progress** so adding 50 new quests never requires a database migration!

```lua
--!strict
-- ReplicatedStorage/Shared/Config/QuestCatalog.luau (Immutable Definitions)
export type QuestDef = {
	Id: string,
	Title: string,
	Category: "Onboarding" | "Daily" | "Weekly" | "Achievement",
	EventKey: string, -- e.g. "RepsCompleted" | "EggsHatched" | "EnemiesDefeated" | "BiomeUnlocked"
	Target: number,
	FilterTag: string?, -- optional e.g. "Forest" or "Legendary"
	Rewards: { Cash: number?, Gems: number?, ItemId: string?, BadgeId: number? },
}

-- Saved inside ProfileStore (Compact Player Progress ONLY!)
export type SavedQuestState = {
	Progress: number,
	Claimed: boolean,
	ResetBucket: number?, -- UTC day/week index for automatic Daily/Weekly resets!
}
```

### Mandatory Engineering Rules
1. **Event-Bus Progress Hook (Zero Tight Coupling)**: Game services (`CombatService`, `TrainingService`, `HatchService`) emit internal server events `QuestService.RecordProgress(player, "EggsHatched", 1, eggZone)` — NEVER trust a client `CompleteQuest` remote!
2. **Idempotent Claim with Mutex Lock**:
   - When client requests `ClaimQuestReward(questId)`, acquire per-player lock (`Guard.WithLock`), verify `state.Progress >= def.Target` AND `not state.Claimed`, set `state.Claimed = true` **BEFORE** granting rewards/badges (prevents double-claim exploits!).
3. **UTC Day/Week Bucket Math**: Compute daily reset via `math.floor(os.time() / 86400)` (never fragile local timezone math!) and track streak grace cleanly (`lastDay == today - 1` increments streak; `lastDay < today - 1` resets to Day 1).
4. **HUD Clarity Without Menu Hunting**: Pin the single active objective cleanly in the HUD corner (`Desert in 13 levels` or `Hatch 2/3 Forest Eggs`), light up a jelly-bouncing notification dot on the Quests/Daily button the instant a reward becomes claimable, and award a celebratory `UiMotion.Popup` + confetti burst on claim!

## Next
- Tune reward numbers with **`/bloxills economy`**, persist cleanly via **`/bloxills db`** (`ProfileStore`), build celebratory reward cards with **`/bloxills ui`**, and verify claim idempotency with **`/bloxills security`**!
