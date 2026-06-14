[English](./README.md) | 中文 | [Русский](./README.ru.md)

[![CI](https://github.com/godshiba/genesis/actions/workflows/ci.yml/badge.svg)](https://github.com/godshiba/genesis/actions/workflows/ci.yml)

# GENESIS

Claude Code 的项目操作系统。唯一信条：**未登记的事物不存在。**

- **永久的项目记忆** — 六个登记簿保存对话记忆会丢失的一切：决策、地雷、问题、会话、文件、路线图
- **七道动真格的门禁** — 钩子会拦住没写交接记录就想收工的会话，违规当场提醒，而不是事后追悔
- **零冷启动** — 下一个会话自动加载上次的交接记录，从你停下的地方继续

提炼自六个真实上线的项目 — 完整的证据记录见
[ANALYSIS.md](./plugins/genesis/ANALYSIS.md)。真实生成结果见
[EXAMPLES.md](./EXAMPLES.md)。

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

### 2 — 初始化项目

在任意项目中（新项目或已有仓库）：

```text
/genesis:init
```

它会就**项目本身**采访你 — 一句话目的、硬性约束、成功标准、至少三条
"不做什么"，以及项目是要测试还是靠 typecheck/lint。它**不会**让你挑选门禁：
没有设置窗口，七道门禁全部默认开启。在已有仓库里，它读取 manifest 和 git
历史，而不是发问。输出是一份量身定制的 `CLAUDE.md` 加上 `docs/registry/`。
设置到此为止 — 门禁从这一刻起开始执行，下一个会话会自动从上次交接处续接。

### 3 — 调节或关闭门禁（可选）

每道门禁默认开启。没有开关界面 — 你通过在 `settings.json` 里设置环境变量来
调弱或关闭某道门禁，可全局或按项目。旋钮和可直接复制的示例见
[配置](#配置)。

## 它解决什么问题

每个 Claude Code 会话都从失忆开始。那个知道你为什么选 SQLite、知道哪个 API
的文档在撒谎、知道下一步是什么的模型 — 会话一结束就消失了。多会话项目因此
反复缴税：重读代码树、重新推导决策、重新踩同样的地雷。而没有前期准备就开工
的项目还要缴第二种税：关于范围、架构和"完成"标准的未经检验的假设。

GENESIS 同时消除这两种税。项目知识存放在比任何会话都长寿的文件里，门禁以
机械方式定义"完成"，钩子强制执行关键规则 — 纪律不再依赖任何人的记忆，
包括 Claude 的。

## 工作原理

### 1. 写代码之前先准备 — `/genesis:init`

新项目：它会采访你 — 一句话目的、硬性约束、成功标准，以及（强制的）至少三条
明确的"不做什么"，因为显式的范围排除清单是成本最低的防漂移手段。然后它调查
风险最大的未知项，把架构设计成依赖契约（哪些 import 被允许，其余一律禁止），
并把构建划分为带验收门禁的阶段。

已有仓库：它读取而不是提问 — 从 manifest 读技术栈、从脚本读命令、从 git
读历史 — 在现有基础上改造。它绝不会未经批准覆盖已有的 CLAUDE.md。如果仓库里
已经堆了一摊零散的文档，`/genesis:docs` 会来收拾：逐一清点并分类每个文档，
把决策记录和踩坑笔记吸收进登记簿，把文件移动、合并成清晰的结构，对照代码
标记过时的内容，并依据代码补写缺失的文档 — 一切先以迁移计划的形式呈给你
审批，通过后以一个可回滚的提交执行。

输出：一份量身定制的 `CLAUDE.md`（150 行以内），含项目不变量、行为准则、
门禁，以及项目的永久记忆：

### 2. 登记簿 — `docs/registry/`

| 文件 | 回答的问题 |
|------|-----------|
| `FILES.md` | 每样东西在哪里？ |
| `ISSUES.md` | 什么坏了、被推迟了、有局限？（`ISS-NNN`） |
| `DECISIONS.md` | 为什么这样构建？（只增不删，含被否决的备选方案） |
| `LANDMINES.md` | 什么会绊倒下一个会话？ |
| `SESSION_LOG.md` | 发生了什么？下一步具体做什么？ |
| `ROADMAP.md` | 现在处于哪个阶段？该阶段的门禁是什么？ |

对话记忆随会话死亡，登记簿不会。

### 3. 日常循环

记录只要五秒钟，所以你真的会去记：

| 命令 | 时机 |
|------|------|
| `/genesis:landmine` | 刚刚被一个坑白白耗掉十分钟 |
| `/genesis:decision` | 你在真实的备选方案之间做了选择 |
| `/genesis:issue` | 一个 bug 或推迟项不该活在 TODO 注释里 |
| `/genesis:status` | 任何时候 — 一屏看清现状：阶段、问题、上次交接 |
| `/genesis:gate-check` | 提交前 — 审计全部七道门禁 |
| `/genesis:close` | 结束会话 — 写交接记录 |
| `/genesis:learn` | 上线后 — 把经验沉淀回系统 |

### 4. 七道门禁

只有全部通过，任务才算完成：

1. **登记** — 每个新文件在 `FILES.md` 有一行记录
2. **验证** — 项目检查命令必须是绿的；红灯绝不继续
3. **问题** — 问题变成 `ISS-NNN` 条目，而不是 TODO 注释
4. **文档同步** — 改了 X 就要在同一次提交里更新文档 Y
5. **地雷** — 坑在让你付出代价的那一刻就被记录
6. **决策** — 非显而易见的选择连同被否决的方案一起记录
7. **会话** — 工作以交接记录收尾：改了什么、仓库状态、下一步

每道门禁都获得其性质所允许的最强执行方式。钩子负责机械可查的部分：G7 会
**阻止**一个改了代码却没碰会话日志的回合结束；G1 和 G3 在出现未登记文件或
孤儿 TODO 时即时提醒；G2 的义务在每次 git commit 前被注入，且编辑测试或
lint 配置时会触发配置卫兵（修代码胜过放水门禁）。项目相关的检查（运行你的
检查命令、审计文档同步映射）由 `gate-check` 和 `close` 负责。判断类的
（G5、G6）由 `gate-auditor` 代理主动探查，标记"疑似遗漏"而不是假装 grep
能检测出一个决策。

生成的项目还带有四条**行为准则**（源自 Karpathy 的 LLM 编码陷阱指南）：
先亮出假设、简单优先、外科手术式改动、目标驱动步骤 — 与门禁打通，
而不是贴标语。

### 5. 无缝续接 — 闭环

`/genesis:close` 写下交接；**会话恢复钩子在下一个会话启动时自动读回** —
上次交接、下一个路线图任务、未关闭的问题，在你打第一个字之前就已注入。
实际效果见 [EXAMPLES.md](./EXAMPLES.md)。

### 6. 挺过两种中断

会话有两种结束方式，闭环都覆盖：

- **上下文窗口被填满**，Claude Code 把对话压缩成有损摘要。压缩前钩子会先
  触发，把工作树状态写入 `docs/registry/.session-snapshot.md`；下一个会话由
  恢复钩子呈现，一旦有了正式交接，`/genesis:close` 便将其清除。完全自动 —
  你什么都不用做。
- **撞上用量上限（5 小时或每周）**，Claude Code 会突然停止。基础的 genesis
  插件不读取该指标，所以你就是传感器：当 `/usage` 显示接近上限时，运行
  **`/genesis:close`** — 它的应急模式会准确记录半截工作停在哪里并停止，让
  下一个会话（在限额重置后）从交接处继续。想要自动？配套的 **genesis-usage**
  插件会读取用量指标，替你预警（或自动收尾）— 见下文。

## 配置

GENESIS 默认带着全部牙齿 — 但每道门禁都有强度旋钮，让你调它而不是卸载整个
插件。通过环境变量设置：**全局**写在 `~/.claude/settings.json` 的 `"env"`
块，或**按项目**写在该仓库的 `.claude/settings.json`（在那里会覆盖全局值）。

| 变量 | 取值 | 默认 | 控制什么 |
|------|------|------|----------|
| `GENESIS_G7` | `on` / `warn` / `off` | `on` | 会话门禁。`on` 会阻断改了代码却没写 `SESSION_LOG` 的回合；`warn` 只提醒不阻断。 |
| `GENESIS_G1` | `on` / `warn` / `off` | `on` | 未登记文件提醒。 |
| `GENESIS_G3` | `on` / `warn` / `off` | `on` | 孤儿 TODO/FIXME 提醒。 |
| `GENESIS_G2_CONFIG` | `on` / `warn` / `off` | `on` | 质量配置卫兵（编辑 eslint/vitest 等）。 |
| `GENESIS_G2` | `on` / `off` | `on` | 提交前的验证提醒。 |
| `GENESIS_PRECOMPACT` | `on` / `off` | `on` | 压缩前快照。 |
| `GENESIS_RESUME` | `on` / `off` | `on` | 会话恢复上下文加载器。 |
| `GENESIS_OFF` | `1` | 未设置 | 总开关 — 让所有 GENESIS 钩子静默。 |

`warn` 保留同样的提示信息，但绝不阻断或打断（退出码 0）。默认完整保留全部
教义；把某道门禁调弱是一个深思熟虑的选择 — 而把原因记进 `DECISIONS.md`
正是 G6 门禁在发挥作用。配套插件 **genesis-usage** 有自己的旋钮（阈值、
模式、通知）。

### 示例

每个代码块都放进某个 `settings.json` 的 `"env"` 键下。**全局**文件是
`~/.claude/settings.json`；**按项目**文件是 `<仓库>/.claude/settings.json`，
其值在该仓库内优先。Claude Code 在启动时读取它们，所以改完后请开一个新会话
让改动生效。

把唯一会阻断的门禁（G7）调成只提醒、不阻断，全局生效：

```json
{
  "env": {
    "GENESIS_G7": "warn"
  }
}
```

只在某个吵闹的仓库里静默孤儿 TODO 和配置卫兵提醒，其他地方保持全局默认 —
写在该仓库的 `.claude/settings.json`：

```json
{
  "env": {
    "GENESIS_G3": "off",
    "GENESIS_G2_CONFIG": "off"
  }
}
```

不卸载插件就让所有 GENESIS 钩子静默 — 总开关：

```json
{
  "env": {
    "GENESIS_OFF": "1"
  }
}
```

## 适合谁

**Claude Code 新手：** 安装、运行 `/genesis:init`、回答问题。你会得到一个
能自我解释的项目，可以在功能写到一半时合上电脑而什么都不丢。
[MASTER.md](./plugins/genesis/MASTER.md) 同时是一门关于这些实践为何存在的
速成课。

**专业用户：** 价值在于机械化执行和零漂移 — 门禁是钩子而不是口号、
依赖图即契约的架构产出、多代理协作的明确委派准则，以及把项目经验转化为
模板改进的反馈循环。全部是纯 markdown 和 shell — fork 它，改成你自己的。

## 兼容性

GENESIS 是 Claude Code 现有架构之上的外壳，不替代其中任何部分。所有钩子
失败时静默放行：在没有 `docs/registry/` 的项目里，GENESIS 完全沉默。它与
你的其他插件、代理和技能共存（包括 ECC 这类学习系统 — GENESIS 持久化到
仓库文件，它们持久化到自己的状态，互不重叠）。钩子在有 `git` 和 `python3`
时工作，没有时保持沉默。设计上与技术栈无关。

## 包含什么

```text
plugins/genesis/
├── MASTER.md            信条 — 每个组件存在的理由
├── ANALYSIS.md          GENESIS 提炼自的六项目尸检报告
├── templates/           CLAUDE.template.md + 六个登记簿骨架
├── skills/              init, docs, status, gate-check, close, landmine,
│                        decision, issue, learn
├── agents/              gate-auditor, genesis-architect, doc-curator
└── hooks/               G7 会话卫兵（阻断）+ 会话恢复加载器 + 压缩前快照,
                         G1/G3 提醒, G2 提交提醒 + 配置卫兵
plugins/genesis-usage/   配套插件（见下文）
tests/run.sh             钩子测试套件（45 个场景，在 CI 中运行）
EXAMPLES.md              端到端的真实生成输出
CHANGELOG.md             版本历史
```

## 配套：genesis-usage

本市场中一个独立、可选的插件 — **一个传感器，而非 HUD**。它读取 Claude Code
在 stdin 上提供的订阅用户 `rate_limits`（5 小时和每周两个窗口），当你接近
上限而重置还很远时，建议 — 或直接触发 — `/genesis:close`，让会话以干净的
交接收尾，而不是被硬生生切断。它是 G7 应急收尾的另一半。单独安装：

```text
/plugin install genesis-usage@godshiba
```

详情见 [plugins/genesis-usage/README.md](./plugins/genesis-usage/README.md)。

## 许可证

MIT
