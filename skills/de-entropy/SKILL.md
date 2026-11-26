---
name: de-entropy
description: Run an automated First-Principles Entropy-Reduction Loop (第一性原理降熵闭环) over a given codebase, module, directory, or branch diff. Use whenever the user asks to "降熵", "从第一性原理降熵", "第一性原理降熵闭环", "按第一性原理精简/去冗余", "重构降熵直到收敛", "de-entropy", "entropy reduction loop", or wants an automated multi-round code quality / architecture simplification loop with fresh-context exploration, atomic commits, and Codex adversarial review until convergence.
argument-hint: "[scope: directory, module, or base..HEAD diff]"
---

# First-Principles Entropy-Reduction Loop（第一性原理降熵闭环）

从第一性原理（First Principles）与奥卡姆剃刀（「如无必要，勿增实体」）出发，对给定范围的代码执行**全自动、可追溯、带独立对抗审查的多轮降熵闭环**，持续迭代直到找不出新的实质改进点（收敛）。

本技能融合 `/codebase-design` 的深模块词汇表（**module**、**interface**、**depth**、**seam**、**adapter**、**leverage**、**locality**），如果尚未加载该词汇表，可在首轮调用 Skill 工具加载 `codebase-design`。

---

## 一、核心设计哲学

### 1. 第一性原理立锚（Essential Model vs. Accidental Complexity）
在审视任何具体代码细节之前，先写出目标范围的**第一性原理职责模型**：
- 用一句话或一个极简数学/数据流式子回答：**「这个模块/子系统存在的唯一理由是什么？它最少只需要做哪几件事？」**
  - 例：`teagle/candidate` 只需要做三件事：解析已验证的 IR → 符号执行一次 launch → 输出写集与合法性条件。
  - 例：验证器主干模型：`case（问题对象）→ extraction（捕获程序）→ semantics（共享语义）→ obligations（证明义务）→ solve（求解与反例确认）`。
- 凡是不直接服务于这一本质模型的结构、分支、抽象层或状态，一律视为「偶发复杂度（Accidental Complexity）」，必须举证其存在必要性，否则予以精简或删除。

### 2. 奥卡姆剃刀与深模块准则（Occam's Razor & Deep Modules）
- **宁删勿加**：优先通过**删除实体**来降熵，而非引入新的包装层或 helper。新增一个 helper 必须至少消除 $\ge 2$ 处真实重复。
- **删除测试（The Deletion Test）**：假想删掉某个模块、类、函数、钩子或字段——如果复杂度随之消失，说明它只是透传层（pass-through）或投机性泛化；如果复杂度被迫散落到 $N$ 个调用方，说明它是赚回本钱的深模块（Deep Module）。
- **接缝纪律（Seam Discipline）**：「一个 adapter 只是假想的 seam，两个以上才是真实的 seam。」不要为尚未存在的变体预留抽象层。

### 3. 六大降熵靶点（Six Categories of Entropy）
每轮扫描按以下六个维度系统筛查：
1. **死代码与不可达路径（Dead & Unreachable Code）**：只写不读的字段、没有任何调用方的参数/返回值、因上游版本演进或前序重构而失去生产者的分支、无测试或真实语料支撑的投机代码。用 grep、调用链追踪或小脚本实证不可达后彻底拔除。
2. **上游已保证的防御性冗余（Redundant Defensive Checks）**：已被上游边界（如语法解析器、IR verifier、schema loader、类型构造函数）严格保证的不变量，内部模块不再层层重复校验。删除时必须在 commit message 中写明**所依赖的上游保证**。
3. **双重表示与状态漂移（Dual Representations & Drift）**：同一事实在两处定义、用两套结构表示、或放进跨调用存活的进程级可变全局注册表。收敛为单一事实来源（Single Source of Truth）与受控的作用域生命周期。
4. **重复逻辑与同构分派（Duplicated Logic & Dispatch）**：多处结构雷同的条件分支、AST 遍历或规则处理，合并为声明式分派表（table-driven rules）或统一正规化入口。
5. **浅模块与职责泄漏（Shallow Modules & Leaky Seams）**：接口几乎与实现一样复杂的浅模块、职责跨越模块接缝泄漏（如高层验证逻辑泄漏进底层解释器，或特定后端细节残留于通用核心）、测试绕过公开接口耦合内部私有结构。
6. **文档漂移与历史叙事噪音（Doc Drift & History Narration）**：docstring、`README`、`CLAUDE.md`、ADR 与当前代码不符，或残留“旧版做法 / 被拒绝方案”等历史流水账。**就地修改（amend in place）现有文档，不新增替代性文档，保持精炼直观**。

