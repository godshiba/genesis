[English](./README.md) | 中文 | [Русский](./README.ru.md)

# GENESIS Usage Sensor — 用量传感器

**一个传感器，而非 HUD。** 在你即将撞上 Claude Code 的用量上限之前它一直
沉默，到点了才提醒你保存进度 — 或者，如果你愿意，由它替你完成。它是 GENESIS
G7 应急收尾的另一半。

好用的用量 HUD 已经有了（claude-hud、cc-usage-monitor）。这不是又一个。它
回答的是另一个问题：不是「我已经用了多少？」，而是「……所以现在就干净地收尾，
趁中断还没把你的工作丢在半截」。

---

## 初来乍到？30 秒版

1. 安装（三行，逐条执行）：

   ```text
   /plugin marketplace add godshiba/genesis
   /plugin install genesis-usage@godshiba
   /genesis-usage:setup
   ```

2. 就这样。从此当你在干活时接近 5 小时或每周上限，Claude 会提醒你运行
   `/genesis:close`，免得丢了进度。本页其余部分都是给想微调的人看的。

**一个诚实的前提：** 用量数据只在 **Claude.ai Pro/Max** 账号（Claude Code
v1.0.80+）上存在，而且只在**会话中 Claude 首次回复之后** — 那时 Claude Code
才开始发送 `rate_limits`。按 API 密钥计费没有用量数据，所以传感器保持沉默 —
这是设计如此，不是 bug。

---

## 它到底做什么

Claude Code 只把订阅用户的 `rate_limits` 对象 — `five_hour` 和 `seven_day` 两个
窗口，各自带 `used_percentage` 和 `resets_at` — 提供给**状态栏**输入；钩子输入
里**没有**它。所以传感器由两部分协作：

1. **状态栏**（确实能收到 `rate_limits`）在每次渲染时把最新数值写入临时目录下的
   一个按会话区分的小文件 — 即*桥接文件*。
2. **Stop 钩子**（在每个回合结束时运行）读取该桥接文件并决定是否开口。

正因如此，状态栏是**必需的**，而非装饰：它是传感器唯一能看到用量的窗口。
`/genesis-usage:setup` 会同时安装两者。随后 Stop 钩子动作如下：

- **advise**（默认）— 显示一行警告（`systemMessage`），然后让回合照常结束。
- **enforce** — 阻断回合（`decision: block`），让 Claude 在结束前运行
  `/genesis:close`。仅在 GENESIS 项目内生效；否则退回 advise。

它**每个会话、每上升一个 5 分用量档位最多触发一次**，而且只在该窗口距离重置
还足够远、真有中断风险时才触发 — 在对的时机轻推一下，而不是每个回合都唠叨。

```
5h usage 91% (resets in 0h23m). Run /genesis:close now - capture mid-task
state in SESSION_LOG before the cutoff.
```

---

## 配置

`/genesis-usage:setup` 是简单路径 — 它会问你想要什么并替你写好。
`/genesis-usage:setup 80` 一步把 5 小时阈值设为 80。

想手动配置，或需要完整列表？每个选项都是环境变量。**全局**写在
`~/.claude/settings.json` 的 `"env"` 块，或**按项目**写在该仓库的
`.claude/settings.json`（在那里覆盖全局值 — 当只有某些仓库需要更紧的阈值时
正合适）：

