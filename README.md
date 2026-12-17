# cervoliu/agent-skills

Personal collection of Agent Skills and curated third-party skills manifest for Claude Code, Codex, and Cursor, managed with [`npx skills`](https://skills.sh/).

## 1. Self-Authored Skills (`skills/`)

| Skill | Description |
| :--- | :--- |
| **[`de-entropy`](skills/de-entropy/SKILL.md)** | Pareto-first First-Principles Entropy-Reduction (第一性原理降熵) — defaults to a single high-ROI pass (top-5 Strong fixes + correctness-only Codex gate) to clear agent debt without rabbit holes; supports optional `--converge` multi-round mode. |
| **[`visual-lesson`](skills/visual-lesson/SKILL.md)** | Interactive HTML technical lesson builder with a reversible predict-then-reveal stepper, expandable content tree nodes, 3Blue1Brown-like visuals, and prerequisite DAG per course. |
| **[`suggest-reviewers`](skills/suggest-reviewers/SKILL.md)** | Suggest a priority-ranked list of reviewers for a GitLab MR or Git branch based on `git log` recency, `git blame` ownership, and historical MR approvals. |
| **[`unasked-question`](skills/unasked-question/SKILL.md)** | Surface the single deeper, unasked question behind recurring discussions, sessions, or memory — grounded in concrete evidence, orbit-signal analysis, and a collapse test. |
| **[`urtext-design`](skills/urtext-design/SKILL.md)** | Urtext（原典纸墨风）visual design system distilled from Fermata — warm archival paper, slate ink, hairline engraving, Prussian blue + 5-color museum pigment palette, three-voice typography, and drop-in `tokens.css`. |
| **[`guided-mr-review`](skills/guided-mr-review/SKILL.md)** | Top-down, risk-first guided review for large or complex MRs/branches — glossary first, global ASCII map, mechanical vs core-invariant triage, clickable paged hotspot walkthrough widget (`show_widget`), and concrete counterexample/simplification callouts. |

### Install self-authored skills only

```bash
npx skills add cervoliu/agent-skills -g -y
```

---

## 2. Curated Third-Party Skills Manifest ([`skills-manifest.txt`](skills-manifest.txt))

In addition to the self-authored skills above, [`skills-manifest.txt`](skills-manifest.txt) tracks the curated set of third-party open-source skills used across machines:

| Source Repo | Selected Skills | Purpose |
| :--- | :--- | :--- |
| **[`vercel-labs/skills`](https://github.com/vercel-labs/skills)** | `find-skills` | Search and discover installable Agent Skills |
| **[`op7418/humanizer-zh`](https://github.com/op7418/humanizer-zh)** | `humanizer-zh` | Remove AI-isms and template phrasing in Chinese writing |
| **[`Kiterlin/anti-defensive-writing`](https://github.com/Kiterlin/anti-defensive-writing)** | `anti-defensive-writing` | Strip unnecessary caveats, hedges, and defensive framing in technical/academic writing |
| **[`zarazhangrui/frontend-slides`](https://github.com/zarazhangrui/frontend-slides)** | `frontend-slides` | Create animation-rich HTML presentations or convert PPT/PPTX to web |
| **[`affaan-m/ecc`](https://github.com/affaan-m/ecc)** | `manim-video` | Produce 3Blue1Brown-style Manim educational animations with structured visual storytelling |
| **[`leonxlnx/taste-skill`](https://github.com/leonxlnx/taste-skill)** | `design-taste-frontend` | Anti-slop frontend design system with curated layouts, typography, palettes, and browser pre-flight checks |
| **[`pbakaus/impeccable`](https://github.com/pbakaus/impeccable)** | `impeccable` | Production-grade UI craft floor, design critique, typography/color refinement, and anti-clutter polish |
| **[`emilkowalski/skills`](https://github.com/emilkowalski/skills)** | `apple-design` | Apple WWDC fluid interfaces, physical spring motion, optical typography, and restraint on the web |
| **[`juliusbrussee/caveman`](https://github.com/juliusbrussee/caveman)** | `caveman`, `cavecrew`, `caveman-commit`, `caveman-compress`, `caveman-discover`, `caveman-review`, `safe-refactor` | Ultra-concise communication, context compression, and safe refactoring |
| **[`mattpocock/skills`](https://github.com/mattpocock/skills)** | `codebase-design`, `domain-modeling`, `improve-codebase-architecture`, `grill-me`, `grill-with-docs`, `grilling`, `teach`, `tdd`, `diagnosing-bugs`, `code-review` | Deep-module software design, domain modeling, architecture improvement, and relentless plan grilling |
| **[`janestreet/agent_skills`](https://github.com/janestreet/agent_skills)** | `socratic-tutor` | Structured Socratic tutoring with diagnostic placement, skill map, and spaced review |

---

## 3. One-Command Bootstrap (Self-Authored + Curated Third-Party Skills)

### On any new machine (without cloning)

```bash
curl -fsSL https://raw.githubusercontent.com/cervoliu/agent-skills/main/install-curated.sh | bash
```

### From a local checkout

```bash
./install-curated.sh
```

### Daily / Manual Update

```bash
npx skills update -g -y
```
