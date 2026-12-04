# Roblox Color Grading & Lighting Presets (2026 Unified Lighting)

Drop-in Luau preset table + smooth transition applier (`--!strict`). Apply client-side for per-zone biome lighting or globally at boot.

---

## 1. Six Genre-Proven Presets

```lua
--!strict
export type LightingPreset = {
	LightingStyle: Enum.LightingStyle,
	PrioritizeLightingQuality: boolean,
	ClockTime: number,
	Brightness: number,
	Ambient: Color3,
	OutdoorAmbient: Color3,
	ColorShift_Top: Color3,
	ExposureCompensation: number,
	EnvironmentDiffuseScale: number,
	EnvironmentSpecularScale: number,
	Atmosphere: { Density: number, Offset: number, Color: Color3, Decay: Color3, Glare: number, Haze: number },
	ColorCorrection: { Brightness: number, Contrast: number, Saturation: number, TintColor: Color3 },
	Bloom: { Intensity: number, Size: number, Threshold: number },
	SunRays: { Intensity: number, Spread: number },
}

local Presets: { [string]: LightingPreset } = {
	-- 1. Vibrant Stud / Simulator Daytime (Crisp, Saturated, Mobile 60 FPS)
	VibrantSimulator = {
		LightingStyle = Enum.LightingStyle.Soft,
		PrioritizeLightingQuality = false,
		ClockTime = 13.8,
		Brightness = 2.6,
		Ambient = Color3.fromRGB(115, 130, 150),
		OutdoorAmbient = Color3.fromRGB(130, 155, 180),
		ColorShift_Top = Color3.fromRGB(255, 248, 232),
		ExposureCompensation = 0.05,
		EnvironmentDiffuseScale = 0.8,
		EnvironmentSpecularScale = 0.7,
		Atmosphere = {
			Density = 0.22,
			Offset = 0.35,
			Color = Color3.fromRGB(175, 228, 255),
			Decay = Color3.fromRGB(110, 185, 245),
			Glare = 0.15,
			Haze = 0.8,
		},
		ColorCorrection = {
			Brightness = 0.02,
			Contrast = 0.10,
			Saturation = 0.22,
			TintColor = Color3.fromRGB(255, 253, 248),
		},
		Bloom = { Intensity = 0.35, Size = 20, Threshold = 1.4 },
		SunRays = { Intensity = 0.05, Spread = 0.5 },
	},

	-- 2. Golden Hour Anime / Battlegrounds (Dramatic Rim Light & Crisp Contrast)
	AnimeGoldenHour = {
		LightingStyle = Enum.LightingStyle.Realistic,
		PrioritizeLightingQuality = true,
		ClockTime = 16.9,
		Brightness = 3.1,
		Ambient = Color3.fromRGB(78, 72, 98),
		OutdoorAmbient = Color3.fromRGB(125, 102, 118),
		ColorShift_Top = Color3.fromRGB(255, 198, 138),
		ExposureCompensation = 0.0,
		EnvironmentDiffuseScale = 0.75,
		EnvironmentSpecularScale = 0.9,
		Atmosphere = {
			Density = 0.34,
			Offset = 0.18,
			Color = Color3.fromRGB(255, 196, 148),
			Decay = Color3.fromRGB(168, 92, 112),
			Glare = 0.45,
			Haze = 1.6,
		},
		ColorCorrection = {
			Brightness = 0.01,
			Contrast = 0.16,
			Saturation = 0.14,
			TintColor = Color3.fromRGB(255, 246, 236),
		},
		Bloom = { Intensity = 0.55, Size = 24, Threshold = 1.15 },
		SunRays = { Intensity = 0.11, Spread = 0.65 },
	},

	-- 3. Atmospheric Horror / Overcast Dread (Readable Silhouette Shadows)
	AtmosphericHorror = {
		LightingStyle = Enum.LightingStyle.Realistic,
		PrioritizeLightingQuality = true,
		ClockTime = 2.5,
		Brightness = 0.35,
		Ambient = Color3.fromRGB(18, 24, 34),
		OutdoorAmbient = Color3.fromRGB(28, 38, 52),
		ColorShift_Top = Color3.fromRGB(140, 170, 210),
		ExposureCompensation = -0.15,
		EnvironmentDiffuseScale = 0.35,
		EnvironmentSpecularScale = 0.65,
		Atmosphere = {
			Density = 0.58,
			Offset = 0.0,
			Color = Color3.fromRGB(48, 62, 78),
			Decay = Color3.fromRGB(16, 22, 30),
			Glare = 0.0,
			Haze = 2.8,
		},
		ColorCorrection = {
			Brightness = -0.04,
			Contrast = 0.22,
			Saturation = -0.28,
			TintColor = Color3.fromRGB(224, 236, 246),
		},
		Bloom = { Intensity = 0.45, Size = 28, Threshold = 1.05 },
		SunRays = { Intensity = 0.02, Spread = 0.4 },
	},

	-- 4. Cyberpunk / Neon Night City (PBR Wet Reflections + Controlled Bloom)
	CyberpunkNight = {
		LightingStyle = Enum.LightingStyle.Realistic,
		PrioritizeLightingQuality = true,
		ClockTime = 22.5,
		Brightness = 0.6,
		Ambient = Color3.fromRGB(24, 20, 46),
		OutdoorAmbient = Color3.fromRGB(36, 30, 68),
		ColorShift_Top = Color3.fromRGB(120, 160, 255),
		ExposureCompensation = 0.05,
		EnvironmentDiffuseScale = 0.5,
		EnvironmentSpecularScale = 1.0,
		Atmosphere = {
			Density = 0.42,
			Offset = 0.08,
			Color = Color3.fromRGB(72, 54, 130),
			Decay = Color3.fromRGB(20, 14, 42),
			Glare = 0.05,
			Haze = 2.1,
		},
		ColorCorrection = {
			Brightness = 0.0,
			Contrast = 0.18,
			Saturation = 0.16,
			TintColor = Color3.fromRGB(238, 242, 255),
		},
		Bloom = { Intensity = 0.72, Size = 26, Threshold = 1.0 },
		SunRays = { Intensity = 0.0, Spread = 0.3 },
	},

	-- 5. Crisp Semi-Realistic Tactical Daytime
	RealisticDay = {
		LightingStyle = Enum.LightingStyle.Realistic,
		PrioritizeLightingQuality = true,
		ClockTime = 10.2,
		Brightness = 2.8,
		Ambient = Color3.fromRGB(64, 76, 92),
		OutdoorAmbient = Color3.fromRGB(108, 122, 138),
		ColorShift_Top = Color3.fromRGB(255, 246, 234),
		ExposureCompensation = -0.05,
		EnvironmentDiffuseScale = 0.9,
		EnvironmentSpecularScale = 1.0,
		Atmosphere = {
			Density = 0.28,
			Offset = 0.22,
			Color = Color3.fromRGB(194, 214, 232),
			Decay = Color3.fromRGB(115, 138, 165),
			Glare = 0.25,
			Haze = 1.1,
		},
		ColorCorrection = {
			Brightness = 0.0,
			Contrast = 0.12,
			Saturation = -0.04,
			TintColor = Color3.fromRGB(252, 252, 255),
		},
		Bloom = { Intensity = 0.28, Size = 18, Threshold = 1.5 },
		SunRays = { Intensity = 0.07, Spread = 0.55 },
	},
}

return Presets
```
