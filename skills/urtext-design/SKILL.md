---
name: urtext-design
description: Apply the Urtext (原典纸墨风) visual design system — a warm archival-paper, Prussian-blue-and-museum-pigment editorial aesthetic distilled from Fermata — to any web page, app, workbench, essay, documentation site, portfolio, or slide deck. Use whenever the user asks for "Urtext", "urtext-design", "原典纸墨", "纸墨风", "Fermata 风格", "Fermata aesthetics", "暖纸社论风", "editorial paper style", or wants to build/restyle a page in their signature quiet, scholarly, zero-shadow aesthetic.
argument-hint: "[optional target: page, component, or tokens export]"
---

# Urtext Design System（原典纸墨风）

> *Urtext* (German: "original, authoritative text") — named after scholarly copperplate Urtext editions: warm cotton paper, slate ink, hairline engraving, Prussian blue highlights, and museum-grade restraint where the work itself owns the stage.

This skill defines a complete, domain-agnostic visual language distilled from Fermata. Use it to give personal websites, technical essays, interactive workbenches, documentation portals, dashboards, and slide decks a cohesive, timeless, unhurried feel — completely free of generic SaaS templates, heavy drop shadows, and neon gradients.

Executable CSS tokens live alongside this file at [`assets/tokens.css`](assets/tokens.css).

---

## 1. Five Core Tenets

1. **Content Owns the Stage (内容即舞台)**
   UI chrome stays whisper-quiet: compact `11–12px` controls, hairline borders, and muted secondary inks ensure navigation and toolbars recede behind primary content (prose, code, diagrams, scores, data).
2. **Elevation by Paper Tone & Hairline — Never Drop Shadows (纸阶与发丝线，禁用阴影)**
   Hierarchy comes from three subtle archival paper steps (`#f7f5f0` / `#f1eee7` / `#fbfaf7`) and crisp `1px` hairlines (`#e2dfd5` / `#cfcbb9`), never `box-shadow` cards or frosted glassmorphism.
3. **Museum-Pigment Color Restraint (博物馆颜料克制用色)**
   Avoid harsh `#ffffff` / `#000000` and saturated web primaries. Pair warm cotton paper with soft slate ink (`#1e2024`), anchor interactive focus in a single Prussian blue (`#2b7a9b`), and reserve the 5-color low-saturation pigment palette exclusively for semantic categories (tags, series, motifs, states).
4. **Three-Voice Classical Typography (三声部古典排版)**
   Every surface speaks in three distinct typographic voices:
   - **Editorial Serif** (`Cormorant Garamond` + `Noto Serif SC`) for identity, titles, and reflective statements;
   - **Quiet Sans** (`Noto Sans SC` + system UI) for sustained reading and compact controls;
   - **Tabular Mono** (`JetBrains Mono` with `tabular-nums`) for live numbers, timestamps, indices, and shortcuts.
5. **Engraved Precision Over Decorative Flash (铜版精度，拒绝花哨)**
   Prefer crisp `4px` corners (`rounded`), razor-thin `3px` tracks, `7px` pigment dots instead of loud pill badges, and quiet `150ms` color transitions over bouncy springs or glowing hover lifts.

---

## 2. Color Tokens

Copy [`assets/tokens.css`](assets/tokens.css) directly or import its custom properties.

### Surfaces & Borders (Light Archival Paper — Canonical Default)

| Token | Value | Role |
| :--- | :--- | :--- |
| `--ut-paper` | `#f7f5f0` | Primary canvas & reading stage |
| `--ut-paper-subtle` | `#f1eee7` | Footers, drawers, secondary bars, subtle hover fills |
| `--ut-paper-elevated` | `#fbfaf7` | Focused callouts, featured strips, raised inline panels |
| `--ut-track` | `#dddad0` | Razor-thin progress / timeline / slider base tracks |
| `--ut-hairline` | `#e2dfd5` | Structural dividers (masthead, sidebars, section rules) |
| `--ut-hairline-strong` | `#cfcbb9` | Control borders (ghost buttons, selects, `<kbd>` chips) |

### Ink Hierarchy

| Token | Value | Role |
| :--- | :--- | :--- |
| `--ut-ink` | `#1e2024` | Primary headings, active labels, brand wordmark |
| `--ut-ink-secondary` | `#545861` | Body prose, default button labels, secondary titles |
| `--ut-ink-muted` | `#848890` | Metadata, captions, footnotes, placeholders, inactive tabs |

### Accent & 5-Color Museum Pigment Palette

