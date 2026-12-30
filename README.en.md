<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/strata-jbench.png">
  <img src="media/strata-jbench-light.png" alt="strata-jbench" width="560">
</picture></p>

[日本語](README.md) | **English** | [中文](README.zh.md)

This branch measures **Sync-Strata** only. [Strata](https://github.com/jun76/strata-jbench/tree/master)
Fixed prompts are sent under fixed conditions; speed, waits, correctness and the pages written are recorded. The plan, the measuring scripts and the raw records are here too, so anyone can measure the same way.

- **What to choose for which number, and how long it takes**: [the configurator](https://jun76.github.io/strata-jbench/sync-strata/configurator/) (pick in the browser; it writes the conditions as one text, the "recipe")
- **Measuring on your own PC**: clone this repository and ask an agent (Claude Code, say) to "measure with strata-jbench". The procedure is the [skill](.claude/skills/strata-jbench/SKILL.md) that comes with it ([Running it again](.claude/skills/strata-jbench/references/run.md))

Everything published so far is the **plain division** (no harness): the models and the engine themselves, with no agent
harness in between.

Sync-Strata runs plain Tiers 1 (speed), 3 (reasoning and code) and 4a (context allocation) up to 256K. The default exact track uses R10.

<!-- published-runs:start (scripts/publish.py writes this list) -->
| Finished | Division | Engine | Environment | RUN_ID | Tier | Cases (done / all) | Content | See |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-14 07:38 | Plain (no harness) | Sync-Strata | GeForce RTX 5090 · 128 GB RAM | `2026-12-13-sync-0.2.0` | 1, 3, 4a | 145 / 145 | Sync-XS, Sync-S, Sync-M, Sync-L and Melc-L (Qwen4-35B-A3B) on Sync-Strata 0.2.0 (engine 0.2.7) at R10 (tail skip off), 128K: Tiers 1, 3 and 4a, 145 of 145 cases done. One Sync-L case was measured again after the engine stopped with an error (ExpertCache::fill_slot_queued) | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5090-128g/2026-12-13-sync-0.2.0/?env=rtx5090-128g "Charts") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/plain/rtx5090-128g/README.en.md "Cases") [📁](published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/ "Evidence") |
| 2026-11-27 12:19 | Plain (no harness) | Sync-Strata | GeForce RTX 5090 · 128 GB RAM | `2026-11-27-sync` | 1, 3, 4a | 58 / 58 | Tiers 1, 3 and 4a for Sync-S and Sync-M on Sync-Strata 0.1.4 at R10 (tail skip off); 58 cases done. Sync-XS is not measured: in this environment the launcher of Sync-Strata 0.1.4 computes a RAM budget of 0.0 GiB and the engine does not start | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5090-128g/2026-11-27-sync/?env=rtx5090-128g "Charts") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5090-128g/2026-11-27-sync/cases/plain/rtx5090-128g/README.en.md "Cases") [📁](published/plain/rtx5090-128g/2026-11-27-sync/ "Evidence") |
| 2026-11-19 16:39 | Plain (no harness) | Sync-Strata | GeForce RTX 5070 · Core Ultra 5 235 · 64 GB RAM · SATA SSD | `2026-11-19-sync-r10` | 1 | 54 / 54 | Tier 1 for Sync-XS, Sync-S and Sync-M on Sync-Strata 0.1.1 at R10 (tail skip off), 128K context, k8v4 KV and MTP. All 54 cases and 162 requests passed. | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/?env=rtx5070-cu5_235-64g-sata "Charts") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/cases/plain/rtx5070-cu5_235-64g-sata/README.en.md "Cases") [📁](published/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/ "Evidence") |
<!-- published-runs:end -->

```sh
git clone --branch sync-strata https://github.com/jun76/strata-jbench.git strata-jbench-sync
cd strata-jbench-sync
python3 -I scripts/catalog.py
python3 -I scripts/bench.py config
```

[Sync-Strata](https://github.com/hiruhiru2005/sync-strata) · [Cases](cases/README.md) · [Setup](.claude/skills/strata-jbench/references/setup.md) · [Run](.claude/skills/strata-jbench/references/run.md) · [Sources](catalog/engines/sync-strata.json)