### 4. 有据保留护栏（When NOT to Cut）
降熵的目标是**降低人类理解成本**，绝不是盲目压行数（code golfing）：
- **守边界与外显 Schema**：公开入口的显式参数/类型校验、CLI 退出码契约、HTTP 响应字段投影（勿把内部 dataclass 的 `to_dict()` 无过滤直接摊进公开 API）、错误分类边界（如 `UnsupportedSemantics` vs 原始异常）不可削弱。
- **守磁盘持久化与断点续跑兼容性**：落盘缓存（如 `runs/` 下的索引或带版本号 `RAW_VERSION` 的断点续跑 JSON 记录）的字段形状与缓存键（cache key）不可静默删改，避免新旧记录在同一版本目录下混杂导致读取端或续跑逻辑异常。
- **守健全性（Soundness）与性能/缓存命中路径**：项目铁律中的健全性检查一条不丢；经实测提供显著加速的快速路径守卫（如避免 2× 退化的早期过滤）以及持久化缓存命中短路（务必在触发昂贵 I/O 或全文件哈希前先查内存/持久化索引，且在缓存未命中重算后用同一次 `stat` 元数据回填键与值）必须守住。
- **守本质复杂度**：问题域本身固有的复杂度（如嵌套作用域恢复、必要的符号生命周期保活）若已处于最简表达，明确判定为「无需改动」并记入账本，防止后续轮次反复拉锯。

---

## 二、全自动闭环执行协议（The Loop Protocol）

除非用户另有要求，一旦启动本技能，**全程自动推进多轮迭代直至收敛，无需每轮停下来等待用户点头**。

### Phase 0：定界、立锚与基线（Scope, Anchor & Baseline）
1. **确定范围（Scope）**：
   - 若用户指定了目录/模块（如 `teagle/candidate`）或分支增量（如 `git diff main..HEAD`），严格锁定在该范围内；
   - 若一个大特性包含「通用层重构/拆分」与「新功能接入」两阶段，建议拆成两个独立递进分支（先在 Part 1 上跑完降熵闭环至收敛，再将 Part 2 rebase 到 Part 1 收敛点上跑第二轮闭环）。
   - 若用户未指定范围，先查看 `git status`、近期 `git log --oneline` 热点及仓库结构，聚焦改动最频繁或理解债务最重的模块。
2. **阅读项目约束**：读取 `CLAUDE.md` / `AGENTS.md`、`GLOSSARY.md`（及全局词汇表）、相关 `docs/adr/`，提炼：
   - 目标范围的**第一性原理职责模型**（1–3 句话）；
   - **不可违背的铁律**（健全性规则、禁止顶层重型 import、文档风格、提交规范等）。
3. **分支保护与基线门禁**：
   - 确保在独立工作分支（如 `refactor`、`simplify` 或指定实验分支）或独立 worktree 上工作，**不在循环中途合并回 `main` 或未经允许 `git push`**。
   - 运行快速测试与 lint 门禁（如 `make check` / `pytest` + `ruff`），确认基线全绿。
   - 打下起始标签：`<prefix>/iteration-0`（或 `iteration-0`）。
