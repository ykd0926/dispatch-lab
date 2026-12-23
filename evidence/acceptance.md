# 派单实验验收记录

**复现符合预期**　2026-12-23T09:22:16.020514+00:00 · Windows · Python 3.11.9

本地合成任务。修复前和修复后使用同一组五项断言。第二阶段预期出现两个异常，仅在异常类型、用例、输出和退出码均符合预期时，才能确认复现成功。

阶段 | 版本 | 测试通过 | 报错 | 预期退出码 | 实际退出码 | 复现核对
---|---|---:|---:|---:|---:|---
[01-original](01-original.log) | before | 3/3 | 0 | 0 | 0 | 符合
[02-boundaries](02-boundaries.log) | before | 3/5 | 2 | 1 | 1 | 符合
[03-fixed](03-fixed.log) | after | 5/5 | 0 | 0 | 0 | 符合

## 01-original

`python -E -B -S -X utf8 -X pycache_prefix=runs/20261223T092216-020514Z/.pycache check.py before original`

检查 | 输入 | 预期 | 实测 | 结果
---|---|---|---|---
oldest | [T01, T02] | T01 | T01 | PASS
priority | [T01, T02] | T02 | T02 | PASS
archive | [T00, T01] | T01 | T01 | PASS

## 02-boundaries

`python -E -B -S -X utf8 -X pycache_prefix=runs/20261223T092216-020514Z/.pycache check.py before extended`

检查 | 输入 | 预期 | 实测 | 结果
---|---|---|---|---
oldest | [T01, T02] | T01 | T01 | PASS
priority | [T01, T02] | T02 | T02 | PASS
archive | [T00, T01] | T01 | T01 | PASS
all_archived | [T00] | None | ValueError | ERROR · min() arg is an empty sequence
empty | [] | None | ValueError | ERROR · min() arg is an empty sequence

## 03-fixed

`python -E -B -S -X utf8 -X pycache_prefix=runs/20261223T092216-020514Z/.pycache check.py after extended`

检查 | 输入 | 预期 | 实测 | 结果
---|---|---|---|---
oldest | [T01, T02] | T01 | T01 | PASS
priority | [T01, T02] | T02 | T02 | PASS
archive | [T00, T01] | T01 | T01 | PASS
all_archived | [T00] | None | None | PASS
empty | [] | None | None | PASS

## 调用方与补充检查

[运行日志](04-usage.log) · 退出码 0 · 六项通过。不计入上面的五项。

## 本次运行的文件版本

文件 | SHA-256
---|---
`board.py` | `3609ea8d28c2be9b1f8cc5edc4b040168364dafe9fe154454fc10ac8a783478e`
`before/__init__.py` | `a5482d032ac27c2778c7f8c07188ffd753d52dbc46fb4b2591725ed218d32483`
`before/dispatch.py` | `6f6730d17a746b65ad974126b213107ef1a9c0c5241cdcd74c48ae8ac4638dae`
`dispatch.py` | `f2a4e2b1e08832a508301fef021cc812c30e5d07164569839593fb025e9a3c6a`
`cases.py` | `da52454dfec6363bb155ed6bebc77cbaba5b78c1f791be9b5fea423dcce39ea0`
`demo.py` | `88189849f767e619e4481ed25f6512425edef9ca3d17760fbbf660600405f969`
`test_dispatch.py` | `526bfc2353114526f56cc8885c5d5e5c7b56c1b06e0c72c056b816f35216dc97`
`test_usage.py` | `11d66c673facce384f735d36e68c1df97a75b329f13501ecf0290cfe40d28dc3`
`check.py` | `65be7d1307c92b377b155eea89b4814a4ceb1334320318a7d3ccb697cd813c51`
`reproduce.py` | `2402d33d574910a05dd81d2b2a3d161e137464074f659bc79e6a8149662ce042`

[机器可读记录](receipt.json) · 仅验收离线选取与展示逻辑，未覆盖并发或真实发单。
