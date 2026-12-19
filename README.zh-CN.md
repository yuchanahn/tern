[English](README.md) | [한국어](README.ko.md) | 简体中文 | [日本語](README.ja.md) | [Español](README.es.md) | [Português](README.pt-BR.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Русский](README.ru.md)

# Tern：为 LLM 和 AI 编程智能体设计的编程语言

**Tern 是一门专为大语言模型（LLM）和 AI 编程智能体编写而设计的编程语言，而不是给人写的。** 它本质上是通过 C 编译为原生代码的 Python 3，外加少量能节省 token 的简写形式。编译器本身用 Tern 编写，并且可以自举：只需 gcc 就能从 C 种子构建出来，并能逐字节地重新生成自身。

它背后的问题是：如果代码从来不会被人阅读，那么哪种语言能让模型最快、最省（输出 token 最少）且一次就写对正确的程序？Tern 的每个版本（v0 到 v5）都只根据评测运行的实测结果进行修改，所有评测运行都保存在本仓库中。

- **节省 token：** 在 11 次评测运行中有 9 次，Tern 解答比同一模型写的 Python 解答短 2% 到 23%（见“结果”一节）。
- **兼容 Python：** 评测者编写的 105 个 Python 解答中，有 104 个无需修改即可作为 Tern 运行。
- **原生且快速：** 编译为 C，运行时使用 Boehm GC 并以 GMP 实现大整数；没有递归深度限制，也没有整数位数限制。
- **自举编译器：** `compiler/ternc.tn` 能把自身编译为 C 并达到不动点（stage 2 == stage 3）。
- **规范小到可以放进提示词：** 完整的 v5 语言参考（`v5/SPEC.md`）约 1,800 个 token。

## 快速上手
需要 gcc、libgc-dev、libgmp-dev 和 libpcre2-dev（Debian/Ubuntu：`apt install gcc libgc-dev libgmp-dev libpcre2-dev`）。
```
git clone https://github.com/yuchanahn/tern && cd tern
sh compiler/build.sh             # builds the compiler from its C seed (about 20 s)
sh v5/tern prog.tn < input.txt   # compile (cached) and run
```
一个用 Tern 写的词频统计程序（50 个 token；用地道的 Python 写同样的程序需要 66 个）：
```
words = IN.lower().findall(r'[a-z]+')
for w, c in words.tally.items().sort(key=p => (-p[1], p[0])): print(w, c)
```
`IN` 表示全部标准输入，`x.f` 是无需括号的点调用，`tally` 用于计数，`p => ...` 是 lambda。普通的 Python 代码也能原样运行。要让模型学会 Tern，把 `v5/SPEC.md` 放进它的上下文即可。

## 结果
由同一个强模型分别用 Tern 和 Python 为预留的问题集编写解答。token 使用旧版 Claude BPE 分词器统计，并去除了注释和空行。“盈亏平衡点”指一个上下文中需要容纳多少道题，更短的解答所节省的 token 才能抵消规范本身占用的 token。原始数据：`eval/<run>/metrics.md`、`metrics.json`、`FEEDBACK.md`。

| 运行 | 题数 | 一次通过（Tern / Python） | token 数 Tern / Python | 比值 | 规范 token 数 | 盈亏平衡点 |
|---|---|---|---|---|---|---|
| v0-run1 (bench) | 25 | 25 / 25 | 3,747 / 4,321 | 0.87 | 2,303 | 100 |
| v1-run1 (bench) | 25 | 24 / 25 | 3,359 / 4,160 | 0.81 | 1,490 | 47 |
| v1-run1 (bench2) | 15 | 14 / 14 | 2,595 / 2,953 | 0.88 | 1,490 | 62 |
| v2-run1-b2 | 15 | 15 / 15 | 2,631 / 2,961 | 0.89 | 1,520 | 69 |
| v2-run1-b3 | 10 | 10 / 10 | 4,933 / 4,916 | 1.00 | 1,520 | 不适用 |
| v3-run1-b3 | 10 | 10 / 10 | 4,141 / 4,759 | 0.87 | 1,807 | 29 |
| v3-run1-b4 | 10 | 9 / 9 | 5,708 / 6,893 | 0.83 | 1,807 | 15 |
| v4-run1-b4 | 10 | 9 / 9 | 5,614 / 6,572 | 0.85 | 1,692 | 18 |
| v4-run1-b5 | 10 | 10 / 10 | 8,917 / 11,561 | 0.77 | 1,692 | 6 |
| v5-run1-b4 | 10 | 9 / 9 | 6,791 / 6,572 | 1.03 | 1,781 | 不适用 |
| v5-run1-b5 | 10 | 10 / 10 | 11,378 / 11,561 | 0.98 | 1,781 | 97 |

目前的结论：
- 每次运行中两种语言的一次通过率都相同。在只用一个强模型、且两种语言语义都与 Python 相当的情况下，这些问题集没能区分出两者（`CHANGES.md` 讨论了如何测出真正的准确率差异）。
- 在 11 次运行中有 9 次 Tern 更短，最多短 23%。v5 更向普通 Python 靠拢（加入类、dataclass、`Fraction`，字符串插值只保留 f-string），而且 v5 的评测者大多直接写 Python，所以 v5 解答与 Python 解答长度相当。
- v4 背后的研究（`research/`）发现，在真实的 BPE 分词器下，表层语法已经接近 token 数量的下限：1 个空格缩进、更短的关键字和隐式 `it` lambda 各自节省都不到 1%。真正起作用的是一次通过率、规范大小和库的覆盖面。

