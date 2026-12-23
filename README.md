# 派单实验室 · 三项测试全过，为什么一张单也没有时会报错？

**杨凯迪（Cody）**　深圳市千帆共创科技有限公司 CTO、TEAM AGENT 项目负责人

最后一张工单归档后，看板空了。此时点一次“下一张”，你希望看到“暂无可派任务”，还是一段 Python 异常？

我把[多分支派单实验](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/20374923f8189dee462ad69b240e3b0be55d5304/merge_demo.py#L28-L52)里已经通过三项测试的版本拿出来，原样保留它的过滤、排序和派单函数。先只改测试，复现两次报错，再改一行代码，用同样的输入验收。

[**在线交互演示**](https://ykd0926.github.io/dispatch-lab/) · [下载完整项目 ZIP](https://github.com/ykd0926/dispatch-lab/archive/refs/heads/main.zip)（解压后可离线打开 `preview.html`） · [看验收记录](evidence/acceptance.md) · [看两个异常的堆栈](evidence/02-boundaries.log)

## 一条命令复现

解压项目或进入仓库根目录，在可写目录中用 Python 3.11 运行。只用标准库，无需安装依赖、Git、网络或模型账号。

```sh
python reproduce.py
```

如果电脑上的命令是 `python3` 或 `py`，替换命令开头即可。脚本会在 `runs/` 下新建本次记录目录。测试进程使用本轮独立的缓存路径，防止读入旧的 Python 字节码。每次运行单独存档，保留 `evidence/` 中的样本。

| 阶段 | 使用的代码 | 测试结果 | 测试进程退出码 |
|---|---|---|---:|
| [01 原有检查](evidence/01-original.log) | 修复前 | 3 项通过 | 0 |
| [02 只补测试](evidence/02-boundaries.log) | 同一份修复前代码 | 3 项通过，2 项报错 | 1 |
| [03 修复后回归](evidence/03-fixed.log) | 新增空集合处理 | 5 项通过 | 0 |

最后出现 `REPLAY OK`，总退出码为 `0`，表示三个阶段的实际结果和六项补充检查均符合约定。**第二阶段仍然是验收不通过。** 若两个异常没有按预期发生、原有规则被破坏，或修复后仍然出错，复现脚本会以非零码结束。

## 第一步 · 三项通过到底覆盖了什么？

三张工单的创建时间都在同一天。优先级数值越大，看板位置越靠前。派单只看未归档任务的到达时间。

| 工单 | 创建时间 | 优先级 | 是否归档 |
|---|---|---:|---|
| T00 | 08:50 | 1 | 是 |
| T01 | 09:00 | 1 | 否 |
| T02 | 09:05 | 9 | 否 |

```sh
python check.py before original
```

1. `[T01, T02]` 选下一单，T01 先到，派 T01。
2. 同样的输入查看看板，T02 更紧急，排第一。
3. `[T00, T01]` 选下一单，T00 已归档，跳过它，派 T01。

第三条容易让人误以为“归档已经测过”。留意一下，过滤之后还有 T01。**三条测试里，没有一次要求程序在找不到候选时给出答案。**

## 第二步 · 让最后一张单消失

这一轮给接口补一条约定。没有可派任务时，`next_task` 返回 `None`，调用方显示“暂无可派任务”。有任务时沿用原有规则。加强的这条约定仅用于本实验。

```sh
python check.py before extended
```

这条命令预期以 `1` 退出。两个用例各自执行，一个报错不会遮住另一个。要单独看某个输入，可以分别运行以下命令，每条都会复现一次异常。

```sh
python demo.py all_archived --version before
python demo.py empty --version before
```

| 场景 | 输入 | 过滤后 | 旧函数的实际表现 |
|---|---|---|---|
| 已经有任务，最后一张也归档了 | `[T00]` | `[]` | `ValueError` |
| 刚打开一个空列表 | `[]` | `[]` | `ValueError` |

两段堆栈都指向 [before/dispatch.py](before/dispatch.py) 第 4 行。`active(rows)` 已正确移除了所有已归档任务，随后 `min` 找不到可供比较的元素。

## 第三步 · 修复选取函数，也检查调用方

看板和派单继续共用 [board.py](board.py) 的过滤逻辑。[派单函数](dispatch.py)只改这一行。

```diff
-    return min(active(rows), key=lambda r: r.created)
+    return min(active(rows), key=lambda r: r.created, default=None)
```

`default=None` 只处理候选为空的情形。没有笼统地捕获异常，错误的任务对象仍然会暴露出来。[调用方](demo.py) 先处理无结果分支，再读工单号。

```python
chosen = select(rows)
if chosen is None:
    return "暂无可派任务"
return "下一张工单 " + chosen.id
```

```sh
python check.py after extended
python demo.py all_archived
python demo.py empty
python demo.py priority
```

前两次演示都显示“暂无可派任务”。最后一次看板顺序为 `T02 T01`，派单结果仍是 `T01`。第三条旧规则也照常通过，归档任务不会被派发。

## 怎么验收这次修改？

| 检查 | 输入 | 约定 | 修复前 | 修复后 |
|---|---|---|---|---|
| `oldest` 先到先派 | T01、T02 | T01 | T01 | T01 |
| `priority` 紧急优先展示 | T01、T02 | T02 | T02 | T02 |
| `archive` 跳过已归档任务 | T00、T01 | T01 | T01 | T01 |
| `all_archived` 全部已归档 | T00 | None | ValueError | None |
| `empty` 没有任务 | 空列表 | None | ValueError | None |

[五项主测试](test_dispatch.py)固定这张表的断言。[六项补充测试](test_usage.py)检查逆序输入、多张已归档工单、调用方的两种输出、原列表顺序不变，以及错误输入不会被静默吞掉。常规回归只跑修复版。

```sh
python -m unittest -v
```

每次复现的 `acceptance.md` 记录输入、预期、实测、退出码和文件的 SHA-256。`receipt.json` 可供程序核对，四份日志保留测试名称和异常定位，项目绝对路径已替换为相对路径。样本见[本次记录](evidence/receipt.json)和[补充测试日志](evidence/04-usage.log)。若源码有变化，以本次新输出为准。

## 再试一个改动

在自己的副本中，去掉 `dispatch.py` 里的 `default=None`，运行 `python reproduce.py`。第三阶段也会失败。恢复这一参数后再复跑一次，比较新生成的两份验收记录。也可以把 `T02` 放到列表最前面，检查程序会不会错误地直接取第一行。

## 来源与范围

上游实验的 `FIXED_BOARD` 和 `FIXED_DISPATCH` 分别对应本项目的 `board.py` 和 `before/dispatch.py`。上游已解决“优先展示”和“先到先派”的冲突。本项目专门检查过滤后没有候选时的行为。任务字段和原三条规则沿用上游，测试改由 `unittest` 分开运行。[原始版本](https://github.com/ykd0926/ai-code-handoff-acceptance-kit/blob/20374923f8189dee462ad69b240e3b0be55d5304/merge_demo.py)可供逐行对照。

本项目使用虚构数据，展示单机内存中的查询、选取与结果展示。它不改变工单状态，不连接生产系统，也不验证多人抢单、锁、重试、跨日时间或真实 AI Agent。没有可派任务时返回 `None` 是本次新增的教学约定。代码和文稿使用了 AI 辅助。

[持续集成配置](.github/workflows/verify.yml)会在 GitHub Actions 中运行复现和常规回归，并归档各次日志。[查看各环境的运行结果](https://github.com/ykd0926/dispatch-lab/actions/workflows/verify.yml)。仓库中附带的样本是本地运行记录。许可文本见 [MIT License](LICENSE)。
