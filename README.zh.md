<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/strata-jbench.png">
  <img src="media/strata-jbench-light.png" alt="strata-jbench" width="560">
</picture></p>

[日本語](README.md) | [English](README.en.md) | **中文**

此分支仅测量 **Sync-Strata**。 [Strata](https://github.com/jun76/strata-jbench/tree/master)
以固定条件发送固定提示词，记录速度、等待时间、正确率和生成的页面。计划、测量脚本和原始记录也一并放在这里，任何人都可以按同样的步骤测量。

- **选什么能得到哪些数字、需要多久**：[配置器](https://jun76.github.io/strata-jbench/sync-strata/configurator/)（在浏览器中选择，它会把测量条件写成一段文本，即“配方”）
- **在自己的电脑上测量**：克隆本仓库，让智能体（如 Claude Code）“用 strata-jbench 测量”。步骤在随仓库附带的[技能](.claude/skills/strata-jbench/SKILL.md)中（见[复现](.claude/skills/strata-jbench/references/run.md)）

目前公开的全部是**纯模型部门**（无 harness）的结果：不经过智能体 harness，测量模型与引擎本身的性能。

Sync-Strata 使用 plain 模式，支持 Tier 1（速度）、3（推理和代码）和 4a（上下文分配），上限为 256K。默认使用 exact（R10）。

<!-- published-runs:start (scripts/publish.py writes this list) -->
| 测量完成 | 部门 | 引擎 | 环境 | RUN_ID | Tier | 用例（done / 全部） | 内容 | 查看 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-14 07:38 | 纯模型（无 harness） | Sync-Strata | GeForce RTX 5090 · 128 GB RAM | `2026-12-13-sync-0.2.0` | 1, 3, 4a | 145 / 145 | 在 Sync-Strata 0.2.0（引擎 0.2.7）上以 R10（关闭 tail skip）、128K 测量 Sync-XS、Sync-S、Sync-M、Sync-L 和 Melc-L（Qwen4-35B-A3B）（Tier 1、3、4a，145 个用例完成 145 个。Sync-L 的 1 个用例因引擎报错 ExpertCache::fill_slot_queued 中断而重新测量） | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5090-128g/2026-12-13-sync-0.2.0/?env=rtx5090-128g "图表") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/plain/rtx5090-128g/README.zh.md "用例一览") [📁](published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/ "证据") |
| 2026-11-27 12:19 | 纯模型（无 harness） | Sync-Strata | GeForce RTX 5090 · 128 GB RAM | `2026-11-27-sync` | 1, 3, 4a | 58 / 58 | 在 Sync-Strata 0.1.4 上以 R10（关闭 tail skip）测量 Sync-S 与 Sync-M 的 Tier 1・3・4a（完成 58 个用例）。未测 Sync-XS：在此环境下 Sync-Strata 0.1.4 的启动器把 RAM 预算算成 0.0 GiB，引擎无法启动 | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5090-128g/2026-11-27-sync/?env=rtx5090-128g "图表") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5090-128g/2026-11-27-sync/cases/plain/rtx5090-128g/README.zh.md "用例一览") [📁](published/plain/rtx5090-128g/2026-11-27-sync/ "证据") |
| 2026-11-19 16:39 | 纯模型（无 harness） | Sync-Strata | GeForce RTX 5070 · Core Ultra 5 235 · 64 GB RAM · SATA SSD | `2026-11-19-sync-r10` | 1 | 54 / 54 | 在 Sync-Strata 0.1.1 上测量 Sync-XS、Sync-S 和 Sync-M 的 Tier 1，使用 R10（关闭 tail skip）、128K 上下文、k8v4 KV 和 MTP。54 个用例、162 个请求全部成功。 | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/?env=rtx5070-cu5_235-64g-sata "图表") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/cases/plain/rtx5070-cu5_235-64g-sata/README.zh.md "用例一览") [📁](published/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/ "证据") |
<!-- published-runs:end -->

```sh
git clone --branch sync-strata https://github.com/jun76/strata-jbench.git strata-jbench-sync
cd strata-jbench-sync
python3 -I scripts/catalog.py
python3 -I scripts/bench.py config
```

[Sync-Strata](https://github.com/hiruhiru2005/sync-strata) · [Cases](cases/README.md) · [Setup](.claude/skills/strata-jbench/references/setup.md) · [Run](.claude/skills/strata-jbench/references/run.md) · [Sources](catalog/engines/sync-strata.json)
