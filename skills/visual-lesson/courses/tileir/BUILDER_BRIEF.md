# Builder brief — Tile IR course (shared by all lesson builders)

You are building ONE interactive lesson page for a Chinese-language course on CUDA Tile IR.
The course is a DAG of lessons; each lesson = one HTML page = one core mechanism, taught by a
reversible predict-then-reveal stepper ("实验台").

## Read first (in this order)
1. `/Users/cervoll/.claude/skills/visual-lesson/SKILL.md` — the style rules R1–R12, technical notes, verification. These rules are binding.
2. `/Users/cervoll/.claude/skills/visual-lesson/courses/tileir.json` — your lesson's row: `design` is your spec (mechanism, state, prediction, default_example, experiments, deep_nodes, doc_checks, oracle). Also see sibling lesson titles/ids for cross-references.
3. `/Users/cervoll/.claude/skills/visual-lesson/assets/lesson-template.html` — copy this as your starting point.
4. `/Users/cervoll/.claude/skills/visual-lesson/courses/tileir/tile-ir-semantics.html` — a finished lesson in THIS course (same visual system, Tile IR IR style, multi-pane stepper). Use it as the quality bar and for style. Also `/Users/cervoll/.claude/skills/visual-lesson/courses/gpu/cute-layout.html` (a grid → memory-strip lesson).

## Hard constraints
- Write ONLY your own file: `/Users/cervoll/.claude/skills/visual-lesson/courses/tileir/<file from your row>`. Do not edit the manifest, other lessons, the template, or SKILL.md. Do not run `build_nav.py` / `build_map.py`. Do not publish anything (no Artifact tool).
- Keep the `<!--PREREQ--><!--/PREREQ-->` and `<!--DAGNAV--><!--/DAGNAV-->` markers present and EMPTY.
- Crumb: `Tile IR 课程 · <b>短名</b>`.
- The page is a fragment (meta charset, title, style, body content) exactly like the template; KaTeX 0.16.9 via cdnjs with `output:'mathml', colorIsTextColor:true`; semantic TeX colors `#000001` blue, `#000002` yellow, `#000003` teal, `#000004` red. Light/dark tokens from the template.
- The course is INDEPENDENT of the GPU course: the main line must be self-contained and must not rely on, link to, or name GPU-course lessons (e.g. "Layout 函数", "SIMT …"). Refer to sibling Tile IR lessons only by their exact title from tileir.json, never "下一课/第 N 课".
- Never display an unspecified value or a value from an execution with undefined behaviour as a concrete number: show "?" / hatched cells and say "未指定" or "UB".
- Every claim about Tile IR must come from the official docs (base URL https://docs.nvidia.com/cuda/tile-ir/latest/sections/): introduction, prog_model, syntax, bytecode, types, semantics, memory_model, operations, stability, optimization_guide, appendix. Fetch the pages your row's `doc_checks` lists (WebFetch, or the `mcp__MaaS-Nsight-Copilot-CUDA__search_cuda_docs` tool) and verify the specific facts you state. If a fact cannot be verified, either drop it or label it on the page (e.g. "示意" for schematic IR syntax, "本课构造的例子" for examples not in the spec, "推断" for inferences).
- IR text: use verbatim op names and forms where verified. Known verbatim forms (from the docs):
  - `%a1 = make_tensor_view %base, shape = [32, 32], strides = [32, 1] : tensor_view<32x32xf32, strides=[32,1]>`
  - `%view = make_partition_view %tensor_view : partition_view<tile=(64x64), tensor_view<8192x128xf32, strides=[128,1]>>`
  - `%tile0, %res_token0 = load_view_tko weak %view[%c0, %c0] : partition_view<...>, tile<i32> -> tile<64x64xf32>, token`
  - `store_view_tko weak %result_tile, %y_view[%tileIdX, %tileIdY] : tile<...>, partition_view<...>, tile<i32> -> token` (store_view_tko's own spec section could not be read; treat further details as unverified)
  - `%result1, %res_token1 = load_ptr_tko weak %ptr, %mask, %padding token=%token0 : tile<ptr<f32>>, tile<i1>, tile<f32> -> tile<f32>, token`
  - `%token0 = make_token : token`, `%tok3 = join_tokens %tok1, %tok2 : token`
  - `%offsets = iota : tile<8xi32>`, `%ptr_vec = broadcast %ptr_1x : tile<1xptr<i32>> -> tile<8xptr<i32>>`, `%ptrs = offset %ptr_vec, %offsets : tile<8xptr<i32>>, tile<8xi32> -> tile<8xptr<i32>>`
  - `%0 = reshape %cst : tile<i8> -> tile<1x1x1xi8>`, `%0 = permute %arg0 [2, 0, 1] : tile<2x4x8xf16> -> tile<8x2x4xf16>`
  - `%0 = mmaf %lhs0, %rhs0, %acc0 : tile<4x8xf16>, tile<8x2xf16>, tile<4x2xf32>`
  - `%0 = reduce %input dim=0 identities=[0.000000e+0 : f32] : tile<8xf32> -> tile<f32>` with region `(%lhs: tile<f32>, %rhs: tile<f32>) { %add_result = addf %lhs, %rhs : tile<f32>  yield %add_result : tile<f32> }`
  - `%result = scan %input dim=1 reverse=false identities=[1.0 : f32] : tile<8x16xf32> -> tile<8x16xf32>`
  - `%results = for %iv in (%lowerBound to %upperBound, step %step) : tile<i32> iter_values(%val00 = %initVal0) -> (tile<f32>) { ... continue %loopVal0 : tile<f32> }`
  - `%x, %y, %z = get_tile_block_id : tile<i32>`
  - atomics: `%0, %token = atomic_cas_tko relaxed device %ptrs, %cmp, %val : tile<8xptr<i32>>, tile<8xi32> -> tile<8xi32>, token`; `atomic_rmw_tko relaxed device %ptrs, addf, %vals : ...`
  Anything else you write: verify, or mark the listing "示意".

## Mistakes a reviewer found in the reference lesson — do not repeat
1. Results/conclusions written before the experiment's load button (R2). Above a load button: only setup + the question. Results go after the button.
2. Predictions whose answer was already revealed by an earlier step (e.g. asking where a store goes right after revealing the identical load footprint). Only ask what requires applying the mechanism anew.
3. Usage guidance in prose (R12) — includes phrasings like "点出…", "开跑前先…", "点击", "跳过". Phrase it as the content question instead. Widget pane labels may carry legends.
4. Terms used in the collapsed-main-line (formulas, listing, 接下来) but defined only inside a collapsed node (R10). Give a one-clause gloss in the main line.
5. A simplified model presented without saying it is a model (R7). Say what the stepper simplifies.
6. Unverified version numbers or invented examples presented as doc facts.

## Verification you must do before handing back
- Extract `<script id="logic">` and run it in node: the self-test must compare against the independent oracle on every preset and on random inputs, and print a clear pass line. Also check every number quoted in your prose inside the self-test.
- `node --check` the UI script.
- Count `<details class="more">` nesting: balanced, depth ≤ 3.
- Grep your prose for meta text (怎么读, 点击, 点出, 跳过, 下一课, 第 N 课) and for GPU-course lesson titles.
- You may do a quick browser check if you have a way; otherwise skip — the lead will do the browser sweep.

## Hand-back (your final message)
- The file path written and its line count.
- The self-test output.
- A list of EVERY number/step index quoted in the prose, each with where it comes from.
- A list of every doc fact used, each marked: verified (URL + section) / inferred / unverified-labelled-on-page.
- Anything in your design row you changed or could not implement, and why.
