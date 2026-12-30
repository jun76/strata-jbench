<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="media/strata-jbench.png">
  <img src="media/strata-jbench-light.png" alt="strata-jbench" width="560">
</picture></p>

**日本語** | [English](README.en.md) | [中文](README.zh.md)

このブランチは **Sync-Strata 専用**です。 [Strata](https://github.com/jun76/strata-jbench/tree/master)
固定のプロンプトを固定の条件で送り、速さ・待ち時間・正答・成果物を記録します。計画・計測スクリプト・生の記録も一緒に置いてあり、誰でも同じ手順で測れます。

- **何を選ぶとどの数字が取れて、どれだけ時間がかかるか**: [コンフィギュレータ](https://jun76.github.io/strata-jbench/sync-strata/configurator/)（ブラウザで選ぶと、測定条件を 1 つのテキスト「レシピ」にします）
- **自分の PC で測る**: このリポをクローンして、エージェント（Claude Code など）に「strata-jbench で測って」と頼みます。手順は同梱の[スキル](.claude/skills/strata-jbench/SKILL.md)にあります（[追試する](.claude/skills/strata-jbench/references/run.md)）

いま公開しているのは、すべて**プレーン部門**（ハーネスなし）の結果です。エージェント用のハーネスは通さず、モデルとエンジンそのものの性能を測っています。

Sync-Strata の plain 部門で、Tier 1（速度）、3（推論・コード）、4a（コンテキスト確保）を測ります。上限は 256K です。既定は近似を無効にする exact（R10）です。

<!-- published-runs:start (scripts/publish.py writes this list) -->
| 計測完了 | 部門 | エンジン | 環境 | RUN_ID | Tier | ケース（done / 全体） | 内容 | 見る |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-14 07:38 | プレーン（ハーネスなし） | Sync-Strata | GeForce RTX 5090 · 128 GB RAM | `2026-12-13-sync-0.2.0` | 1, 3, 4a | 145 / 145 | Sync-Strata 0.2.0（エンジン 0.2.7）で Sync-XS・Sync-S・Sync-M・Sync-L と Melc-L（Qwen4-35B-A3B）を R10（tail skip 無効）、128K で測った（Tier 1・3・4a、145 ケース中 145 完了。Sync-L の 1 ケースはエンジンのエラー ExpertCache::fill_slot_queued で途中で止まったため取り直した） | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5090-128g/2026-12-13-sync-0.2.0/?env=rtx5090-128g "グラフ") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/plain/rtx5090-128g/README.md "ケース一覧") [📁](published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/ "エビデンス") |
| 2026-11-27 12:19 | プレーン（ハーネスなし） | Sync-Strata | GeForce RTX 5090 · 128 GB RAM | `2026-11-27-sync` | 1, 3, 4a | 58 / 58 | Sync-Strata 0.1.4 で Sync-S と Sync-M の Tier 1・3・4a を R10（tail skip 無効）で測った（58 ケース完了）。Sync-XS は、この環境では Sync-Strata 0.1.4 のランチャーが RAM の枠を 0.0 GiB と計算して起動できないので測っていない | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5090-128g/2026-11-27-sync/?env=rtx5090-128g "グラフ") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5090-128g/2026-11-27-sync/cases/plain/rtx5090-128g/README.md "ケース一覧") [📁](published/plain/rtx5090-128g/2026-11-27-sync/ "エビデンス") |
| 2026-11-19 16:39 | プレーン（ハーネスなし） | Sync-Strata | GeForce RTX 5070 · Core Ultra 5 235 · 64 GB RAM · SATA SSD | `2026-11-19-sync-r10` | 1 | 54 / 54 | Sync-Strata 0.1.1 で Sync-XS・Sync-S・Sync-M の Tier 1 を R10（tail skip 無効）、128K、KV k8v4、MTP で計測。全54ケース・162リクエスト成功。 | [📈](https://jun76.github.io/strata-jbench/snapshots/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/?env=rtx5070-cu5_235-64g-sata "グラフ") [📋](https://github.com/jun76/strata-jbench/blob/run/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/cases/plain/rtx5070-cu5_235-64g-sata/README.md "ケース一覧") [📁](published/plain/rtx5070-cu5_235-64g-sata/2026-11-19-sync-r10/ "エビデンス") |
<!-- published-runs:end -->

```sh
git clone --branch sync-strata https://github.com/jun76/strata-jbench.git strata-jbench-sync
cd strata-jbench-sync
python3 -I scripts/catalog.py
python3 -I scripts/bench.py config
```

[Sync-Strata](https://github.com/hiruhiru2005/sync-strata) · [Cases](cases/README.md) · [Setup](.claude/skills/strata-jbench/references/setup.md) · [Run](.claude/skills/strata-jbench/references/run.md) · [Sources](catalog/engines/sync-strata.json)
