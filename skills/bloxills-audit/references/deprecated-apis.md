# Deprecated & Superseded Roblox APIs (2026 Engine Reference)

Treat every entry in the **Deprecated / Superseded** column as a defect in new Luau code. Checked automatically by `scripts/bloxills_audit.py` during `/bloxills audit`.

| Category | Deprecated / Superseded | Modern 2026 Replacement |
| :--- | :--- | :--- |
| **Globals & Libraries** | `wait()`, `spawn()`, `delay()` | `task.wait()`, `task.spawn()`, `task.delay()` |
| | `getfenv`, `setfenv`, `ypcall`, `table.foreach`/`table.getn` | Avoid (`pcall`, `#t`, generic `for k, v in t do`) |
| | `Ray.new`, `FindPartOnRay*`, `Region3`, `FindPartsInRegion3*` | `workspace:Raycast/Spherecast/Blockcast/Shapecast`, `GetPartBoundsInBox/Radius` |
| **Players & Characters** | `Player:LoadCharacter()`, `IsInGroup()`, `IsFriendsWith()` | `LoadCharacterAsync()`, `IsInGroupAsync()`, `IsFriendsWithAsync()` |
| | `Player:GetRankInGroup()`, `GetRoleInGroup()` | `GroupService:GetRolesInGroupAsync()` (or async group APIs) |
| | `Humanoid:LoadAnimation()`, `AnimationController:LoadAnimation()` | `Animator:LoadAnimation()` |
| | `AnimationTrack.KeyframeReached` | `AnimationTrack:GetMarkerReachedSignal(name)` |
| **Physics & Parts** | `BodyVelocity`, `BodyGyro`, `BodyPosition`, `BodyForce`, `BodyThrust`, `RocketPropulsion` | `LinearVelocity`, `AlignOrientation`, `AlignPosition`, `VectorForce`, `AngularVelocity`, `LineForce` |
| | `BasePart.Velocity`, `BasePart.RotVelocity` | `AssemblyLinearVelocity`, `AssemblyAngularVelocity`, `ApplyImpulse()` |
| | `PhysicsService:RegisterCollisionGroup`, `SetPartCollisionGroup`, `CollisionGroupId` | `workspace:RegisterCollisionGroup`, `workspace:CollisionGroupSetCollidable`, `part.CollisionGroup = "Name"` |
| | `Model:SetPrimaryPartCFrame()`, `GetPrimaryPartCFrame()`, `GetModelCFrame()` | `Model:PivotTo()`, `Model:GetPivot()`, `Model:GetBoundingBox()` |
| | `BasePart:MakeJoints/BreakJoints`, `JointsService` | `WeldConstraint`, `HingeConstraint`, `GetJoints()` |
| **World & Rendering** | `Lighting.Technology` | `Lighting.LightingStyle` (`Realistic`/`Soft`) + `PrioritizeLightingQuality` |
| | `Decal.Texture`, `AudioPlayer.AssetId`, `Sound.Pitch` | `Decal.ColorMapContent`, `AudioPlayer.Asset`, `Sound.PlaybackSpeed` |
| | `Instance:Remove()`, `DataModel.OnClose` | `Instance:Destroy()`, `game:BindToClose()` |
| | `DataModel.VIPServerId` / `VIPServerOwnerId` | `game.PrivateServerId` / `game.PrivateServerOwnerId` |
| | `CollectionService.ItemAdded` / `GetCollection` | `GetInstanceAddedSignal` / `GetTagged` |
| **UI & Input** | `GuiObject:TweenPosition/TweenSize/TweenSizeAndPosition` | `TweenService:Create()` (or spring motion) |
| | `GuiObject.Draggable` | `UIDragDetector` |
| | `GuiService:IsTenFootInterface()` | `GuiService.ViewportDisplaySize` |
| | `Mouse.KeyDown/KeyUp`, `InputAction:Fire()` | `InputActionSystem` (`InputContext`/`InputAction`/`InputBinding:Fire()`), `UserInputService.PreferredInput` |
| **Services** | `TeleportService:Teleport`, `TeleportToPrivateServer`, `ReserveServer()`, `ShouldReserveServer` | `TeleportService:TeleportAsync()` + `TeleportOptions.ReservedServerId = HttpService:GenerateGUID(false)` |
| | `PathfindingService:FindPathAsync()` | `CreatePath()` + `Path:ComputeAsync()` + `GetWaypoints()` + `Path.Blocked` |
| | `Chat` service / legacy `ChatService`, `GetChatForUserAsync()` | `TextChatService` (`TextChannel`, `TextChatCommand`, `TextChannelWindow`) + `TextService:FilterStringAsync` |
| | `GamePassService:PlayerHasPass()`, `MarketplaceService:GetProductInfo()` | `MarketplaceService:GetPassOwnershipAsync()`, `GetProductInfoAsync()` |
| | `BadgeService:AwardBadge()`, `UserHasBadge()` | `AwardBadgeAsync()`, `UserHasBadgeAsync()` |
| | `AnalyticsService:FireEvent*` | `LogEconomyEvent`, `LogFunnelStepEvent`, `LogProgressionEvent`, `LogCustomEvent` |
| | `AdService:ShowVideoAd`, `GenerationService:GenerateMeshAsync` | `AdService:ShowRewardedVideoAdAsync`, `GenerateModelAsync` |
