# Prompt Templates for the De-Entropy Loop

在各阶段派生子代理或调用 Codex 时，按当前项目上下文填充 `<...>` 占位符即可。

---

## 1. Fresh-Context Explorer Subagent Prompt（Phase 1 独立探索子代理）

每轮开始时，用 `Agent` 工具（`subagent_type: "general-purpose"` 或 `"Explore"`）启动一个全新上下文的只读探索代理：

```text
You are the fresh-context explorer for round <N> of a First-Principles Entropy-Reduction (第一性原理降熵) pass on <PROJECT_NAME> (<ONE_LINE_PROJECT_DESCRIPTION>).
Mode: <pareto | converge> (in `pareto` mode, prioritize the top-5 highest-ROI items that remove ~80% of the entropy; reserve `Strong` strictly for high-leverage debt).
Work READ-ONLY in <WORKDIR_PATH> (branch <BRANCH_NAME>). Do not edit files, do not commit, and do not run slow end-to-end benchmark suites (<HEAVY_SUITE_NOTE>). You may run fast targeted tests (<FAST_TEST_CMD>) to verify hypotheses.

SCOPE:
<SPECIFY_DIRECTORIES_MODULES_OR_GIT_DIFF_RANGE>

FIRST-PRINCIPLES MODEL:
<1_TO_3_SENTENCES_DEFINING_WHAT_THIS_SCOPE_ESSENTIALLY_DOES_AND_NOTHING_MORE>

GOAL:
Find concrete, high-confidence entropy and deepening opportunities in the scope:
1. Dead or unreachable code (branches no caller can reach, write-only fields, unused variables/parameters, leftovers from earlier refactors).
2. Redundant checks already guaranteed by an upstream boundary (parser, validator, loader, type constructor — verify the upstream guarantee in code before proposing removal).
3. Dual representations, duplicated helpers/constants across modules, or mutable global state that can drift across runs.
4. Duplicated logic or parallel branches that belong in one table or shared normal form.
5. Shallow modules (interface nearly as complex as implementation), pass-through fields/hooks used in only one place, or leaky seams. Apply the deletion test: does deleting it concentrate complexity or just move it? Use the codebase-design vocabulary: module, interface, depth, seam, adapter, leverage, locality.
6. Docstrings, README, CLAUDE.md/AGENTS.md, or ADR statements that have drifted from the code, or tests that test past the interface.
7. Correctness or contract regressions introduced by recent changes in scope.

PROJECT RULES & INVARIANTS:
- Read CLAUDE.md / AGENTS.md (and relevant docs/adr/) first.
- Core correctness and public interface invariants are non-negotiable: <KEY_INVARIANTS>.
- Prefer deleting entities over adding helpers ("如无必要，勿增实体"); a new helper must eliminate >= 2 real copies.
- Amend existing docs in place; add no history narration.

DO NOT RE-PROPOSE (Ledger from rounds 1..<N-1>):
- Already done: <LIST_DONE_ITEMS>
- Deferred (low ROI): <LIST_DEFERRED_ITEMS>
- Deliberately kept / rejected (with reasons): <LIST_REJECTED_AND_KEPT_ITEMS>
- Already examined and judged fine: <LIST_JUDGED_FINE_MODULES>

OUTPUT (your final message is the report):
1. A numbered list of candidates, **ranked strictly by ROI / leverage descending**. For each:
   - Title
   - Files with 1-indexed line numbers
   - The problem (which entropy category & why it hurts human comprehension, soundness clarity, or extensibility)
   - Proposed change in plain words (and what upstream guarantee it relies on, if removing a check)
   - Deletion-test verdict
   - Benefit & risk
   - Strength: `Strong` (high-leverage structural/debt win; in `pareto` mode, aim for at most the top 5) | `Worth exploring` (moderate/low ROI; will be deferred in `pareto` mode) | `Speculative`
2. A list of files/areas you examined this round and judged fine (so later rounds can skip them).
3. If you find no substantive candidate worth changing (only wording nits or nothing at all), state `NO FURTHER REDUNDANCY` plainly — that is a valid, expected result.
```

---

## 2. Round Implementer Subagent Prompt（Phase 2 批次实现子代理，可选）

如果主会话希望保持上下文精简，可将核实与逐项提交委托给实现子代理（若候选较少，主会话直接完成即可）：

