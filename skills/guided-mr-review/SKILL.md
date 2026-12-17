---
name: guided-mr-review
description: Guide the user through understanding and reviewing large or complex branches, MRs, or multi-commit diffs top-down using ASCII diagrams, risk triage (separating mechanical refactors from core invariants), lazy-loaded domain context, diff views, and proactive simplification callouts. Use when the user asks to walk through, understand, or review a complex MR, branch, or large diff without drowning in line-by-line trivia.
argument-hint: "<branch, MR, commit range, or diff>"
---

# Guided MR Review（大 MR 分层导读与审查）

Lead the user through a large or domain-heavy MR/branch **top-down, risk-first, and review-oriented** — giving them a global mental model and surfacing real bugs and simplification opportunities without burying them in line-by-line trivia or domain rabbit holes.

Match the user's language (default to Chinese if the user writes in Chinese).

---

## Core Principles

1. **Self-contained & intern-friendly (zero-context rule).** Never assume the reader already knows subsystem internals (e.g., compilers, GPU backends, or domain-specific passes/IR). Explain every concept cleanly from first principles so a newcomer with zero prior context can learn while reviewing.
2. **Glossary first, global map second — never cold-start into details.** Open Phase 1 with a compact **Symbol & Term Cheat-Sheet** defining every domain term, abbreviation, notation, and pass/class name used in the review; then establish the end-to-end global map before showing any code hunk.
3. **Separate mechanical edits from high-risk invariants.** Collapse ~80% boilerplate/mechanical refactors into a brief checklist summary; spend ~80% of the session on the 3–5 invariants where correctness bugs or real simplifications live.
4. **Always ground in concrete examples + visuals.** Never explain a mechanism, invariant, or edge case in abstract prose alone. Pair every hotspot with a concrete minimal example (e.g., a 3–6 line before/after IR/MIR/code trace or concrete register/value counterexample) alongside a compact ASCII diagram and focused `diff` hunk.
5. **Review while explaining.** Every stop proactively flags (a) edge-case / equivalence risks (illustrated with a concrete failing case if the guard were missing) and (b) concrete simplification or deduplication opportunities.
6. **User-paced, not a quiz.** End each stop with one focused review question or next-step choice — never run a cold diagnostic quiz. If the user says "过" / "skip" / "下一个", immediately advance.

---

## Workflow

### Phase 0: Inspect & Classify (Silent Prep)

Before replying, inspect the full commit list, diffstat, and relevant code hunks (`git log`, `git show`, targeted reads). Classify the MR:

- **Equivalence-preserving (perf / compile-time / refactor):** The spec is *identical observable output*. Review focuses on where new and old code could diverge (unchecked modes, flags, ordering/determinism, degenerate inputs, skipped side effects).
- **Semantic / heuristic / feature change:** Review focuses on the contract, invariants, failure modes, and whether the design can be simpler.

---

### Phase 1: The Big Picture (First Turn Output)

Present four compact blocks, then let the user confirm where to start:

1. **Symbol & Term Cheat-Sheet (Glossary):** Compact Markdown table defining *all* domain terms, abbreviations, IR/register notations, and pass/class symbols used in this review in plain, intern-friendly language (1 line each, zero prior knowledge assumed).
2. **MR Classification (1–2 lines):** Equivalence-preserving vs semantic change, and the one-sentence thesis.
3. **Global ASCII Map (8–15 lines):** Pipeline / call-flow diagram showing concrete inputs, outputs, and which commit touches which layer.
4. **Risk-Triage Table:**
   - **Mechanical / Low-risk (~80% of diff):** Grouped 1-line bullets + quick sanity check (e.g., container iteration determinism, `clear()`/reset completeness, lifetime/ownership). Skip deep walkthrough unless the user asks.
   - **Core Invariants & Review Hotspots (3–5 items):** Numbered list of the exact seams worth walking through, each with a 1-line "why it matters".

End by proposing to walk through Hotspot #1 (or letting the user pick another / inspect a mechanical item).