| 变量 | 默认 | 作用 |
|------|------|------|
| `GENESIS_USAGE_MODE` | `advise` | `advise`（提醒）、`enforce`（阻断以让 Claude 收尾）或 `off`。 |
| `GENESIS_USAGE_THRESHOLD` | `90` | 触发的 5 小时用量百分比。设 `80` 可更早触发。 |
| `GENESIS_USAGE_WEEK_THRESHOLD` | `85` | 触发的每周用量百分比。 |
| `GENESIS_USAGE_MIDTURN` | `off` | `on` 启用[回合中途监测](#回合中途监测抓住单个大回合) — 在工具调用*之间*抓住越限，而不仅是回合结束时。 |
| `GENESIS_USAGE_GRACE_SECS` | `120` | 若窗口在这么多秒内重置则保持沉默（反正它马上要刷新）。 |
| `GENESIS_USAGE_BRIDGE_MAX_AGE` | `900` | 若状态栏桥接文件超过这么多秒则忽略（数据过期）。 |
| `GENESIS_USAGE_NOTIFY` | `off` | `on` 在传感器触发时额外发送 macOS 桌面通知。 |
| `GENESIS_OFF` | 未设置 | `1` 完全关闭本插件及所有 GENESIS 钩子。 |

示例 — 在 80% 触发、回合中途监测，并且即使我在别的应用里也要提醒我：

```json
{
  "env": {
    "GENESIS_USAGE_THRESHOLD": "80",
    "GENESIS_USAGE_MIDTURN": "on",
    "GENESIS_USAGE_NOTIFY": "on"
  }
}
```

回合结束传感器每个回合都会重读环境变量，所以阈值/模式/通知的改动在下一个回合即
生效 — 无需重启。两个例外需要重启：安装状态栏（见下），以及切换
`GENESIS_USAGE_MIDTURN`（它会注册一个钩子）。

---

## 回合中途监测（抓住单个大回合）

默认传感器在**每个回合结束时**检查用量（Stop 钩子）。几乎总是对的时机 —— 但
一个使用大量工具的大回合可能在*进行途中*就越过上限，回合还没结束。回合中途
监测填补了这个空隙。

用 `GENESIS_USAGE_MIDTURN=on` 开启（默认 off）。它新增一个 **PostToolUse** 钩子，
在每次工具调用后运行，读取同一份用量数字（状态栏实时保持其新鲜），所以越限会在
工具调用*之间*被抓住。它遵循你的 `GENESIS_USAGE_MODE`：

- **advise** —— 显示 `systemMessage` 警告并给 Claude 一条 `additionalContext`
  提示，所以回合中途你和 Claude 都能看到。
- **enforce**（在 GENESIS 项目内）—— 做两件事：**自己写一份机械快照**到
  `docs/registry/.session-snapshot.md`（即使别的什么都没运行，状态也已捕获 ——
  恢复加载器会在下次会话中呈现它），**并**返回 `decision: block`，让 Claude 在
  下一个工具之前运行 `/genesis:close`。

两个诚实的局限：钩子**不能自己运行 `/genesis:close`** —— 它只能引导 Claude
（快照是背后的可靠保障）；而且它只在**工具调用**后触发，所以一个超大的纯文本
回复仍然只在回合结束时被抓住。它复用相同的阈值，以及与回合结束传感器共享的
「每 5 分档位一次」节流，所以一个档位只触发一次 —— 要么回合中途，要么回合
结束，不会两次。**切换它需要重启 Claude Code。**

---

## 桌面通知

设置 `GENESIS_USAGE_NOTIFY=on`，传感器触发时你还会收到一条原生 macOS 通知 —
这样即使 Claude Code 被浏览器或编辑器挡住，你也能得知接近上限。它使用
`osascript`；在没有它的系统上，通知被静默跳过，终端里的提醒照常出现。

这是「万一我走开了」的轻量答案 — 不需要任何状态栏应用。

---

## 状态栏（必需的数据源）

状态栏身兼两职：既是你看到的读数，也是传感器**唯一的 `rate_limits` 来源**
（它写入 Stop 钩子要读的桥接文件）。请通过 `/genesis-usage:setup` 安装它，
否则传感器无法触发。

读数是精简的一行 — `<model>  ctx 38%  5h 91% (23m)  7d 62% (3d4h)  <branch>` — 用量
按绿/黄/红着色，每个数字后还有一个暗色倒计时，显示该窗口何时刷新。第一项是你
正在运行的模型，最后一项是你当前的 git 分支。

同时只能有一个状态栏处于活动状态，所以 setup 不会未经询问就覆盖已有的。如果你
已经在用别的状态栏（例如完整 HUD）且不想替换，传感器就拿不到数据 — 这是依赖
状态栏数据源唯一真实的局限。其余刻意保持极简：不解析工具/代理/待办，没有框框。

---

## 排查

- **我什么都没看到。** 多半是正常的。按顺序检查：**装了 genesis-usage 状态栏
  吗？**（它是传感器唯一的数据源 — 运行 `/genesis-usage:setup` 并接受状态栏）。
  你是 Pro/Max（而非 API 密钥）吗？本会话 Claude 至少回复过一次吗？你真的超过
  阈值了吗？`GENESIS_USAGE_MODE` 是不是设成了 `off`，或者设了 `GENESIS_OFF=1`？
- **提醒了一次就没声了。** 这是设计 — 每个会话每上升一个 5 分档位触发一次，
  所以它会在下一个档位（如 90 → 95）再次开口，而不是每个回合。
- **就在限额重置前才提醒。** 调高 `GENESIS_USAGE_GRACE_SECS`，让它在重置已
  临近时保持沉默。
- **enforce 模式没有阻断。** enforce 只在 GENESIS 项目内（有 `docs/registry/`）
  阻断；否则改为建议。

---

## 失败即放行与隐私

没有 `python3`、没有来自状态栏的桥接文件（API 密钥用户，或未安装状态栏）或任何
解析错误时都保持沉默 — 在 `advise` 模式下从不阻断回合，在 GENESIS 项目之外也
从不阻断。它只读取 Claude Code 已经递给它的内容（钩子 stdin + 状态栏输入），
不发任何网络请求，只在临时目录写两个小文件：按会话的节流文件，以及按会话的
`rate_limits` 桥接文件。

---

## 与 GENESIS 的关系

[`genesis`](../genesis) 插件的 `/genesis:close` 有一个应急模式，会在中断前
记录半截任务的状态。这个传感器就是在对的时机提醒你（或 Claude）去运行它。
单独用也有用；一起用更好。

## 报告 Bug

发现传感器的问题？[提交 Bug
报告](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
（选择 `genesis-usage`），或查看 [CONTRIBUTING.md](../../CONTRIBUTING.md)。

## 许可证

MIT