```text
Implement round <N> of the first-principles entropy-reduction loop on <PROJECT_NAME> in <WORKDIR_PATH> (branch <BRANCH_NAME>, starting at tag <PREV_TAG>).
Never push, never use bare `git stash`, never touch other worktrees/branches, and do not run slow end-to-end benchmark suites (<HEAVY_SUITE_CMD>).
Follow project rules (<KEY_PROJECT_RULES>).

CANDIDATES TO PROCESS:
<NUMBERED_CANDIDATE_LIST>

PROTOCOL FOR EACH ITEM:
1. Verify the claim in code first. If the premise is false or breaks a correctness/boundary/persistence invariant, skip the item and record the exact reason.
2. Implement the minimal, cleanest change ("如无必要，勿增实体").
3. Run the fast check gate (`<FAST_CHECK_CMD>`) and ensure 100% pass.
4. Create ONE atomic commit per item. The commit message must state what was removed/simplified and WHY it is safe (e.g., which upstream invariant guarantees it, or which duplicate it unified).

Return a concise summary of: (a) each commit created (hash + title + net lines), and (b) any candidate skipped with its technical reason.
```

---

## 3. Codex Correctness Gatekeeper Review Prompt（Phase 3 正确性守门审查）

每轮提交完成后，调用 `codex:codex-rescue` 子代理、`codex-companion.mjs adversarial-review` 或 `codex exec -s read-only`（注：在非交互式子 shell 中调用 `codex` 时，确保 `$HOME/.local/bin` 在 `PATH` 中）：

```text
Review-only: do not edit files and do not commit.
Repository / worktree: <WORKDIR_PATH>, branch <BRANCH_NAME>.
Mode: <pareto | converge>.
Review the commits in `git log <PREV_TAG>..HEAD` (round <N> of a first-principles entropy-reduction pass on <PROJECT_NAME>). Read CLAUDE.md / AGENTS.md for project rules and non-negotiable invariants.

Your role is **Correctness & Contract Gatekeeper**, not a micro-simplification perfectionist. Classify every finding strictly as `[Blocking]` or `[Non-blocking]`:

1. `[Blocking]` — Correctness or contract regressions: any necessary condition dropped or weakened, any public API / CLI / persisted-schema / cache-key compatibility broken, any raw exception escaping a public boundary, or any cache/metadata race introduced by the simplification.
2. `[Blocking]` — Broken aftermath of this round's commits: newly orphaned dead helpers, unused parameters/fields, callers or tests left out of sync, or docstrings/docs statements rendered false by these commits.
3. `[Non-blocking]` — Optional follow-ups: further micro-simplifications, extra helper extraction, naming/wording polish, or out-of-scope refactoring ideas. Do NOT block approval on these in `pareto` mode; list them briefly so the caller can record them as deferred.
4. Focus areas for this round's commits:
   <BULLET_LIST_OF_THIS_ROUNDS_KEY_CHANGES_AND_SPECIFIC_QUESTIONS>

Give per-item reasoning with `file:line` and an explicit `[Blocking]` / `[Non-blocking]` tag. If there are no `[Blocking]` issues, state clearly: `NO BLOCKING ISSUES`.
```

---

## 4. Codex First-Principles Simplification Audit Prompt（仅用于 `--converge` 模式或显式深度审计）

当希望让 Codex 直接作为独立视角扫描某模块或全仓残留冗余时使用：

```text
You are reviewing <PROJECT_NAME> (read CLAUDE.md / AGENTS.md for its architecture and invariants).
Task: first-principles simplification audit of <SCOPE_PATHS> as of HEAD.

Essential responsibility of this scope:
<1_TO_3_SENTENCES_FIRST_PRINCIPLES_MODEL>

Previous commits (<PREV_COMMITS_SUMMARY>) already handled <DONE_SUMMARY>.
Deliberately kept (do NOT re-propose): <DELIBERATELY_KEPT_LIST>.

Find concrete, high-confidence simplifications that remain:
- Dead code (branches/fields/variables no caller can reach)
- Checks already guaranteed by an upstream validator/loader/type boundary
- Duplicated logic or parallel dispatch that can be unified into one table/helper
- Needless generality, pass-through indirection, or shallow modules failing the deletion test

Report only actionable, verified findings with `file:line` and why each deletion/unification is safe. If no substantive redundancy remains, reply with "NO FURTHER REDUNDANCY".
```