## 常见问题
**为什么不直接用 Python？** Tern 基本上就是 Python，这是有意为之：模型写的是它本来就“用来思考”的代码。Tern 在模型有把握的地方加入能节省 token 的简写，去掉会绊倒模型的 Python 限制（递归深度限制、整数转字符串的位数限制），并编译为原生代码。

**Tern 是给人用的吗？** 不是。它针对的是 LLM 编写它的速度、成本和正确率。欢迎人来阅读，但可读性不是目标。

**它有多快？** 在 v5 的 bench5 运行中，编译后的 Tern 在 10 道题中有 9 道比 CPython 快。总耗时（1.98 s 对 1.64 s，取每道题最慢的测试）主要受其中一道题影响，这道题的两份解答用了不同的算法。参见 `eval/v5-run1-b5/FEEDBACK.md` 和 `CHANGES.md`。

**与 Python 相比缺少什么？** `with`、`async`、`match`、`*args`/`**kw` 参数、`decimal`，以及迭代器对象（`__next__`、`iter()`）。生成器会立即求值并返回一个列表。

**如何把 Tern 交给模型？** 把 `v5/SPEC.md` 粘贴到提示词或系统提示词中，然后让它用 Tern 编写。`EVAL_PROTOCOL.md` 详细说明了评测运行的具体做法。

**我可以在自己的实验中使用它吗？** 可以，遵循 MIT 许可证。如果你发表结果，引用信息见 `CITATION.cff`。

## 仓库结构
- `vN/SPEC.md` — 版本 N 的语言参考（自成一体；模型就是从它学习 Tern 的）。最新版：`v5/`
- `v2/tern` … `v5/tern` — 运行器（v2–v4 使用 `TERN_COMPAT=4` 运行，即旧的字符串插值规则）（原生编译器位于 `compiler/`）；`v0/`、`v1/` `tern.py` — 旧的 Python 解释器，作为参考保留
- `CHANGES.md` — 各版本之间改了什么以及为什么改
- `bench/problems/<key>/` — v0 问题集：25 道题（简单 01–08，中等 09–16，困难 17–25），`problem.md` + `tests/`
- `bench2/problems/<key>/` — 预留问题集：15 道更难的题
- `bench3/problems/<key>/` — 预留问题集：10 道语言本身就构成风险的题（转义、花括号、不用异常的解析、日期、溢出回绕运算、大量格式化输出）
- `bench4/problems/<key>/` — 预留问题集：10 道篇幅长、规则多、含边界情况和大输入的题（金额、计算器、文本对齐、房间、燃油、缓存、diff、虚拟机、精确线性代数、配置文件）
- `bench5/problems/<key>/` — 预留问题集：10 道题，包括有状态的模拟、一个迷你解释器、解析器、十进制运算和日期循环规则
- `research/` — v4 背后的 token 归因与记法改写测量
- `tools/runtests.py` — 针对测试运行一个目录中的解答
- `tools/metrics.py` — token 统计（旧版 Claude BPE 分词器，`tools/tok.py`）、通过率、尝试次数
- `EVAL_PROTOCOL.md` — 评测者如何进行一次测量
- `eval/<run>/` — 各次测量运行
- `private/` — 参考解答和测试生成器；不放入公开仓库，以免基准测试被污染

运行程序
```
sh compiler/build.sh                   # once per machine: builds the compiler from its C seed (~20 s, needs gcc, libgc, libgmp, libpcre2)
sh v5/tern prog.tn < input.txt         # compile (cached) and run
python3 v1/tern.py prog.tn < input.txt # the old v1 interpreter
```
运行测试
```
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang tern --dir SOLDIR [keys...]   # uses the newest version's runner
python3 tools/runtests.py [--set bench|bench2|bench3|bench4|bench5] --lang py   --dir SOLDIR [keys...]
```
token 计数器：`python3 tools/tok.py file...`（需要 `tokenizers` 0.21.4：`pip install tokenizers==0.21.4`，或将其放入 `tools/vendor/`）。

## 原生编译器
一个用 Tern 编写、基于 C 运行时的编译器。只需 gcc 就能从 C 种子构建出它自身，并能精确地重新生成自身。参见 `compiler/README.md`。

## 参与贡献
欢迎任何人参与。有用的贡献包括：
- issue：编译器或运行时的 bug、`v5/SPEC.md` 中表述不清的地方、本应能运行却无法运行的程序
- pull request：修复、更快的运行时代码、更好的错误信息、更多测试
- 新的基准测试题（一个 `problem.md` 加上 `tests/NN.in` / `tests/NN.out`）
- 语言方面的想法：怎样能让模型更容易一次就把 Tern 写对

如何开始，请参见 `CONTRIBUTING.md`。

## 支持本项目
如果 Tern 对你有帮助，可以通过 [GitHub Sponsors](https://github.com/sponsors/yuchanahn) 支持这项工作。也接受加密货币捐赠。

- 加密货币（EVM：Ethereum、Polygon、Arbitrum、Base、BNB Chain）：`0x2988Fbf745164e5b805AfF37d7aeF22c711409Ca`

## 许可证
MIT。参见 `LICENSE`。