| Token | Value | Name & Semantic Use |
| :--- | :--- | :--- |
| `--ut-accent` | `#2b7a9b` | **Prussian Blue** — primary interactive focus, active indicators, links, primary CTA |
| `--ut-accent-soft` | `rgba(43, 122, 155, 0.11)` | Soft tint for active toggle buttons & subtle highlights |
| `--ut-pigment-1` | `#2b7a9b` | Prussian Blue (series / category 1) |
| `--ut-pigment-2` | `#b6543d` | Terracotta / Venetian Red (series 2, secondary emphasis, warm warning) |
| `--ut-pigment-3` | `#5d7b61` | Sage / Celadon Green (series 3, quiet confirmation / positive state) |
| `--ut-pigment-4` | `#a87b2d` | Ochre / Antique Bronze (series 4, caution / highlight) |
| `--ut-pigment-5` | `#7c5278` | Muted Plum (series 5, editorial annotation) |

> **Light-first rule**: Warm archival paper is the signature identity of Urtext. Keep light mode as the default. Only enable the optional warm-charcoal `[data-theme="dark"]` block in `assets/tokens.css` when the user explicitly requests dark mode.

---

## 3. Typography & Type Scale

### Font Loading (`<head>`)

```html
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link
  href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+SC:wght@300;400;500&family=Noto+Serif+SC:wght@400;500;600&display=swap"
  rel="stylesheet"
/>
```

### Type Scale & Pairing Rules

| Element | Font Voice | Size | Weight | Line Height / Tracking | Color |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hero / Page Title | Serif Editorial | `28–36px` | `500` | `1.25–1.35`, slight tracking | `--ut-ink` |
| Masthead Wordmark | Serif Editorial | `20px` | `500` | `tracking-wide` | `--ut-ink` |
| Panel / Section H2 | Serif Editorial | `20–23px` | `500` | `1.42` | `--ut-ink` |
| Subheading / Subtitle | Serif Editorial | `14–16px` | `400–500` | `1.45` (italic for epigraphs/notes) | `--ut-ink-secondary` |
| Body Prose | Quiet Sans | `14.5–16px` | `400` | `1.75–1.85` (generous CJK/Latin rhythm) | `--ut-ink-secondary` |
| Compact Controls | Quiet Sans | `11–12px` | `400–500` | `1.2` | `--ut-ink-secondary` |
| Eyebrow / Micro Label | Quiet Sans | `10–11px` | `400–500` | `uppercase`, `tracking-widest` | `--ut-accent` or `--ut-ink-muted` |
| Live Numbers / Codes | Tabular Mono | `11–12px` | `400–500` | `tabular-nums`, `tracking-wider` for IDs | `--ut-accent` or `--ut-ink-secondary` |

**Weight ceiling**: Keep headings at `400–600` (`font-normal` / `font-medium` / `font-semibold`). Avoid `700+` heavy bold blocks — let font size, serif contrast, and whitespace establish hierarchy instead.

---

## 4. Layout & Component Grammar

### Page Frame & Masthead
- **Full-bleed paper canvas**: `background: var(--ut-paper); color: var(--ut-ink);` with `-webkit-font-smoothing: antialiased`.
- **Whisper-quiet masthead**: `border-b border-[var(--ut-hairline)] px-6 py-3`, baseline-aligned serif brand mark + subtle subtitle/breadcrumb on the left, compact controls & mono status readout on the right.
- **Editorial reading width**: For essays/docs, cap prose columns at `62ch–70ch` with generous vertical rhythm; for workbenches, split main stage and right sidebar with a single `1px` `border-l border-[var(--ut-hairline)]` and optional `7px` hit-target resize handle that reveals a `2px` accent line only on hover.
- **Subtle footer / drawer**: `border-t border-[var(--ut-hairline)] bg-[var(--ut-paper-subtle)] px-6 py-2` (or `py-3` for drawers).

### Controls & Interactive Primitives
- **Default Ghost Hairline Button**:
  `rounded border border-[var(--ut-hairline-strong)] bg-[var(--ut-paper)] px-2.5 py-1 text-[12px] text-[var(--ut-ink)] transition-colors hover:border-[var(--ut-accent)] hover:text-[var(--ut-accent)]`
  (Use `px-2 py-0.5 text-[11px]` for compact toolbar buttons.)
- **Active Toggle State**:
  `border-[var(--ut-accent)] bg-[var(--ut-accent-soft)] text-[var(--ut-accent)]`
