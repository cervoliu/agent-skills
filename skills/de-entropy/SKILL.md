---
name: de-entropy
description: Run an automated First-Principles Entropy-Reduction Loop (第一性原理降熵闭环) over a given codebase, module, directory, or branch diff. Use whenever the user asks to "降熵", "从第一性原理降熵", "第一性原理降熵闭环", "按第一性原理精简/去冗余", "重构降熵直到收敛", "de-entropy", "entropy reduction loop", or wants an automated multi-round code quality / architecture simplification loop with fresh-context exploration, atomic commits, and Codex adversarial review until convergence.
argument-hint: "[scope: directory, module, or base..HEAD diff]"
---

# First-Principles Entropy-Reduction Loop（第一性原理降熵闭环）

从第一性原理（First Principles）与奥卡姆剃刀（「如无必要，勿增实体」）出发，对给定范围的代码执行**全自动、可追溯、带独立对抗审查的多轮降熵闭环**，持续迭代直到找不出新的实质改进点（收敛）。

本技能融合 `/codebase-design` 的深模块词汇表（**module**、**interface**、**depth**、**seam**、**adapter**、**leverage**、**locality**）；若当前上下文尚未加载该词汇表，可在首轮调用 Skill 工具加载 `codebase-design`。

---

## 一、核心设计哲学

### 1. 第一性原理立锚（Essential Model vs. Accidental Complexity）
在审视任何具体代码细节之前，先写出目标范围的**第一性原理职责模型**：
- 用一句话或一个极简数据流/状态转换式回答：**「这个模块/子系统存在的唯一理由是什么？它的输入、核心变换与输出最少需要哪几步？」**
- 凡是不直接服务于这一本质模型的结构、分支、抽象层或状态，一律视为「偶发复杂度（Accidental Complexity）」，必须举证其存在必要性，否则予以精简或删除。

### 2. 奥卡姆剃刀与深模块准则（Occam's Razor & Deep Modules）
- **宁删勿加**：优先通过**删除实体**来降熵，而非引入新的包装层或 helper。新增一个共享 helper 必须至少消除 $\ge 2$ 处真实重复。
- **删除测试（The Deletion Test）**：假想删掉某个模块、类、函数、钩子或字段——如果复杂度随之消失，说明它只是透传层（pass-through）或投机性泛化；如果复杂度被迫散落到 $N$ 个调用方，说明它是赚回本钱的深模块（Deep Module）。
- **接缝纪律（Seam Discipline）**：「一个 adapter 只是假想的 seam，两个以上才是真实的 seam。」不要为尚未存在的变体预留抽象层。

### 3. 六大降熵靶点（Six Categories of Entropy）
每轮扫描按以下六个维度系统筛查：
1. **死代码与不可达路径（Dead & Unreachable Code）**：只写不读的字段、没有任何调用方的参数/返回值、因上游演进或前序重构而失去生产者的分支、无测试或真实调用支撑的投机代码。通过静态引用追踪或小测试实证不可达后彻底拔除。
2. **上游已保证的防御性冗余（Redundant Defensive Checks）**：已被上游边界（如语法解析器、配置/Schema 加载器、类型系统、入口校验层）严格保证的不变量，内部模块不再层层重复防卫。删除时必须在 commit message 中写明**所依赖的上游保证**。
3. **双重表示与状态漂移（Dual Representations & Drift）**：同一事实在多处定义、用两套数据结构维护、或放进跨调用存活的全局可变状态。收敛为单一事实来源（Single Source of Truth）与受控的作用域生命周期。
4. **重复逻辑与同构分派（Duplicated Logic & Dispatch）**：多处结构雷同的条件分支、遍历或规则处理，合并为声明式分派表（table-driven dispatch）或统一正规化入口。
5. **浅模块与职责泄漏（Shallow Modules & Leaky Seams）**：接口几乎与实现一样复杂的浅模块、职责跨越模块接缝泄漏、或测试绕过公开接口直接耦合内部私有实现。
6. **文档漂移与历史叙事噪音（Doc Drift & History Narration）**：docstring、`README`、项目指令文件（`CLAUDE.md` / `AGENTS.md`）、架构决策记录（ADR）与当前代码不符，或残留“旧版做法 / 被拒绝方案”等历史流水账。**就地修改（amend in place）现有文档，不新增替代性文档，保持精炼直观**。