4. **初始化去重账本（De-Entropy Ledger）**：
   在会话上下文或临时笔记中维护三张清单：
   - `Done`：已落地的精简 commit 及理由；
   - `Rejected / Deliberately Kept`：经核实不成立、或有充分理由刻意保留的项（附具体原因）；
   - `Judged Fine`：已审视确认干净、后续轮次可跳过的模块/路径。

---

### Phase 1：新鲜上下文独立探索（Fresh-Context Exploration — Round $N$）
避免同一上下文反复看同一份代码产生「盲视」或「自我合理化」，每轮开启时优先派生一个**只读的 Fresh-Context 探索子代理**（`Agent` 工具，或只读 `codex exec` 审计）。子代理与审查的详细 Prompt 模板见 [references/prompts.md](references/prompts.md)。

向探索子代理传递的 Brief 必须包含：
1. **只读纪律**：严禁修改文件、严禁 commit、严禁跑耗时的全量语料/重型 benchmark（可跑几秒钟的定向单测实证假设）。
2. **审查范围与第一性原理模型**：明确看哪些文件或 `git diff <base>..HEAD`，以及该范围的第一性原理职责定义。
3. **六大降熵维度与 `/codebase-design` 词汇表**：要求对每个发现执行 Deletion Test，并同时检查是否有前序改动引入的健全性/语义回归。
4. **去重账本（Do-Not-Repropose）**：把前 $N-1$ 轮的 `Done`、`Rejected / Deliberately Kept`、`Judged Fine` 完整传给它，禁止重复提议。
5. **输出格式**：
   - 编号候选列表：每项含「标题、`file:line`、问题本质、拟议改法、Deletion Test 结论、收益、风险、推荐强度（`Strong` / `Worth exploring` / `Speculative`）」；
   - 本轮审视过且判定干净无须改动的部分（并入 `Judged Fine`）；
   - 若确实没有值得改的实质项，直接声明 `NO FURTHER REDUNDANCY`。

---

### Phase 2：事实核实与原子化实现（Verify, Implement & Atomic Commit）
收到探索报告后，由主代理（或实现子代理）严格按以下步骤处理：
1. **过滤与事实核实（Fact-Check First）**：
   - 直接丢弃 `Speculative` 和纯措辞/排版级微调（nit）；
   - 对每个 `Strong` / `Worth exploring` 候选，**先在源码中核实其前提是否100%成立**（例如：声称某参数所有调用方一致，必须逐个核对调用点；声称某检查上游已做，必须核实上游源码或实测）。
   - 若前提不成立，或改动会破坏边界契约/可读性/性能，**果断跳过**，将原因记入 `Rejected / Deliberately Kept` 账本。
2. **一件事一个 Commit（Atomic Commits）**：
   - 按模块或按独立候选项逐个修改；
   - 每改完一项，立即运行快速验证门禁（`pytest` + `ruff` / `make check`）确保全绿；
   - 单独创建一个清晰的 commit：标题采用规范前缀（`refactor(scope): ...` / `fix(scope): ...` / `docs(scope): ...`），正文写明**「删/改了什么，以及凭什么能这么改（依赖了哪条上游不变量、领域公理，或消除了哪两处重复）」**，使 commit 序列本身可直接用作代码走读讲义。
3. **重型语料/基准测试节流（Corpus / Heavy Suite Throttling）**：
   - **切勿在每个 commit 后全量重跑耗时数十分钟的语料或端到端套件**；
   - 纯结构性重构只需依赖快速单测 + lint + Codex 审查；
   - 仅当某项修改可能改变求解器输入、公式编码或核心语义输出时，才针对受影响的用例目录做定向验证，将全量语料对比留到整个批次/闭环收敛时跑一次。

---