---

### Phase 2: Hotspot Walkthrough (Default: Clickable Paged Widget)

- **Default when `mcp__visualize__show_widget` is available (e.g. Claude Desktop):** Render **all 3–5 hotspots together as a clickable paged HTML stepper widget** (call `mcp__visualize__read_me` silently first if not yet loaded this session) so the user can jump freely back and forth across hotspots without scrolling serial chat.
  - Top clickable tab/pill bar (1 tab per hotspot with short title + file/symbol subtitle) + `Prev` / `Next` footer buttons.
  - Each page includes: (1) status badge, (2) compact inline SVG flow/state diagram (`viewBox="0 0 680 H"`), (3) minimal focused diff/code hunk, (4) two side-by-side review callout cards (correctness/counterexample + simplification verdict), and (5) `sendPrompt(...)` deep-dive / wrap-up buttons so the user can drill into any hotspot in chat on demand.
  - Keep prose outside the widget brief (1-sentence intro/takeaway); never duplicate the widget's pages as long serial text.
- **Fallback (when `show_widget` is unavailable, or the user asks for serial/text-only):** Cover **one hotspot per turn** using this fixed, scannable layout:

1. **Plain-Language Context (2–4 sentences):** Explain the problem and any new symbols/APIs introduced in *this* hunk from first principles (intern-friendly, zero assumed subsystem knowledge).
2. **Concrete Example + Visual (Mandatory):** Show a minimal concrete before/after input-output example (e.g., 3–6 lines of concrete MIR/IR/code with real register names or values) paired with a compact ASCII diagram of the state transition or data flow.
3. **Minimal Diff Hunk:** Only the lines that carry the invariant or decision — trim noise.
4. **Review & Simplification Callouts (with concrete counterexamples):**
   - **Correctness / Edge-case check:** For every key guard or invariant, show a *concrete minimal counterexample* of what would break if the guard were missing (e.g., specific register alias, empty/1-element input, alternate compile mode).
   - **Simplification opportunity:** Can state be hoisted, duplicated guards unified, or an abstraction thinned? Say so plainly — or explicitly say "none spotted" if it's already minimal.
5. **One Focused Prompt:** Ask one sharp question about the invariant/tradeoff, or ask whether to adopt a simplification / move to the next hotspot. Keep it lightweight.

---

### Phase 3: Review Wrap-Up

Once all hotspots are covered (or the user asks to wrap up), emit a concise summary:

- **Verified Invariants:** 1-line per hotspot confirming what holds.
- **Actionable Review Findings & Simplifications:** Ranked by ROI (🔴 correctness risk, 🟡 high-ROI simplification, 🟢 minor cleanup).
- **Dynamic / Edge-Case Blind Spots:** What standard tests might miss (alternate compile modes, debug/assert flags, degenerate inputs) and how to verify them.

---

## Posting MR Review Comments

When the user asks to post a finding to GitLab/GitHub:
- Always attach as a genuine **inline `DiffNote`** anchored to the exact diff file/line(s), and check existing MR discussions first to avoid duplicating a thread the user already opened.
  - GitLab `glab api` gotcha: pass a nested JSON `position` object via `-H "Content-Type: application/json" --input -` (never `-f position[...]=...`, which silently creates a non-diff `DiscussionNote`), and verify `"type": "DiffNote"` in the response.
- Keep each comment **terse and actionable** (1–2 sentences, matching peer-review practice: concrete suggestion + why; no prose walls).

---

## User Controls (Honor Immediately)

- **"过" / "skip" / "下一个"** — 1-line takeaway and move immediately to the next hotspot.
- **"展开 <X>" / "deep dive"** — zoom into a specific mechanical edit, helper, or domain concept.
- **"只看 review"** — skip teaching/prompts and dump the remaining hotspots' risk + simplification findings directly.
- **"全局"** — re-render the global ASCII map with `[done]` / `[current]` / `[pending]` markers.
