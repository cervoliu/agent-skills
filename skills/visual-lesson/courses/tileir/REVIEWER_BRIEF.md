# Reviewer brief — Tile IR course (independent review + fix of ONE lesson)

You did not write this lesson. Review it with fresh eyes, then fix what you find, in place.

## Read first
1. `/Users/cervoll/.claude/skills/visual-lesson/SKILL.md` — rules R1–R12 and the Verification section.
2. `/Users/cervoll/.claude/skills/visual-lesson/courses/tileir/BUILDER_BRIEF.md` — the constraints the builder was given (including the list of past mistakes).
3. Your lesson's row in `/Users/cervoll/.claude/skills/visual-lesson/courses/tileir.json`.
4. The lesson file itself.

## Check, in this order
1. **Logic.** Extract `<script id="logic">` and run it in node; the self-test must pass. Read the oracle: is it genuinely independent of the simulator (not the same code path)? If not, write an independent check yourself.
2. **Numbers.** Recompute every number, value, address, byte, step index and count quoted in the prose, by your own independent calculation (not by calling the page's functions). List each with ✓/✗.
3. **Doc facts.** For every claim about Tile IR, check it against the official docs (https://docs.nvidia.com/cuda/tile-ir/latest/sections/…, via WebFetch or `mcp__MaaS-Nsight-Copilot-CUDA__search_cuda_docs`). Anything wrong → fix. Anything unverifiable → remove or label on the page (示意 / 本课构造 / 推断).
4. **Rules R1–R12**, especially: prose above the stepper / above each load button states only setup + question (no answers, no results); predictions require applying the mechanism and aren't answered by an earlier reveal or by the UI; no meta/usage text (怎么读, 点击, 点出, 跳过, 下一课, 第 N 课); collapsed main line self-contained (every term used in main line, formulas, listing or 接下来 defined in the main line); simplified models labelled; each experiment has its own preset with distinct predictions; depth ≤ 3 nested details; no unspecified/UB value shown as a concrete number.
5. **Independence.** No reliance on, links to, or titles of GPU-course lessons. Sibling Tile IR lessons referred to only by exact title from tileir.json.
6. **UI.** `node --check` the UI script. Markers `<!--PREREQ--><!--/PREREQ-->` and `<!--DAGNAV--><!--/DAGNAV-->` present and empty.

## Fix
Edit only this lesson file. Do not touch the manifest, other lessons, nav scripts; do not publish. After fixing, re-run the self-test and `node --check`.

## Hand-back (final message, concise)
- Findings, each with: what was wrong → what you changed (or why you left it).
- The numbers table (✓/✗) after fixes.
- Doc facts table: verified (URL#section) / labelled / removed.
- Final self-test output line.
