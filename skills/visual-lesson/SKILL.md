---
name: visual-lesson
description: Make an interactive HTML lesson (one page, published as an Artifact where an Artifact tool exists, otherwise exported as a local static site) that teaches one core mechanism from compilers, computer architecture, programming languages, GPU/HPC or related math, in this user's personal style - a reversible predict-then-reveal stepper, a content tree with expandable nodes placed where they arise, 3Blue1Brown-like visuals, formulas over prose; lessons form a prerequisite DAG per course. Use when the user asks to make, draft, revise or continue a lesson / 课 / 课程 / 教程 / course on a technical topic, or gives feedback on one of these lessons.
---

# Visual Lesson

One lesson = one page = one core mechanism, made learnable by manipulating it step by step.
Lessons belong to a course, and a course is a DAG of lessons.
The rules below come from the user's own feedback. They override generic design defaults.
When the user gives new feedback, update this file (see "Keeping this skill current").

## Style rules

### Mechanics
- **R1 One mechanism.** Each lesson teaches exactly one core mechanism through one stepper ("实验台") that steps forward and backward. Don't stack static figures. A topic with two mechanisms becomes two lessons.
- **R2 Predict, then reveal.** Before each step the learner guesses the next state (click the target cell, pick the rule, ...), then sees the answer, with a running score. Prediction must require applying the mechanism, never guessing the UI. A "先预测" toggle turns it off. A slider alone is not a stepper: turn "explore a parameter" topics into a sequence of cases to predict. Avoid repetitive predictions (e.g. 32 near-identical clicks): ask the aggregate question first (e.g. "how many rounds?"), sample the informative steps, auto-play the rest, and never let the choice set or the UI leak the answer. Prose must not leak it either: text above the stepper and before an experiment's load button states the setup and the question, never the numbers the stepper will ask for; results and conclusions come after the button. Every experiment needs its own interaction (a preset whose predictions differ from the default's), not a static table.
- **R3 Course DAG.** A course is a DAG of lessons, not a line.
  - **Edges.** An edge A → B means B's main line uses something A taught. Keep only direct prerequisites, no transitive edges. Several roots are fine. Pointers to sibling lessons, and references inside collapsed nodes, are not edges. Before publishing, grep each page for other lessons' titles and decide each mismatch with the manifest.
  - **Manifest.** `courses/<course>.json` is the single source of truth. It holds each lesson's id, file, title, prereqs, design and published URL.
  - **Navigation is generated, never hand-written.** Pages carry `<!--PREREQ-->` and `<!--DAGNAV-->` markers, and `courses/build_nav.py` fills them with 前置 / 后续 / 课程图 links.
  - **Wording.** Never write "下一课 / 第 N 课 / Lesson N". Refer to other lessons by title.
  - **Course map.** Each course has a map page (`courses/<course>/index.html`) that draws the DAG and links every lesson.

### Taste
- **R4 3Blue1Brown spirit.** Visuals carry the idea. Use consistent semantic colors: the same quantity has the same color in formulas, widget and prose.
- **R5 Interleave.** Short paragraphs alternate with formulas, code and visuals. No long blocks of prose.
- **R6 No visualization for its own sake.** Default examples must be non-trivial (CuTe: a blocked layout, not column-major; CEK: a lexical-vs-dynamic scoping program, not identity). Each experiment exposes a distinct property.
- **R7 Rigorous and concise math.** The user likes derivations. A short formula beats a paragraph. Derive claims instead of asserting them. Label simplified models as models (for example, the pre-Volta reconvergence stack).

### Organization
- **R8 Content tree.** The main line reads on its own. Any point worth digging into becomes an expandable `details.more` node placed right under the paragraph it deepens; nodes can nest. Never pile details at the end of the page.
- **R9 Shape follows content.** No fixed tiers (no 要点/细节/深入 switch). Branch only where there is something worth digging into. Depth (main line + nested nodes) is usually ≤ 4.
- **R10 Default view = 80/20.** With everything collapsed, the page gives the 20% of effort that yields 80% of understanding. The collapsed main line must be self-contained: no symbol, term or metaphor used there may be defined only inside a collapsed node.
- **R11 Enough context.** The main line is a coherent story, not bullet notes:
  - the motivating problem, with concrete code or an example;
  - where the idea comes from (people, year, related systems) and how it connects to the prerequisite lessons;
  - definition → mechanism → stepper;
  - experiments, with their conclusions written in prose;
  - a summary;
  - the limitations its successor lessons address (an "接下来" section).