### Phase 3：Codex 对抗式独立审查（Adversarial Review Loop）
当本轮所有通过核实的候选均已 commit 并通过快速门禁后，启动 **Codex 独立对抗审查**：
- 调用方式（按环境可用性择优）：
  1. 使用 `Agent` 工具调用 `codex:codex-rescue` 子代理（Review-only 模式）；
  2. 或通过 Bash 运行 `codex-companion.mjs adversarial-review --wait --base <prev-tag> --scope branch "..."`；
  3. 或通过 Bash 运行 `codex exec -s read-only "..."`。
- **审查重点**（Prompt 模板见 [references/prompts.md](references/prompts.md)）：
  1. **健全性与正确性回归（Soundness & Correctness First）**：本轮 `git log <prev-tag>..HEAD` 是否意外削弱了任何必要条件？是否放行了原本应拒绝的非法输入？是否有未捕获异常逃逸出公开边界？是否引入命名冲突或状态别名？
  2. **降熵彻底性**：修改后是否留下了新的死代码、未使用的辅助函数、不再匹配的注释/文档或半途而废的抽象？
- **审查修复小闭环**：
  - 若 Codex 找出真实问题，立即修复 → 跑快速门禁 → 新增独立 commit → **再次请 Codex 对更新后的分支复审**；
  - 若 Codex 提出的某点经核实属于误报或违反已定 ADR，记录明确反驳理由并记入 `Deliberately Kept`；
  - 持续复审直到 Codex 对本轮给出通过结论（无必须修复的问题）。

---

### Phase 4：打标与收敛判定（Tag & Convergence Gate）
1. **打轮次 Tag**：本轮 Codex 审查通过后，在当前 HEAD 打下轻量标签：`iteration-N`（或多阶段分支下的 `<prefix>/iteration-N`）。
2. **收敛判定（Stopping Condition）**：
   - **情况 A（探索即收敛）**：若 Phase 1 的新鲜上下文探索子代理未发现任何新的 `Strong` / `Worth exploring` 实质候选（仅剩措辞级小问题或报告收敛），且对全分支做一次最终 Codex 简化审计也回复无更多实质冗余（`"NO FURTHER REDUNDANCY"`），则闭环在上一轮 Tag 处**正式收敛**。
   - **情况 B（本轮有实质改动）**：完成 `iteration-N` 打标后，将本轮成果与否决项追加进账本，**立即自动开启 Round $N+1$（回到 Phase 1）**，直到触发情况 A。

---

### Phase 5：收敛终验与结构化汇报（Final Verification & Report）
当闭环宣告收敛后：
1. **全量终验**：
   - 确认全量快速测试与 lint 100% 通过；
   - 若项目配有慢速回归语料/基准套件（如 `suite_status.py`），在收敛点运行一次（或对比受影响范围与 baseline 的 verdict 差异；若出现超时边缘的个别翻动，单独重跑该用例确认是否为求解器/系统负载抖动而非语义回归）。
2. **输出中文收敛报告**（遵守项目的中文术语偏好，如 `@~/.claude/GLOSSARY.md`）：
   - **收敛概览**：工作分支、收敛 Tag（如 `iteration-N`）、总轮数、总 commit 数、净代码行数变化（`+X / -Y`）、测试/lint/语料验证结论，并注明尚未合入 `main` 或尚未推送。
   - **第一性原理模型**：用一两句话概括该范围最终呈现的本质结构（本质层如何串联、职责如何划分）。
   - **降熵清单（「删/改了什么，以及凭什么能删」）**：按轮次或按降熵类别（死代码、上游保证的冗余、重复逻辑合并、接口深化、健全性修复、文档对齐）列出核心改动与依据。
   - **有据保留清单（Deliberately Kept / Declined）**：列出审视过但因健全性、公开边界、性能或 ADR 约束而刻意保留的设计，方便用户快速建立全局心智模型。
   - **可选后续动作**：询问用户是否需要逐个 commit 走读讲解、是否合入主分支/推送，或是否调用 `/archify` 生成收敛后的架构图。