### 4. 有据保留护栏（When NOT to Cut）
降熵的目标是**降低人类理解成本**，绝不是盲目压行数（code golfing）：
- **守公开边界与外显契约**：公开 API 的参数校验、CLI 标志与退出码、HTTP/RPC 响应字段投影（勿把内部结构体不加过滤直接暴露到外部接口）、对外错误分类边界不可削弱。
- **守持久化与增量续跑兼容性**：落盘缓存、数据库 Schema、或带版本号的持久化文件格式与缓存键（cache key）不可静默删改字段，避免新旧数据混杂导致读取端或续跑逻辑异常。
- **守正确性不变量与热路径性能**：核心正确性/安全性检查一条不丢；经实测提供显著加速的快速路径守卫与缓存命中短路（确保先查缓存再触发昂贵 I/O 或计算，且缓存回填时保持元数据与内容原子一致）必须保留。
- **守本质复杂度**：问题域本身固有的复杂度若已处于最简表达，明确判定为「无需改动」并记入账本，防止后续轮次反复拉锯。

---

## 二、全自动闭环执行协议（The Loop Protocol）

除非用户另有要求，一旦启动本技能，**全程自动推进多轮迭代直至收敛，无需每轮停下来等待用户确认**。

### Phase 0：定界、立锚与基线（Scope, Anchor & Baseline）
1. **确定范围（Scope）**：
   - 若用户指定了目录/模块或分支增量（如 `git diff <base>..HEAD`），严格锁定在该范围内；
   - 若待处理改动包含「底层架构拆分」与「上层新特性接入」两个可解耦阶段，可拆成两个递进分支（先在第一阶段分支跑完降熵闭环至收敛，再将第二阶段 rebase 上去跑闭环）。
   - 若用户未指定范围，查看 `git status`、近期 `git log --oneline` 热点及目录结构，聚焦改动密集或耦合度最高的模块。
2. **阅读项目约束**：读取仓库内的 `CLAUDE.md` / `AGENTS.md`、领域词汇表（`GLOSSARY.md`）、相关 `docs/adr/`，提炼：
   - 目标范围的**第一性原理职责模型**（1–3 句话）；
   - **不可违背的项目约束**（正确性不变量、依赖边界、文档与提交规范等）。
3. **分支保护与基线门禁**：
   - 确保在独立工作分支或独立 worktree 上工作，**不在循环中途合并回主分支或擅自 `git push`**。
   - 运行项目的快速测试与 lint 门禁，确认基线全绿。
   - 打下起始标签：`<prefix>/iteration-0`（或 `iteration-0`）。
4. **初始化去重账本（De-Entropy Ledger）**：
   在会话中维护三张清单：
   - `Done`：已落地的精简 commit 及理由；
   - `Rejected / Deliberately Kept`：经核实前提不成立、或有充分理由刻意保留的项（附具体原因）；
   - `Judged Fine`：已审视确认干净、后续轮次可跳过的模块/路径。

---

### Phase 1：新鲜上下文独立探索（Fresh-Context Exploration — Round $N$）
为避免同一上下文反复阅读代码产生锚定偏见，每轮开启时派生一个**只读的 Fresh-Context 探索子代理**（`Agent` 工具，或只读 `codex exec` 审计）。Prompt 模板见 [references/prompts.md](references/prompts.md)。

向探索子代理传递的 Brief 包含：
1. **只读纪律**：严禁修改文件、严禁 commit、严禁运行耗时的重型端到端基准套件（可运行快速定向单测验证假设）。
2. **审查范围与第一性原理模型**：明确审查哪些文件或 `git diff <base>..HEAD`，以及该范围的第一性原理职责定义。
3. **六大降熵维度与 `/codebase-design` 词汇表**：要求对每个发现执行 Deletion Test，并同时检查是否存在正确性回归。
4. **去重账本（Do-Not-Repropose）**：传入前 $N-1$ 轮的 `Done`、`Rejected / Deliberately Kept`、`Judged Fine` 完整清单，禁止重复提议。
5. **输出格式**：
   - 编号候选列表：每项含「标题、`file:line`、问题本质、拟议改法、Deletion Test 结论、收益、风险、推荐强度（`Strong` / `Worth exploring` / `Speculative`）」；
   - 本轮审视过且判定干净无须改动的部分（并入 `Judged Fine`）；
   - 若确实没有值得改的实质项，直接声明 `NO FURTHER REDUNDANCY`。

---