- **R12 No meta text.** Don't write reading or usage guidance ("带 + 的地方可以展开…", "怎么读：…", "点右边的按钮…"). Text is about the content only. Legends a widget needs go into its pane labels.

## Workflow

1. **Place it in the DAG.** Add or update the lesson's row in `courses/<course>.json`, with its prereqs. Then check whether existing lessons should list it as a prereq. Run `python3 courses/build_nav.py courses/<course>.json --check`.
2. **Design it in the manifest row** before writing any HTML. This step decides quality. The `design` field holds:
   - `mechanism`;
   - `state` shown by the stepper;
   - `prediction`: what exactly the learner predicts. If it can be answered without understanding the mechanism, redesign it.
   - `default_example`, which must be non-trivial;
   - 2-5 `experiments`, each revealing a distinct property;
   - `deep_nodes` for the content tree;
   - `doc_checks`: hardware or API claims to verify against documentation;
   - `oracle`: an independent way to check the logic.
3. **Outline the tree.** List the main-line h2 sections in R11's order. Under each, list child nodes, and their children, where depth is earned. Check R8-R10 on the outline.
4. **Write.**
   - Chinese prose, short paragraphs, terms of art kept in English where that is standard.
   - Put every concrete claim the stepper can show in a checkable form, e.g. "第 19 步 Call 用的是闭包 #2 里的 ρ1".
5. **Implement from `assets/lesson-template.html`.**
   - Copy it to `courses/<course>/<file>` and replace the `REPLACE` parts.
   - Keep the PREREQ / DAGNAV markers empty; the script fills them.
   - Keep all pure logic in `<script id="logic">`, without DOM, ending with a self-test against the oracle that can run in node.
   - Precompute the whole trace; `states[k].rule` (or the equivalent) is what moves k → k+1. Back-stepping is then just `k--`.
6. **Verify.** See "Verification".
7. **Publish in two passes** with the Artifact tool, one artifact per lesson plus one for the course map:
   1. Publish every new or changed page.
   2. Write the URLs into the manifest.
   3. Run `build_nav.py` and regenerate the map page.
   4. Republish every page whose nav changed.

   **No Artifact tool (Codex, Cursor, …):** skip the passes above. Run `python3 courses/export_local.py courses/<course>.json`; it writes `courses/<course>/site/` with standalone pages, relative nav links and `index.html` as the course map. Do not write local paths into the manifest's `url` fields; those stay artifact URLs. Give the user the path to `site/index.html` (or serve it with `python3 -m http.server -d courses/<course>/site`).
8. **Report.** Give the DAG in a few lines, one line per lesson, and say which claims were checked against docs and which rest on recall.

For many lessons at once, design every manifest row yourself first (step 2). Pilot one lesson end to end, then fan out the rest, one builder per lesson. Each lesson gets independent verifiers: one runs the oracle and recomputes every quoted number, one checks R1-R12, and doc claims are checked with `search_cuda_docs` or other primary sources. A fixer then edits and re-runs the oracle. Do the browser sweep yourself, serially.

## Technical notes (learned the hard way)

**Artifact skeleton**
- The publisher wraps the file in a doctype/head. Keep the file as a fragment: `<meta charset>`, `<title>`, `<style>`, then body content.
- Local previews of the raw file run in **quirks mode**, where KaTeX refuses to render and the encoding breaks. Also, without a viewport meta, phone emulation reports a 980px width.
- For local checks, serve a temporary copy with `<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">` prepended, then delete it. `export_local.py` does this prepending for the local site.

**Math**
- Use KaTeX 0.16.9 from cdnjs with `output:'mathml'`. That produces native MathML, so no KaTeX CSS or fonts are needed; external CSS is blocked anyway.
- Write TeX as the text content of `.tex` / `.tex.display` elements. Escape `&` as `&amp;`, `<` as `&lt;` and `>` as `&gt;`.
- KaTeX's plain `\color` is a *switch* that colours everything after it in the group; the template passes `colorIsTextColor:true` so `\color{c}{x}` colours only x. Keep that option in every page.
- **Semantic colors in TeX:** write `\color{#000001}{…}` (blue), `#000002` (yellow), `#000003` (teal), `#000004` (red). `renderTex()` remaps these to theme tokens so both light and dark themes work.

