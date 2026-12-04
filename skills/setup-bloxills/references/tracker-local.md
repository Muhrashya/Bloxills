# Work Tracker — Local Roadmap (Studio-First Default)

Slices, features, and bugs are tracked locally in Markdown so solo devs and Studio-first projects need zero external issue tracker setup.

## Layout

```text
ROADMAP.md                          ← Master status index
docs/
├── GDD-SPEC.md                     ← Locked spec & AC-XX acceptance criteria (from /bloxills grill)
└── agents/                         ← Project workflow configs (this folder)
roadmap/
└── <feature-slug>/
    ├── slice-01-<name>.md          ← Vertical slice spec + BUILD-BRIEF + triage state
    └── bug-01-<name>.md            ← Repro steps + root cause + verification
```

## Status Markers in `ROADMAP.md`

- `[ ]` — Not started (`needs-triage`, `needs-info`, or `ready-to-build`)
- `[~]` — Built & static-audited, awaiting playtest / human sign-off
- `[x]` — Built, playtested on Desktop + Mobile Simulator, audited, and approved

## Rules
1. Keep every slice small enough to build, audit (`bloxills-audit`), and playtest in **one focused session**.
2. Never start building a slice until its triage state is `ready-to-build` (and UI slices pass the design gate in `docs/agents/design.md`).
