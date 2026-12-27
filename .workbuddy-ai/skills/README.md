# Kynorbit project-level skills

WorkBuddy loads project-level skills from `.workbuddy-ai/skills/<name>/SKILL.md`. This folder mixes project guardrails with two official open-source design skills used for Portal V3.

| Skill | Source | Version / licence | Role |
|---|---|---|---|
| `impeccable` | https://github.com/pbakaus/impeccable (commit `dfc1d237…`) | 4.13.20 / Apache-2.0 | Design engineering workflow: init → document → shape → critique → extract → animate → adapt → optimize → audit → polish; `npx impeccable detect` detector |
| `hallmark` | https://github.com/Nutlope/hallmark (commit `04977e15…`) | 2.0.0 / MIT | Visual direction exploration and anti-template audit (`sloplint`, Floor/Reflex gates); locked system comes from root `DESIGN.md` |
| `kynorbit-visual-design` | project | — | Kynorbit tokens, typography, layout, status badge rules |
| `kynorbit-motion-design` | project | — | Motion timings, playback controls, reduced-motion fallback |
| `kynorbit-diagram-engineering` | project | — | Data-driven SVG diagram and evidence-binding contracts |
| `kynorbit-visual-qa` | project | — | Required generators, validators, browser checks and evidence |

## Precedence (conflict resolution)

1. **Project truth**: `PRODUCT.md`, canonical registries/status files, `AGENTS.md` rules (status boundaries, licences, human acceptance) win over any design suggestion.
2. **Locked design system**: root `DESIGN.md` (Kynorbit "Engineering Observatory") overrides Hallmark theme deals and generic aesthetics.
3. **Impeccable** governs the design-engineering workflow and quality gates.
4. **Hallmark** supplies direction exploration and anti-template checks; its Floor items that conflict with Kynorbit requirements (uppercase machine status codes, A–E range dash, tokenisation of one-off tints, compact diagram spacing, mono figures/codes) are explicitly waived in `DESIGN.md`.

## Collaboration rule

Do not let both skills edit the same page at the same time. Order: Hallmark direction/audit → choose direction → Impeccable system/tokens → implement → Impeccable critique/audit/polish → Hallmark anti-template re-check → refine from browser screenshots. See `DESIGN.md`, `PRODUCT.md` and each `SKILL.md` for the active workflow; the V3 install/usage report was removed as a process artifact on 2026-12-27 (Git history).