**Theme**
- Light and dark theme tokens are already in the template; style only through tokens.
- `color-mix(in oklab, var(--yellow) p%, var(--blue))` gives data-driven gradients that follow the theme.

**Stepper**
- Arrow keys step.
- Wires and arrows drawn in an overlay SVG must be recomputed on `resize` and on `details` toggle (via `requestAnimationFrame`).
- Make the custom-input parser give actionable Chinese error messages.
- Widgets must fit a 400px-wide phone: let grids scroll inside their own `overflow-x:auto` container, never the page.

## Verification

Do all of this before publishing:
- **Logic.** Extract `<script id="logic">` with awk and run it in node. Its self-test must compare against the oracle on every preset and on random inputs. Also recompute every number and step index quoted in the prose.
- **UI syntax.** Run `node --check` on the UI script.
- **Nav.** Run `build_nav.py --check`: no unknown prereqs, no cycles, markers present.
- **Browser.** Serve a preview copy. Confirm there are 0 `.katex-error` elements, no console errors, and no horizontal page overflow at desktop width and at 400px. Click through a few predictions. Take one screenshot of the stepper and one of an expanded tree node.
- **Tree.** Count nesting of `<details class="more">`; it must be balanced, with depth ≤ 3 nested (≤ 4 counting the main line).
- **Meta text.** Grep the prose for meta text (怎么读, 点击, 跳过, 下一课, 第 N 课) and remove violations.

## Courses and reference lessons

- `courses/gpu.json`: the GPU course DAG and lesson designs. Pages are in `courses/gpu/`.
- `courses/pl.json`: the PL course DAG. Pages are in `courses/pl/`.
- `courses/tileir.json`: the CUDA Tile IR course DAG (independent of the GPU course). Pages are in `courses/tileir/`; `courses/tileir/BUILDER_BRIEF.md` and `REVIEWER_BRIEF.md` are the briefs used to fan out builders and reviewers.
- `courses/build_nav.py`: validates a DAG and fills page navigation.
- Reference lessons:
  - `courses/gpu/cute-layout.html`: a grid → memory strip with a wire; the learner predicts the memory cell.
  - `courses/pl/cek-machine.html`: a program with the focused subterm and registers; the learner predicts the rule.

Read one of them before building a new lesson. They are the current quality bar.

## Keeping this skill current

The user will keep adjusting their preferences. When they give feedback on a lesson:
1. Turn each point into a concrete, checkable rule. Edit the matching R-rule, or add R13, R14, ...
2. Add a line to the changelog below with the date and what changed.
3. If the feedback changes the page shell (layout, colors, controls, nav), also update `assets/lesson-template.html`. If an existing lesson now violates a rule, fix it too.
4. Apply the change to the lesson at hand, and republish it.

### Changelog
- 2026-11-09: R1-R7 and R8-R10 from the initial brief. Two trial lessons built.
- 2026-11-09: R8/R9 changed from a fixed 要点/细节/深入 switch to a content tree with nodes placed where they arise. R11 added after the first drafts were judged too short and missing context.
- 2026-11-10: R12 added: no reading or usage guidance in the prose. The skill was created.
- 2026-11-10: R3 changed from linear "course lines" to a prerequisite DAG per course, with a JSON manifest, generated navigation and a course map page. Lesson sources moved into `courses/`. Workflow steps 1-2 and 7-8 updated; oracle self-tests are now required.
- 2026-11-11 (from automated reviewer findings, not user feedback; the user may revise): from reviewing 10 GPU lessons. Also: KaTeX `colorIsTextColor:true`, the R3 edge criterion (main-line dependency), long inline code wraps on phones. R2 gained: no repetitive predictions; prose must not reveal answers before the stepper or the load button; every experiment needs its own interaction. R10 gained: the collapsed main line must be self-contained.
- 2026-11-20: Skill moved to `~/.agents/skills` so Codex and Cursor can use it. Added `courses/export_local.py` and the no-Artifact-tool publish path.