- **Primary Solid CTA (at most 1 per view)**:
  `rounded border border-[var(--ut-accent)] bg-[var(--ut-accent)] px-3 py-1 text-[12px] text-white hover:opacity-90`
- **Segmented Mini-Group** (e.g. `A− | A+`):
  Single `rounded border border-[var(--ut-hairline-strong)]` wrapper with `0.5px` internal vertical hairlines (`w-[0.5px] bg-[var(--ut-hairline-strong)]`).
- **Inline Select / Dropdown**:
  Header selects stay borderless (`border-transparent bg-transparent`) until hover (`hover:border-[var(--ut-hairline-strong)] hover:bg-[var(--ut-paper-subtle)]`); utility bar selects use `border-[var(--ut-hairline-strong)] bg-[var(--ut-paper)]`.
- **Keyboard Shortcut Chip (`<kbd>`)**:
  `font-mono-tabular rounded border border-[var(--ut-hairline-strong)] px-1 text-[11px]`

### Data, Progress & Categorical Indicators
- **Pigment Dots & Swatches (instead of heavy pills)**:
  Mark categories with a `7px` circular dot (`h-[7px] w-[7px] rounded-full`) or a `10×7px` rectangle (`h-[7px] w-[10px] rounded-[1.5px]`, `opacity: 0.45` inactive → `0.85` active) next to plain `--ut-ink` / `--ut-ink-secondary` text.
- **Razor-Thin Tracks & Progress Bars**:
  `h-[3px] bg-[var(--ut-track)]` base track with `bg-[var(--ut-accent)]` active span and an optional `1.8px × 11px` vertical Prussian-blue cursor needle (`translate3d` for 60fps smoothness).
- **Quiet Scrollbars**:
  `6px × 6px`, transparent track, warm sand thumb (`#d5d1c6`, hover `#bdb8aa`), `3px` radius.

---

## 5. Hard Anti-Patterns (Never Do)

Before declaring a page done, verify none of these leaked in:

- **No `box-shadow` cards**: Never wrap sections in white rounded cards floating on gray with drop shadows. Use `1px` hairlines and `--ut-paper` / `--ut-paper-subtle` / `--ut-paper-elevated`.
- **No pure `#ffffff` or `#000000`**: Pure white and pure black feel sterile and break the archival paper warmth.
- **No SaaS gradients or glassmorphism**: No purple/blue gradients, no `backdrop-blur` frosted overlays, no glowing borders.
- **No `rounded-xl` / `rounded-full` button spam**: Stick to crisp `4px` (`rounded`) on controls and containers; reserve `rounded-full` strictly for tiny `6–8px` indicator dots.
- **No chunky rainbow pill tags**: Replace filled pastel pill badges with pigment dots/swatches + clean typography.
- **No heavy `700–900` shouty headings**: Editorial authority comes from serif proportion and breathing room, not thickness.
- **No tabular jitter**: Every changing number, clock, metric, or aligned table column must use `.font-mono-tabular` (`tabular-nums`).

---

## 6. Execution Workflow

When applying Urtext to a new or existing project:

1. **Install Tokens & Fonts**:
   - Copy [`assets/tokens.css`](assets/tokens.css) into the project's styles (or `@import` it) and add the Google Fonts `<link>` to `<head>`.
   - If the project uses **Tailwind CSS v4**, uncomment or include the `@theme` block in `assets/tokens.css` so `bg-paper`, `text-ink`, `border-hairline`, `text-accent`, etc. work natively.
   - If the project is a standalone single-file HTML page (e.g. interactive essay, demo, or slide deck), inline the `:root` variables and helper classes from `assets/tokens.css` into `<style>`.
2. **Choose the Archetype**:
   - *Editorial Essay / Personal Site*: Centered `65ch` serif-headed column, hairline masthead, muted footnote rail, subtle paper-elevated callout blocks.
   - *Interactive Workbench / Tool*: Full-height paper frame, hairline masthead (`px-6 py-3`), main stage + `border-l` inspector sidebar, razor-thin timeline/status footer (`bg-[var(--ut-paper-subtle)]`).
   - *Data / Dashboard*: Hairline-ruled grid cells instead of shadowed cards, `.font-mono-tabular` KPI readouts, 5-pigment categorical charts (`--ut-pigment-1..5`) on `--ut-paper`.
3. **Run the Anti-Pattern Audit**:
   - Check every item in Section 5 before finishing — strip stray shadows, pure whites/blacks, oversized radii, and loud pills.
