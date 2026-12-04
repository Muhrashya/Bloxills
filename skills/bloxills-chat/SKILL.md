---
name: bloxills-chat
description: >-
  Roblox `TextChatService` and text-filtering compliance skill. Covers
  `TextChannel`, `TextChatCommand`, `TextChannelWindow`, Platform-Integrated
  Chat, Quick Words, server-side fail-closed `TextService:FilterStringAsync`,
  60-second sign rate limits, and `PolicyService` social link rules.
license: MIT
metadata:
  author: Bloxills
  version: "2.0.0"
---

# Bloxills Chat — `TextChatService`, Text Safety & Moderation Compliance

Violating Roblox text filtering or chat standards gets experiences **taken down immediately**. Never use legacy `Chat` / `ChatService` modules, and NEVER display unfiltered player text anywhere in UI or 3D signs.

---

## 1. Non-Negotiable Roblox Text Safety Rules (2026–2027)

1. **`TextChatService` Only**: All player-to-player chat MUST flow through `TextChatService` `TextChannel`s (automatically enforces Roblox filtering, parental controls, and abuse reporting).
2. **Filter 100% of Player-Authored Text on the Server**:
   - Applies to **pet names, guild/clan names, shop signs, custom feedback boards, trade notes, roleplay bios, nametags**.
   - Use **`TextService:FilterStringAsync(text, fromUserId, context)`** server-side AFTER submission (never per keystroke!), wrapped in `pcall`.
   - **Fail Closed**: If filtering errors, display `nil` / `"###"` / blank — NEVER fall back to raw unfiltered text!
   - **Re-Filter on DataStore Load**: Filtering rules and viewer age settings change over time; always filter when displaying stored user text!
3. **60-Second Public Sign/Board Rate Limit (Enforced Dec 3, 2026)**:
   - Any editable text visible to other players outside `TextChannel`s (bulletin boards, signs, booths) MUST enforce a server-side cooldown of **>= 60 seconds per player** so signs cannot be abused as an unmoderated back-channel chat!
4. **Respect Privacy & Policy**:
   - Check `TextChatService:CanUserChatAsync(userId)` / `CanUsersChatAsync(idA, idB)` / `CanUsersDirectChatAsync` and mark DM channels with `channel:SetDirectChatRequester()`.
   - Gate social icons/links (Discord, YouTube, X) strictly via `PolicyService:GetPolicyInfoForPlayerAsync(player).AllowedExternalLinkReferences`!

---

## 2. Server-Side Text Filter Helper (`--!strict`)

```lua
--!strict
local TextService = game:GetService("TextService")

local TextSafety = {}

function TextSafety.FilterBroadcast(rawText: string, authorUserId: number, maxLen: number?): string?
	local trimmed = string.sub(rawText, 1, maxLen or 80)
	local ok, filtered = pcall(function()
		local res = TextService:FilterStringAsync(trimmed, authorUserId, Enum.TextFilterContext.PublicChat)
		return res:GetNonChatStringForBroadcastAsync()
	end)
	return if ok and typeof(filtered) == "string" then filtered else nil
end

function TextSafety.FilterForRecipient(rawText: string, authorUserId: number, viewerUserId: number, maxLen: number?): string?
	local trimmed = string.sub(rawText, 1, maxLen or 120)
	local ok, filtered = pcall(function()
		local res = TextService:FilterStringAsync(trimmed, authorUserId, Enum.TextFilterContext.PrivateChat)
		return res:GetNonChatStringForUserAsync(viewerUserId)
	end)
	return if ok and typeof(filtered) == "string" then filtered else nil
end

return TextSafety
```

---

## 3. Future-Proofing for Platform-Integrated Chat (Required May 2027)

Roblox is migrating all experiences to **Platform-Integrated Chat** (`TextChatService.PlatformIntegratedChat = Enabled` opt-in in Studio today, mandatory May 2027):
- **Do Build On**:
  - **`TextChatCommand`** (`PrimaryAlias = "/codes"`, server-side `Triggered` with strict RBAC!).
  - **`TextChannelWindow`** placed cleanly in UI or `SurfaceGui` (bound to a `TextChannel` via `Target`) instead of building custom message-rendering chat UIs from scratch.
  - **`channel:DisplaySystemMessage(richText)`** client-side for game announcements (`[SERVER] Player hatched a SECRET Rainbow Aardvark!`).
  - **`BubbleChatConfiguration`** / `OnBubbleAdded` styling + **Quick Words** (Creator Hub → Configure → Chat → Quick Words: up to 3 custom categories of 3–10 safe auto-translated preset phrases for all-age coordination!).
- **Avoid Relying On**: Reading raw `TextChatMessage.Text` in code, `Player.Chatted`, custom chat logs, or long-term dependency on `OnIncomingMessage` text rewriting (migrate chat tags to platform Role Badges as they roll out).
- **Callback Rule**: `ShouldDeliverCallback` (server) and `OnIncomingMessage` (client) MUST **NEVER yield**!
