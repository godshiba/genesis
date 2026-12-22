[English](./README.md) | 中文 | [Русский](./README.ru.md)

# GENESIS Usage Sensor

**在用量上限切断会话之前，提醒你收尾。**

显示用量的好工具已经有了。这个是传感器：平时不出声，
直到套餐的 5 小时窗口或 7 天窗口快用完时，才会提醒你，
这时还来得及写交接记录。

```text
GENESIS usage: 5h usage 91% (resets in 1h23m). /genesis:close now writes the
handoff before the cutoff.
```

---

## 安装

下面的命令请逐条执行：

```text
/plugin marketplace add godshiba/genesis
```

```text
/plugin install genesis-usage@godshiba
```

```text
/genesis-usage:setup
```

然后重启 Claude Code。`/genesis-usage:setup 80 75` 可以一次设好两个阈值。

**需要 Pro 或 Max 套餐，以及 Python 3。**
使用 API 密钥时，Claude Code 没有用量数据；
使用套餐时，也要等会话里的第一次回复之后才有。没有数据，传感器就不出声。

---

## 它如何运作

```text
Claude Code ── 用量数据 ──> 状态栏 ── 小文件 ──> 传感器
            （别处拿不到）         （临时目录）  （每个回合结束时）
```

Claude Code 只把用量数据交给状态栏，所以没有状态栏，传感器就无法工作。
setup 会装上一个：

```text
Opus 5.6  ctx 38%  5h 91% (23m)  7d 62% (3d4h)  main
```

如果你有自己的状态栏，setup 会保留它，只在它前面接上取数据的部分。
你看到的和以前一样。

超过阈值后，窗口用量每上升 5 个百分点，传感器提醒一次。
两个窗口分开计算，窗口重置后重新开始。离重置不到两分钟时，它不出声。

---

## 设置

`/genesis-usage:setup` 会替你修改。想手动改，就写进 `~/.claude/settings.json`
的 `env` 块；只对一个项目生效的，写进该项目的 `.claude/settings.json`：

| 变量 | 默认值 | 作用 |
|---|---|---|
| `GENESIS_USAGE_THRESHOLD` | `90` | 5 小时窗口的阈值，百分比 |
| `GENESIS_USAGE_WEEK_THRESHOLD` | `85` | 7 天窗口的阈值 |
| `GENESIS_USAGE_MODE` | `advise` | `advise` 只提醒。`enforce` 在有 `docs/registry/` 的项目里，要求 Claude 先写好交接记录再继续；在别处只提醒。`off` 关闭 |
| `GENESIS_USAGE_MIDTURN` | `off` | 设为 `on` 时，在工具调用之间也会检查，适合耗时很长的回合。Claude 也能看到提醒 |
| `GENESIS_USAGE_NOTIFY` | `off` | 设为 `on` 时，额外发送一条 macOS 通知 |
| `GENESIS_USAGE_GRACE_SECS` | `120` | 离重置不到这么多秒时，不出声 |
| `GENESIS_USAGE_BRIDGE_MAX_AGE` | `900` | 超过这么多秒的旧数据不算数 |
| `GENESIS_OFF` | 未设置 | 设为 `1` 时，关闭这个传感器和 GENESIS 的钩子 |

修改从下一个会话开始生效。

---

## 如果它从来不出声

多半是你还没到阈值。如果不是，按这个顺序检查：

1. 状态栏在吗？没有它，传感器就没有数据。运行 `/genesis-usage:setup`。
2. 是在 1.3.0 版之前安装的吗？那样的话，状态栏还指向旧版本的文件夹，
   更新插件时并不会跟着变。
   传感器每个会话会提示一次；再运行一次 setup 即可。
3. 你用的是 Pro 或 Max 套餐吗？这个会话里 Claude 至少回复过一次吗？
4. `GENESIS_USAGE_MODE` 是不是设成了 `off`，或者 `GENESIS_OFF` 设成了 `1`？

---

## 它会动哪些东西

每个会话在临时目录里的两个小文件，自己数据目录里的一份状态栏副本，
以及 setup 给你看过的、写进 `settings.json` 的那几行。
之后它再读 `settings.json`，只是为了确认状态栏是不是最新的。
没有网络请求，没有遥测。遇到任何错误，它都不出声，也不妨碍你继续工作。

它可以单独使用。配合 [GENESIS](../../README.zh-CN.md)，
它提醒你的时候，就有交接记录可写。

哪里不对？
[提交报告](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)，
并选择 `genesis-usage`。

## 许可证

MIT
