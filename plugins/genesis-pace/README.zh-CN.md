[English](./README.md) | 中文 | [Русский](./README.ru.md)

# GENESIS Pace

**错不起的地方舍得花，看不出的地方停得下。**

给 Claude Code 的一页工作规则，外加规则要用到的几个小工具。它们决定一个任务
值得下多少功夫：一次交代多少、想得多深、怎么分给多个代理、哪些要测试、
成果由谁来看，以及做到什么程度算完成。

这些规则的依据有两个：Anthropic 的实践指南
[Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)，
以及 642 次真实代理运行的记录。每条规则从哪来、测量了什么、舍弃了什么，都写在
[ANALYSIS.md](./ANALYSIS.md) 里。

**代价：** 每个会话约占 3,000 token 的上下文，凡是要给人看的东西还会多做一些
工作。在四次简短的试验中，同一个请求的花费是单用 Claude Code 时的 1.6 到
4.1 倍。[换来了什么](#有什么变化)。

---

## 初来乍到？30 秒版

1. 安装。请逐条执行：

   ```text
   /plugin marketplace add godshiba/genesis
   ```

   ```text
   /plugin install genesis-pace@godshiba
   ```

   ```text
   /genesis-pace:setup
   ```

   如果提示找不到最后这条命令，先运行 `/reload-plugins`，或者开一个新会话。

2. setup 只问一个问题：用于所有项目，还是只用于当前项目。然后写入一个文件，
   写入前 Claude Code 会请你批准。
3. 开一个新会话，照常干活。没有什么需要记。

改主意了？先运行 `/genesis-pace:setup remove`，再卸载插件；也可以自己删掉那个
文件。

---

## 有什么变化

同样的请求，单用 Claude Code 跑一次，加上 Pace 再跑一次：

| 你的请求 | 单用 Claude Code | 加上 Pace |
|---|---|---|
| 「鼠标悬停时卡片会跳，把旁边的卡片挤开，修一下」 | 改两行，修好了。从头到尾没打开过页面 | 改两行，修好了，修改前后都在桌面和手机宽度下实际悬停看过。另外发现手机上还有一处问题，只报告，没有动 |
| 「把这个页面做得更好，做到完美」，页面属于一家出借灯笼的小店 | 一幅贴合小店气质的夜景；原本点了没反应的按钮现在有了去处 | 一个创意贯穿整个页面：你借走的那盏灯笼陪你一路往下。一个没参与过的评审代理找出三处毛病，修好，到此为止 |
| 一个分三部分、交给代理做的任务：翻译、退款计算、标题的入场动画 | 三部分都做得不错。没有指定模型和思考强度，退款计算没有测试 | 每个代理都指定了模型和思考强度，退款计算有 33 个测试，最后由一个评审代理把关，发现有条报错信息没告诉用户该怎么办 |

![一家示例小店的首页，改进了两次：一次单用 Claude Code，一次加上 Pace](./assets/same-request.png)

*对应表格第二行：同一句话，各跑一次。单用 Claude Code 花了 100 秒、$0.55，
加上 Pace 花了 404 秒、$1.99。*

**它不是打折券。** 多花的钱，买的是有人认真看过。Pace 想省的是另一头：
一跑三个小时的代理、第十轮打磨、每改一处就跑一遍的全套测试。简短的试验证明不了
这一点，所以这里不给数字。全部试验，包括没有变好的地方，都在
[ANALYSIS.md](./ANALYSIS.md#4-trials) 里。

---

## 大任务怎么拆

一跑几个小时的代理，很少是卡住了。在这些规则所依据的运行记录里，
它们是一次被塞了好几个任务。所以功夫要花在拆分上，而且要在启动任何
代理之前。拆分方案会先给你过目：

```text
                ┌─ 2a  other screens    Opus · medium ─┐
1  the base ────┼─ 2b  payment          Opus · high   ─┼──── 3  join, run every
   Opus · high  └─ 2c  export 40 icons  Sonnet · low  ─┘        check once, look
   goes alone      side by side, own files each                 at the whole
```

- **一个代理，一个成果**，能单独打开、运行或阅读。标题里非得写「和」或者
  「第 6 到 13 步」的，其实是好几个任务；要改动的文件超过 15 个左右的，也是。
- **地基先行，单独做**：数据结构、共用样式、一个做完的样例。其余一切都建在它
  上面。
- **任务说明要写代理无从知道的事**：目标、归它管的文件、已经定下的决策、成果
  怎么评判、需要交回什么。
- **任务大小是用来规划的，不是上限。** 正在干活的代理绝不会被中途掐断。如果
  任务比预想的大，它会做完手头这部分，把剩下的交回来。

### 用哪个模型，多高的思考强度

| 这部分工作 | 模型 | 思考强度（effort） |
|---|---|---|
| 机械性的，出错一眼就能看出来：查找、重命名、导出、在多处做同一个明确的修改 | Sonnet | low |
| 说明很清楚的：一个功能、沿用现有风格的页面、一段文字、普通的 bug | Opus | medium |
| 全新的、困难的，或者出错代价高的：架构、从零设计的动效、钱、登录、数据 | Opus | high |
| 做无法撤销的事之前，最后一次检查 | Opus | xhigh |

Claude 可以自行为代理选择模型，但只有在你或你的指令写明时，才会设定思考强度。
所以规则里把它写明了。

Claude 没法靠输入 `/effort` 来改自己的思考强度，但技能可以：
`/genesis-pace:deep` 的文件头里写着 `effort: high`，会把强度调到 high，
直到本回合结束；在当前的模型上，提示词缓存不会因此失效。Claude 在拆分大任务，
或者要动钱、登录、数据之前会调用它，而且只在 low 或 medium 时调用：如果会话本来就是
`xhigh` 或 `max`，用它反而是降级。

---

## 里面有什么

| 组件 | 做什么 | 何时 |
|---|---|---|
| [`rules/genesis-pace.md`](./rules/genesis-pace.md) | 那一页规则。读一读，五分钟就够 | 安装后，每个会话 |
| [`/genesis-pace:setup`](./skills/setup/SKILL.md) | 安装、更新或移除那一页，并列出你的指令中与它相反的内容 | 一次，以及更新之后 |
| [`/genesis-pace:brief`](./skills/brief/SKILL.md) | 把一句话扩展成完整的请求，或者把大任务拆成给各个代理的任务说明。附[九个示例](./skills/brief/examples.md)，有前后对照 | 大请求只写了一句话时 |
| [`/genesis-pace:deep`](./skills/deep/SKILL.md) | 把 Claude 的思考强度调到 high，直到本回合结束 | 困难或出错代价高的工作 |
| [`/genesis-pace:shot`](./skills/shot/SKILL.md) | 在桌面和手机宽度下给页面截图，录下悬停、点击或滚动的过程，列出哪些元素动了 | 视觉改动前后 |
| [`critic`](./agents/critic.md)（代理） | 用全新的眼光审视做完的东西。只读，只跑一次，不打分 | 第一个完整版本出来时 |
| [`/genesis-pace:second-round`](./skills/second-round/SKILL.md) | 按工作类型分的检查清单：页面、动画、帖子、README，以及任何无法撤销的事 | critic 会用；你也可以用 |

规则要求时，Claude 会自己调用它们。其中的命令，你也可以手动输入。

---

## 配合 GENESIS，或单独使用

它们回答的是不同的问题。**GENESIS** 保存项目知道的一切，并守住「哪些必须记录」
这条线。**Pace** 决定一个任务值得下多少功夫。
**[genesis-usage](../genesis-usage/README.zh-CN.md)** 在用量上限切断会话之前发出
提醒。三者各自安装，谁也不依赖谁。

在 GENESIS 项目里，它的门禁优先于这些规则：那一页规则开头第一件事说的就是这个。

---

## 需要知道的事

- **这些是指令，不是强制执行。** 没有钩子，没有网络调用，也没有遥测。Claude
  仍然可能漏掉某条规则；指出来，它通常会改正。
- **`shot` 需要 Node 22+ 和 Chrome**，而且只在 macOS 上试过。如果找不到 Chrome，
  请设置 `CHROME_PATH`。
- **为 Opus 5.6 编写**，在 Claude Code 2.1.355 中试用过。如果你的套餐里 Opus
  额度紧张，先把表格中 medium 那一行改成 Sonnet。
- **文件归你。** 可以删短，可以改表格，不合适的就去掉。setup 不会不问一声就覆盖
  你的修改。项目自己的 `CLAUDE.md` 优先于它。

有问题，或者缺了什么？
[提交一个 issue](https://github.com/godshiba/genesis/issues/new/choose)。

## 许可证

MIT
