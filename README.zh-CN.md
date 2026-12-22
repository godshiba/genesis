[English](./README.md) | 中文 | [Русский](./README.ru.md)

[![CI](https://github.com/godshiba/genesis/actions/workflows/ci.yml/badge.svg)](https://github.com/godshiba/genesis/actions/workflows/ci.yml)

# GENESIS

Claude Code 的项目操作系统。唯一信条：**未登记的事物不存在。**

GENESIS 给项目一份比任何单个会话都长寿的永久记忆，用一组机械门禁——而非感觉
——来定义“完成”，并把这些门禁接进 Claude Code 的钩子，让纪律自己运转，哪怕
*你*忘了它。它是 Claude Code 现有架构之上的一层薄壳，不替代其中任何部分：在
没有接入 GENESIS 的项目里，它完全沉默。

提炼自六个真实上线的项目（证据记录见
[ANALYSIS.md](./plugins/genesis/ANALYSIS.md)）；完整信条见
[MASTER.md](./plugins/genesis/MASTER.md)；端到端的实际示例见
[EXAMPLES.md](./EXAMPLES.md)。

---

## 目录

- [为什么需要 GENESIS](#为什么需要-genesis) — 它解决的三个问题
- [整体模型](#整体模型四个机制一个闭环) — 各部分如何组合
- [安装与设置](#安装与设置)
- [它如何运作，端到端](#它如何运作端到端) — 协同，谁调用谁
- [各组件详解](#各组件详解)
  - [六个登记簿](#六个登记簿) · [七道门禁](#七道门禁) ·
    [斜杠命令](#斜杠命令技能) · [代理](#代理) · [钩子](#钩子) ·
    [行为层](#行为层)
- [配置与控制](#配置与控制)
- [它影响什么，不影响什么](#它影响什么不影响什么)
- [配套：genesis-usage](#配套genesis-usage)
- [配套：genesis-pace](#配套genesis-pace)
- [仓库地图](#仓库地图) — 浏览源码
- [演进 GENESIS](#演进-genesis) · [许可证](#许可证)

---

## 为什么需要 GENESIS

每个多会话项目都要缴三种税。GENESIS 的存在，就是为了不再缴。

**1. 失忆。** 每个 Claude Code 会话都从空白开始。那个知道你为什么选 SQLite、
知道哪个 API 的文档在撒谎、知道下一步是什么的模型 — 会话一结束就消失。下一个
会话重读代码树、重新推导决策、重新踩同样的地雷。*GENESIS 的解法：* 项目知识
存放在仓库文件（登记簿）里，没有任何会话边界能抹去它，而下一个会话会在你打第
一个字之前自动加载上次的交接。

**2. 漂移。** 一个没有检验过范围、架构和“完成”标准就开工的项目，会慢慢变成
没人决定要做的东西。*GENESIS 的解法：* 准备协议在写代码之前就逼你回答没人问
出口的问题——目的、硬性约束、以及至少三条明确的“不做什么”——并把架构记成契约，
而不是感觉。

**3. 两种中断。** 会话有两种结束方式，都会丢上下文：上下文窗口被填满，Claude
Code 把对话压缩成摘要；或者撞上用量上限，它突然停下。*GENESIS 的解法：* 压缩
前的钩子在摘要之前给工作树拍快照，而 `/genesis:close`（手动，或由配套传感器
触发）在上限到来前写下真正的交接——这样无论哪种情况，下一个会话都是续接，而
不是重来。

贯穿始终的一点：**靠记忆维系的纪律会崩，写进文件和钩子的纪律不会。**

---

## 整体模型：四个机制，一个闭环

GENESIS 是四类东西，作为一个闭环协同运转：

```text
登记簿 — 记忆。docs/registry/ 里的六个 md 文件，存着每个决策、地雷、
        问题和交接。唯一的真相来源。
   ▲ 读 / 写                              ▲ 读 / 写
技能 — 动词。                         钩子 — 免疫系统。
   你（或 Claude）运行的斜杠命令，         在 Claude Code 事件上自动触发的
   用来读取和更新登记簿：init、            shell 脚本：提醒、阻断、快照、
   close、decision……                     恢复 — 无需吩咐。
   │ 把繁重的阅读委派出去
   ▼
代理 — 研究员。技能把大块阅读工作交给的只读子代理，
   好让主上下文窗口保持空闲。
```

- **登记簿**是*状态*——项目知道什么。（[详解](#六个登记簿)）
- **技能**是人或 Claude 调用的*操作*。（[详解](#斜杠命令技能)）
- **代理**是*被委派的分析师*——技能把繁重的阅读（遍历代码树、审计大 diff）交给
  子代理，它烧自己的上下文，只回传结论。（[详解](#代理)）
- **钩子**是*机械执行*——它们在 Claude Code 自己的事件上触发（会话启动、回合
  结束、提交前、写入后），所以哪怕没人记得，规则照样生效。（[详解](#钩子)）

为什么是四个而不是一个：每道门禁都获得*其性质所允许的最强执行方式*。脚本能查
的规则成为钩子。需要项目检查命令的规则成为技能。判断题成为代理的提示词。没有
任何东西停留为口号。

---

## 安装与设置

### 1 — 安装插件

请逐条执行（这是两条独立的命令 — 粘贴成一行会导致 URL 解析失败）：

```text
/plugin marketplace add godshiba/genesis
```

```text
/plugin install genesis@godshiba
```

可选：再装上配套的用量传感器（见 [genesis-usage](#配套genesis-usage)）：

```text
/plugin install genesis-usage@godshiba
```

同样可选：一套规则，决定一个任务值得下多少功夫（见
[genesis-pace](#配套genesis-pace)）：

```text
/plugin install genesis-pace@godshiba
```

### 2 — 初始化项目

在任意项目中（新项目或已有仓库）：

```text
/genesis:init
```

它就**项目本身**采访你——目的、硬性约束、成功标准、至少三条“不做什么”，以及
项目是要测试还是靠 typecheck/lint。它**不会**让你挑选门禁：没有设置窗口，七道
全部默认开启。在已有仓库里，它读取 manifest、git 历史和现有的设计规格，而不是
发问。输出是一份量身定制的 `CLAUDE.md` 加上 `docs/registry/`。设置到此为止——
门禁从这一刻起开始执行，下一个会话会自动从上次交接处续接。

### 3 — 调节或关闭门禁（可选）

每道门禁默认开启。最简单的改法是 **`/genesis:config`**——交互式逐一过一遍每道
门禁，显示当前取值，让你设成 `on` / `warn` / `off`，并替你写好 `settings.json`。
想手动改？见 [配置与控制](#配置与控制)。

---

## 它如何运作，端到端

这就是协同——同一批登记簿，在项目的一生中被技能、代理和钩子触碰。跟着一个项目走：

**① 准备 — `/genesis:init`。** 技能执行五步（采访、调查、架构、分阶段、生成）。
对非平凡项目，它把架构这一步*委派*给 **`genesis-architect`** 代理，后者回传
“依赖图即契约”和决策条目。技能写出 `CLAUDE.md` 并播种 `docs/registry/`：架构
选择落入 `DECISIONS.md`，风险落入 `ISSUES.md`，阶段落入 `ROADMAP.md`。项目从此
有了记忆。

**② 构建 — 钩子加捕获技能，持续进行。** 当 Claude 写代码时，钩子自动触发，无需
命令：
- 创建了不在 `FILES.md` 里的文件 → **g1** 提醒登记（G1）；
- 写了没有问题 id 的 `TODO`/`FIXME` → **g3** 提醒立项（G3）；
- 改了 eslint/vitest 配置 → **g2-config-guard** 提醒修代码胜过放水门禁（G2/G6）；
- 运行 `git commit` → **g2-commit-reminder** 注入“检查命令绿了吗？”（G2）。

  而当有东西值得留存，五秒钟的捕获技能就把它直接写进登记簿：`/genesis:landmine`、
  `/genesis:decision`、`/genesis:issue`。`/genesis:status` 随时打印一屏看板。

**③ 验证 — `/genesis:gate-check`。** 提交前，这个技能审计全部七道门禁并报告
通过/失败。对大 diff（10+ 文件）它*委派*给 **`gate-auditor`** 代理，由其读取
diff 和登记簿并回传结构化报告——让主窗口保持空闲。它从不静默修复：报告，然后
提议。

**④ 收尾 — `/genesis:close`。** 退出仪式：审计、把工作树安顿好、把交接写进
`SESSION_LOG.md`（改了什么、仓库状态、下一个具体步骤）。正是这条记录满足了
Stop 钩子 **g7-session-guard**，否则它会*阻断*一个改了代码却没写交接的回合结束。
close 是解除阻断的正确方式。

**⑤ 挺过中断 — 自动。** 如果上下文窗口在工作中途填满，**g7-precompact-snapshot**
钩子会在 Claude Code 压缩前把工作树状态的痕迹写进 `.session-snapshot.md`。如果
逼近用量上限，配套传感器会让你（或让 Claude）先运行 `/genesis:close`。

**⑥ 恢复 — 自动，零冷启动。** 下一个会话里，**g7-session-resume** 钩子
（SessionStart）读取 `docs/registry/`，在你打字之前注入上次的 `SESSION_LOG`
记录、`ROADMAP` 下一个未勾选任务、未关闭问题数，以及快照（若有）。闭环自行合上，
无需任何人记得去读。

**⑦ 改进 — `/genesis:learn`。** 上线后，这个技能从登记簿中挖出教训：反复出现的
地雷成为 `CLAUDE.md` 的不变量；这个项目老在弯折的规则成为被记录的偏离；值得到处
保留的模式成为对 GENESIS 模板的提议改动。

整件事的核心是 **G7，而它是三个协同的部分外加一张安全网**：

```text
  /genesis:close ──写入──▶ SESSION_LOG.md ──读取──▶ g7-session-resume（下个会话）
        ▲                         ▲
        │ 满足                     │ 兜底
  g7-session-guard          g7-precompact-snapshot
  （Stop：交接出现前阻断）    （PreCompact：窗口先满则留痕迹）
```

写入端（技能）、执行端（Stop 钩子）、读取端（SessionStart 钩子），加上压缩边界
的快照安全网。没有任何一环依赖人的记忆。

---

## 各组件详解

### 六个登记簿

存在每个 GENESIS 项目的 `docs/registry/` 里——纯 markdown，项目的记忆。骨架：
[`templates/registry/`](./plugins/genesis/templates/registry/)。

| 文件 | 回答的问题 | 纪律 |
|------|-----------|------|
| [`FILES.md`](./plugins/genesis/templates/registry/FILES.md) | 每样东西在哪里？ | 每个概念/文件一行；加文件时就加这一行。 |
| [`ISSUES.md`](./plugins/genesis/templates/registry/ISSUES.md) | 什么坏了、被推迟、有局限？ | 顺序 `ISS-NNN`，带严重度标签和调查路径。解决项移动，不删除。 |
| [`DECISIONS.md`](./plugins/genesis/templates/registry/DECISIONS.md) | 为什么这样构建？ | 只增不删：决策、上下文、**被否决的备选**、后果。 |
| [`LANDMINES.md`](./plugins/genesis/templates/registry/LANDMINES.md) | 什么会绊倒下一个会话？ | 反直觉行为、错误假设、顺序陷阱。系统里最有价值的文件。 |
| [`SESSION_LOG.md`](./plugins/genesis/templates/registry/SESSION_LOG.md) | 发生了什么，下一步什么？ | 最新在上。具体：文件路径、做了什么、为什么、下一步。问题按 id 引用。 |
| [`ROADMAP.md`](./plugins/genesis/templates/registry/ROADMAP.md) | 现在哪个阶段，门禁是什么？ | 带验收标准的阶段；恢复协议读取第一个未勾选任务。 |

### 七道门禁

只有全部七道通过，任务才算“完成”。每道由最适合它的机制执行——这套映射就是整个
设计：

| # | 门禁 | 规则 | 由谁执行 |
|---|------|------|----------|
| G1 | 登记 | 每个新文件在 `FILES.md` 有一行 | **钩子** `g1-registration-nudge` + `/genesis:gate-check` |
| G2 | 验证 | 检查命令绿；红灯不继续，绝不禁用测试 | **钩子** `g2-commit-reminder` + `g2-config-guard`；由 `/genesis:gate-check`、`/genesis:close` 运行 |
| G3 | 问题 | 每个 bug/推迟变成 `ISS-NNN`，而非 TODO | **钩子** `g3-todo-nudge` + `/genesis:issue` |
| G4 | 文档同步 | 改 X → 同一提交更新文档 Y（按 CLAUDE.md 的映射） | **技能** `/genesis:gate-check`、`/genesis:docs` |
| G5 | 地雷 | 坑在让你付出代价的那一刻就记录 | **代理** `gate-auditor`（探查）+ `/genesis:landmine` |
| G6 | 决策 | 非显而易见的选择连同被否决方案一起记录 | **代理** `gate-auditor`（探查）+ `/genesis:decision` |
| G7 | 会话 | 工作以交接收尾：改了什么、仓库状态、下一步 | **钩子** `g7-session-guard`（阻断）+ `/genesis:close`（写入） |

三个执行类别：**机械 + 通用** → 钩子（G1、G3、G7 阻断/提醒；G2 的提醒）；**机械
+ 项目相关** → 技能（运行*你的*检查命令、审计*你的*文档同步映射）；**判断题** →
代理，它对 G5/G6 标记*疑似*遗漏，而不是假装 grep 能识别出一个决策。

### 斜杠命令（技能）

十个命令。每个都是 [`plugins/genesis/skills/`](./plugins/genesis/skills/) 下的
一个指令文件；所有交互式命令都用 Claude Code 的问答 UI，且任何时候运行都安全
（先读，只写你确认的内容）。

| 命令 | 做什么 | 何时 | 触及 |
|------|--------|------|------|
| [`/genesis:init`](./plugins/genesis/skills/init/SKILL.md) | 准备协议：采访 → 调查 → 架构 → 分阶段 → 生成。把架构委派给 `genesis-architect`。 | 启动或改造项目 | 写 `CLAUDE.md` + 全部登记簿 |
| [`/genesis:docs`](./plugins/genesis/skills/docs/SKILL.md) | 整理零散文档：清点、分类、吸收登记簿型知识、**从规格中提取决策**、审批后重组、一个可回滚提交。委派给 `doc-curator`。 | 文档凌乱的已有仓库 | 移动文档；播种登记簿 |
| [`/genesis:config`](./plugins/genesis/skills/config/SKILL.md) | 交互式给每道门禁设 `on`/`warn`/`off` 并写 `settings.json`。 | 调节执行强度 | `settings.json` `env` |
| [`/genesis:status`](./plugins/genesis/skills/status/SKILL.md) | 只读一屏看板：阶段、未关闭问题、登记簿大小、上次交接时长、工作树状态。 | “我们到哪了？” | 只读 |
| [`/genesis:gate-check`](./plugins/genesis/skills/gate-check/SKILL.md) | 审计全部七道门禁、报告通过/失败、提议修复。大 diff 委派给 `gate-auditor`。 | 提交前 / 任务结束 | 运行检查命令；读登记簿 |
| [`/genesis:close`](./plugins/genesis/skills/close/SKILL.md) | G7 退出仪式：审计、安顿工作树、把交接写进 `SESSION_LOG`、同步路线图、清理快照。逼近上限时有应急模式。 | 结束会话 | `SESSION_LOG.md`、`ROADMAP.md` |
| [`/genesis:landmine`](./plugins/genesis/skills/landmine/SKILL.md) | 五秒捕获一个坑。 | 刚被一个坑白白耗掉十分钟 | `LANDMINES.md` |
| [`/genesis:decision`](./plugins/genesis/skills/decision/SKILL.md) | 记录一个选择及其被否决方案。 | 在真实备选间做了选择 | `DECISIONS.md` |
| [`/genesis:issue`](./plugins/genesis/skills/issue/SKILL.md) | 立 `ISS-NNN`，带严重度和调查路径；可选 GitHub 镜像。 | bug/推迟不该留在 TODO 里 | `ISSUES.md` |
| [`/genesis:learn`](./plugins/genesis/skills/learn/SKILL.md) | 反馈循环：从登记簿挖教训；项目级的就地应用，系统级的提议改模板。 | 上线一个阶段/版本后 | `CLAUDE.md` / 提议插件 PR |

### 代理

[`plugins/genesis/agents/`](./plugins/genesis/agents/) 里的三个只读子代理。当工作
偏重阅读时，技能就*委派*给其中之一：代理烧*自己的*上下文窗口去读，只回传结论，
从而保住主窗口（doctrine 里的上下文经济原则）。代理从不改文件；你批准后由主线程
执行。

| 代理 | 被谁调用 | 做什么 | 返回 |
|------|----------|--------|------|
| [`genesis-architect`](./plugins/genesis/agents/genesis-architect.md) | `/genesis:init`（第 3 步，非平凡项目） | 把架构设计成依赖图契约：分层、许可的 import、唯一信任边界、纯核心 vs 杂质外壳 | 图 + 编号不变量 + 可直接用的 `DECISIONS.md` 条目 + 首要架构风险 |
| [`gate-auditor`](./plugins/genesis/agents/gate-auditor.md) | `/genesis:gate-check`、`/genesis:close`（10+ 文件的 diff） | 对照全部七道门禁审计工作树；运行检查命令；探查 G5/G6 判断题 | 结构化 `GATE AUDIT` 报告；G2 红灯永远是整体失败 |
| [`doc-curator`](./plugins/genesis/agents/doc-curator.md) | `/genesis:docs`（>5 个文档） | 清点并分类每个文档，对照代码检测缺口与过时，从规格中提取决策 | 可回滚的迁移计划 + 待播种的登记簿条目 + 缺失文档的草稿 |

### 钩子

七个 shell 脚本，在
[`plugins/genesis/hooks/hooks.json`](./plugins/genesis/hooks/hooks.json) 里接到
Claude Code 事件上（配套再加一个）。门禁就是这样自我执行的。**每个钩子失败时
都静默放行**：在 GENESIS 项目之外（没有 `docs/registry/`），或机器上没有
`git`/`python3`，它就静默退出。

| 钩子脚本 | 事件 | 效果 | 开关 |
|----------|------|------|------|
| [`g7-session-resume`](./plugins/genesis/hooks/scripts/g7-session-resume.sh) | SessionStart | 注入上次交接、下一个路线图任务、未关闭问题数和快照作为上下文 | `GENESIS_RESUME` |
| [`g7-session-guard`](./plugins/genesis/hooks/scripts/g7-session-guard.sh) | Stop | **阻断**（exit 2）一个改了代码却没有新 `SESSION_LOG` 记录的回合结束 | `GENESIS_G7`（`on`/`warn`/`off`） |
| [`g7-precompact-snapshot`](./plugins/genesis/hooks/scripts/g7-precompact-snapshot.sh) | PreCompact | 压缩前把工作树状态痕迹写进 `.session-snapshot.md` | `GENESIS_PRECOMPACT` |
| [`g2-commit-reminder`](./plugins/genesis/hooks/scripts/g2-commit-reminder.sh) | PreToolUse · Bash | 在 `git commit` 时注入“运行检查命令”——从不阻断 | `GENESIS_G2` |
| [`g1-registration-nudge`](./plugins/genesis/hooks/scripts/g1-registration-nudge.sh) | PostToolUse · Write | 新的、未跟踪、不在 `FILES.md` 里的文件 → 提醒 | `GENESIS_G1`（`on`/`warn`/`off`） |
| [`g3-todo-nudge`](./plugins/genesis/hooks/scripts/g3-todo-nudge.sh) | PostToolUse · Write\|Edit | 新的 `TODO`/`FIXME`/`HACK`/`XXX` 且无 `ISS-` id → 提醒（只扫新内容） | `GENESIS_G3`（`on`/`warn`/`off`） |
| [`g2-config-guard`](./plugins/genesis/hooks/scripts/g2-config-guard.sh) | PostToolUse · Write\|Edit | 编辑 eslint/vitest/prettier 类质量配置 → 提醒（编译器配置除外） | `GENESIS_G2_CONFIG`（`on`/`warn`/`off`） |

`warn` 保留钩子的提示信息，但绝不阻断或打断（exit 0）；`off` 只让那一个钩子
静默。只有 `g7-session-guard` 会阻断回合；其余都是提醒（信息给 Claude 看，动作
已经发生）。

### 行为层

门禁管*产物*；每份生成的 `CLAUDE.md` 里的 Conduct 段管*产出过程中的行为*——四条
源自 Karpathy 的 LLM 陷阱指南、与门禁打通的规则：**先亮出假设**（塑造了方案的
假设就是 G6 决策）、**简单优先**、**外科手术式改动**（这也让 G4 保持诚实）、
**目标驱动步骤**（先说清验证检查——G2 作为行为）。见
[`templates/CLAUDE.template.md`](./plugins/genesis/templates/CLAUDE.template.md)。

一个任务值得下*多少*功夫——思考强度、代理、测试、评审——是另一个问题，由单独的
插件来回答：[genesis-pace](#配套genesis-pace)。

---

## 配置与控制

每道门禁都有强度旋钮；你调 GENESIS，而不是卸载它。

**交互方式 — [`/genesis:config`](./plugins/genesis/skills/config/SKILL.md)。** 它
读取当前状态（全局与按项目），逐一过每道门禁，替你写文件。不用碰 JSON，也不用
记变量名。

**手动方式 — 环境变量。** **全局**设在 `~/.claude/settings.json` 的 `"env"`，或
**按项目**设在该仓库的 `.claude/settings.json`（在那里*仅对该仓库*覆盖全局值）：

| 变量 | 取值 | 默认 | 控制什么 |
|------|------|------|----------|
| `GENESIS_G7` | `on` / `warn` / `off` | `on` | 会话门禁。`on` 阻断没写 `SESSION_LOG` 的回合；`warn` 只提醒。 |
| `GENESIS_G1` | `on` / `warn` / `off` | `on` | 未登记文件提醒。 |
| `GENESIS_G3` | `on` / `warn` / `off` | `on` | 孤儿 TODO/FIXME 提醒。 |
| `GENESIS_G2_CONFIG` | `on` / `warn` / `off` | `on` | 质量配置卫兵。 |
| `GENESIS_G2` | `on` / `off` | `on` | 提交前的验证提醒。 |
| `GENESIS_PRECOMPACT` | `on` / `off` | `on` | 压缩前快照。 |
| `GENESIS_RESUME` | `on` / `off` | `on` | 会话恢复上下文加载器。 |
| `GENESIS_OFF` | `1` | 未设置 | 总开关——让所有 GENESIS 钩子静默。 |
| `GENESIS_GITHUB` | `on` / `off` | `off` | `/genesis:issue` 可选的 GitHub 问题镜像。不是门禁。仅当 `gh` 已安装并认证、且仓库有 `github.com` 远程时才生效——否则静默地只在本地。 |

Claude Code 在启动时读取它们，所以改完后请开一个新会话让改动生效。

```json
// ~/.claude/settings.json — 把唯一会阻断的门禁全局调成只提醒
{ "env": { "GENESIS_G7": "warn" } }
```

```json
// <仓库>/.claude/settings.json — 只在一个吵闹的仓库里静默两个提醒
{ "env": { "GENESIS_G3": "off", "GENESIS_G2_CONFIG": "off" } }
```

```json
// 不卸载插件就让所有 GENESIS 钩子静默
{ "env": { "GENESIS_OFF": "1" } }
```

把门禁调弱是深思熟虑的选择——而把*原因*记进 `DECISIONS.md` 正是 G6 门禁在发挥
作用。配套的 [genesis-usage](#配套genesis-usage) 有自己的旋钮。

---

## 它影响什么，不影响什么

**它影响**一个项目，只在你运行 `/genesis:init` 之后（或它找到了
`docs/registry/`）。那之后：它添加 `docs/registry/` 和一份 `CLAUDE.md`；钩子在
会话启动时注入恢复上下文、在写入时提醒，而 G7 卫兵在你写下交接之前可以阻断回合
结束；`/genesis:gate-check` 和 `/genesis:close` 运行*你的*检查命令。

**它不影响**别的任何东西。在没有 `docs/registry/` 的项目里，每个钩子都静默
（失败时放行）。它**不做任何网络调用，也没有遥测**——钩子只读取 Claude Code 已
经递给它的 stdin，只写在你的仓库内（外加用量传感器在临时目录里的一个极小的节流
文件）。它**不**替代 Claude Code 的架构——它与你的其他插件、代理和技能共存
（包括 ECC 这类学习系统：GENESIS 持久化到仓库文件，它们持久化到自己的状态，互不
重叠）。它**与技术栈无关**；钩子在有 `git`/`python3` 时工作，没有时保持沉默。**git 和
GitHub 是能力，而非要求：** 没有仓库时，登记簿、恢复和捕获命令照常工作，且不
提及 git——只有依赖提交的门禁会安静下来；只有当你设了 `GENESIS_GITHUB=on` 且
`gh` 已安装并认证时，才会触及 GitHub。它
是纯 markdown 和 shell——[fork 它](#演进-genesis)，改成你自己的。

---

## 配套：genesis-usage

本市场中一个独立、可选的插件——**一个传感器，而非 HUD**。它读取 Claude Code 的
订阅 `rate_limits`（5 小时和 7 天窗口，在 Stop 钩子上），当你接近上限而重置还很
远时，建议或直接触发 `/genesis:close`，让会话以干净的交接收尾，而不是被硬生生
切断。它是 G7 应急收尾的*触发*那一半。可选的状态栏与桌面通知；同样的按项目/全局
env 模型。

```text
/plugin install genesis-usage@godshiba
```

详情见 [plugins/genesis-usage/README.md](./plugins/genesis-usage/README.md)。

---

## 配套：genesis-pace

一个独立、可选的插件：一页工作规则，决定**一个任务值得下多少功夫**。GENESIS
管的是哪些必须记录。Pace 管的是一次交代多少、大任务怎么拆给多个代理、每一部分用
哪个模型和多高的思考强度、哪些要测试、成果由谁来看，以及做到什么程度算完成。
一句话概括：*错不起的地方舍得花，看不出的地方停得下*。

这些规则的依据有两个：Anthropic 的实践指南
[Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)，
以及 642 次真实代理运行的记录；每条规则的出处和被舍弃的内容，见它的
[ANALYSIS.md](./plugins/genesis-pace/ANALYSIS.md)。它不是打折券：
在简短的试验中，一个请求的花费是单用 Claude Code 时的 1.6 到 4.1 倍，
因为成果会有人看、有人评审。它不含任何钩子；在 GENESIS 项目里，门禁优先于它的
规则。

```text
/plugin install genesis-pace@godshiba
```

```text
/genesis-pace:setup
```

详情见 [plugins/genesis-pace/README.zh-CN.md](./plugins/genesis-pace/README.zh-CN.md)。

---

## 仓库地图

```text
genesis/                            市场仓库
├── .claude-plugin/marketplace.json 三个插件：genesis、genesis-usage、genesis-pace
├── README.md · README.zh-CN.md · README.ru.md
├── CHANGELOG.md · EXAMPLES.md · LICENSE
├── tests/run.sh                    钩子测试套件（45 个场景，在 CI 中运行）
└── plugins/
    ├── genesis/
    │   ├── .claude-plugin/plugin.json
    │   ├── MASTER.md               信条 — 每个组件存在的理由
    │   ├── ANALYSIS.md             它提炼自的六项目尸检报告
    │   ├── templates/              CLAUDE.template.md + 六个登记簿骨架
    │   ├── skills/                 init、docs、config、status、gate-check、close、
    │   │                           landmine、decision、issue、learn
    │   ├── agents/                 gate-auditor、genesis-architect、doc-curator
    │   └── hooks/                  hooks.json + 7 个脚本（G7 卫兵/恢复/快照，
    │                               G1/G3 提醒，G2 提交提醒 + 配置卫兵）
    ├── genesis-usage/              配套传感器（+ 状态栏、setup 技能）
    └── genesis-pace/               工作规则（+ setup、brief、deep、shot、
                                    second-round、critic 代理、ANALYSIS.md）
```

先看 [MASTER.md](./plugins/genesis/MASTER.md) 了解*为什么*，看
[EXAMPLES.md](./EXAMPLES.md) 看生成结果，或打开任一
[`skills/*/SKILL.md`](./plugins/genesis/skills/) 读懂某个命令到底做什么。

---

## 演进 GENESIS

这套系统就是为修改而生的——这正是它三层结构的意义（信条 → 模板 → 自动化，在
[MASTER.md](./plugins/genesis/MASTER.md) 中解释）。一个项目老在违反的规则，对*那个
项目*而言是错的（记下偏离）；几个项目都重复的模式，归属于模板。
[`/genesis:learn`](./plugins/genesis/skills/learn/SKILL.md) 就是机制：它把项目经验
变成本地的 `CLAUDE.md` 改动，或一份对着本仓库、可直接用的 PR。纯 markdown 和
shell——fork 它，改成你自己的。

## 报告 Bug

发现问题或有想法？提交一个 issue —— 两个表单都已预填，会询问修复所需的信息：

- [报告 Bug](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
- [请求功能](https://github.com/godshiba/genesis/issues/new?template=feature_request.yml)

请附上你的 Claude Code 版本（`claude --version`）、插件版本，以及你运行的确切
命令。粘贴日志前请先删除其中的密钥。

## 许可证

MIT