### Phase 2：事实核实与原子化实现（Verify, Implement & Atomic Commit）
收到探索报告后，按以下步骤处理：
1. **过滤与事实核实（Fact-Check First）**：
   - 直接丢弃 `Speculative` 和纯措辞/排版级微调（nit）；
   - 对每个 `Strong` / `Worth exploring` 候选，**先在源码中核实其前提是否 100% 成立**（如核对所有调用点、上游校验逻辑、持久化兼容性）。
   - 若前提不成立，或改动会破坏外部契约/可读性/性能，**跳过该项**并将原因记入 `Rejected / Deliberately Kept` 账本。
2. **一件事一个 Commit（Atomic Commits）**：
   - 按独立候选项或内聚模块逐个修改；
   - 每改完一项，立即运行快速验证门禁（单测 + lint）确保全绿；
   - 单独创建一个清晰的 commit：正文写明**「删/改了什么，以及凭什么能这么改（依赖了哪条上游不变量、领域公理，或消除了哪几处重复）」**，保持提交历史清晰可追溯。
3. **慢速测试节流（Heavy Suite Throttling）**：
   - **不在每个 commit 后全量重跑耗时漫长的端到端语料或重型集成测试**；
   - 日常原子提交依靠快速单测 + lint + 独立代码审查把关；
   - 仅当修改可能影响核心语义输出时针对受影响子集做定向验证，将全量回归留到轮次末尾或闭环收敛点运行一次。

---

### Phase 3：Codex 对抗式独立审查（Adversarial Review Loop）
当本轮所有通过核实的候选均已 commit 并通过快速门禁后，启动 **Codex 独立对抗审查**：
- 调用方式（按环境可用性择优）：
  1. 使用 `Agent` 工具调用 `codex:codex-rescue` 子代理（Review-only 模式）；
  2. 或运行 `codex-companion.mjs adversarial-review --wait --base <prev-tag> --scope branch "..."`；
  3. 或运行 `codex exec -s read-only "..."`。
- **审查重点**（Prompt 模板见 [references/prompts.md](references/prompts.md)）：
  1. **正确性与契约回归（Correctness & Contracts First）**：本轮 `git log <prev-tag>..HEAD` 是否意外削弱了必要条件？是否改变了公开 API / CLI / 持久化格式契约？是否有未捕获异常逃逸或缓存不一致？
  2. **降熵彻底性**：修改后是否留下了新的死代码、未使用的变量/参数、未同步更新的调用方或文档漂移？
- **审查修复小闭环**：
  - 若 Codex 找出真实问题，立即修复 → 跑快速门禁 → 新增或修正 commit → **再次送交 Codex 复审**；
  - 若某条意见经核实属于误报或违背已定架构决策（ADR），记录反驳理由并记入 `Deliberately Kept`；
  - 持续复审直到 Codex 对本轮给出通过结论（无实质问题）。

---

### Phase 4：打标与收敛判定（Tag & Convergence Gate）
1. **打轮次 Tag**：本轮 Codex 审查通过后，在当前 HEAD 打下轻量标签：`iteration-N`（或 `<prefix>/iteration-N`）。
2. **收敛判定（Stopping Condition）**：
   - **情况 A（收敛）**：当新一轮 Fresh-Context 探索子代理与 Codex 简化审计均未发现任何新的实质候选（仅剩措辞级微调或直接返回 `"NO FURTHER REDUNDANCY"`）时，闭环在最新 Tag 处**正式收敛**。
   - **情况 B（继续迭代）**：若本轮有实质改动落地，更新账本后**自动开启 Round $N+1$（回到 Phase 1）**，直到触发情况 A。

---

### Phase 5：收敛终验与结构化汇报（Final Verification & Report）
当闭环宣告收敛后：
1. **全量终验**：
   - 确认全量单测与 lint 100% 通过；
   - 若项目配有慢速回归套件或基准测试，在收敛点运行一次并与基线比对。
2. **输出收敛报告**：
   - **收敛概览**：工作分支、收敛 Tag、迭代轮数、commit 数量、净代码行数变化（`+X / -Y`）、门禁验证结论，并注明是否已合入主分支或推送。
   - **第一性原理模型**：概括该范围的核心职责模型。
   - **降熵清单（「删/改了什么，以及凭什么能删」）**：按类别或按提交列出核心精简点及其安全性依据。
   - **有据保留清单（Deliberately Kept）**：列出审视过但因边界契约、兼容性、性能或架构决策而刻意保留的设计。
