[日本語](README.md) · [English](README.en.md) · [中文](README.zh.md)

[← 環境の一覧](../../README.md)

# Strata ベンチ ケース一覧: GeForce RTX 5090 · 128 GB RAM

**部門: プレーン（ハーネスなし）** — モデルとエンジンそのものの性能。エージェント用のハーネスは通さず、strata launch で立てたエンジンの OpenAI 互換 API（/v1/chat/completions）をランナーが直接呼ぶ。tool call は使わない。 [部門の一覧](../../../divisions/README.md)

Tier ごとにケースの表がある（1行が1ケース）。全パラメータと結果は Tier ごとの CSV（tier-<Tier>.csv）。エビデンス列の RUN_ID は、そのケースの記録（summary.json、送ったリクエスト、応答、成果物）のフォルダ。生成: `scripts/build_cases.py`。

## 実行環境

| | |
| --- | --- |
| GPU | NVIDIA GeForce RTX 5090 (32 GB, PCIe 5.0 x16) · driver 580.196.07 / CUDA 13.0 · 電力上限 500 W（既定 575 W） |
| CPU | Intel Core i7-14700 · 20 コア / 28 スレッド、最大 5.4 GHz · governor powersave · PL1 65 W / PL2 219 W |
| メモリ | 128 GB（DDR5-5600 64 GB × 2、2 チャネル。OS から見えるのは 123.2 GiB） |
| マザーボード | MSI Z790 GAMING PLUS WIFI (MS-7E06) |
| モデルの置き場所 | Fanxiang S880E 2TB (NVMe) |
| OS | Ubuntu 26.10 (Linux 7.3.0-23-generic) |
| 推論エンジン | strata 0.2.46 (build 0.1.98) · Sync-Strata 0.2.0 |

Strata のデスクトップアプリは使っていない。CLI の <code>strata launch --no-tui</code> でエンジンを専用ポート（18600）に起動し、OpenAI 互換の HTTP API（<code>POST /v1/chat/completions</code>、ストリーミング）を <code>scripts/bench_runner.py</code> から直接呼んで測る。Tier 2 だけは Strata 同梱のベンチ <code>strata bench run --suite standard-v1</code> を同じエンジンに向けて実行する。

環境 <code>rtx5090-128g</code> · RUN_ID 2026-12-30-hy41-gsq-rco の記録（machine.json）

## 概要

- ケース: 3,877
- 本計測リクエスト: 12,879
- エンジン起動: 281
- 見積もり: 71 時間
- 基準モデル: qwen IQ3_S （env.json の ref、なければ Strata がこの RAM + VRAM に勧めるモデル）
- 完了: 3,601
- 失敗: 113


## Tier ごとの内訳

| Tier | 内容 | モデル | ケース | リクエスト | 見積 h | 完了 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [0](tier-0.md) | 計測器の検証（基準モデル × 起動3回、Gyro-S で作者の値と照合、コーディングの成果物の展開確認） | 2 | 25 | 183 | 0.5 | 25 |
| [1](tier-1.md) | 全モデルの基礎速度（decode 5種 × temperature 3水準、prefill 4K / 32K / 128K）。decode は DFlash2 対応のモデルで DFlash2 でも測る | 68 | 1,554 | 4,662 | 6.4 | 1482 |
| [2](tier-2.md) | 公式 standard-v1（thinking xhigh、temperature 1.0）をスイートごと3回 | 63 | 945 | 2,835 | 8.8 | 915 |
| [3](tier-3.md) | 推論エフォート none / high × 4問、コーディング（帆船）は high のみ（全モデル） | 68 | 607 | 1,821 | 21.8 | 588 |
| [4a](tier-4a.md) | 容量の確保コスト（128K / 256K / 1M に同じ 4K 入力） | 68 | 178 | 534 | 3.5 | 175 |
| [4b](tier-4b.md) | 学習範囲の長文（32K / 128K / 256K。基準モデル、系列ごとに最大のモデル、最小のモデル） | 17 | 204 | 612 | 4.7 | 100 |
| [4c](tier-4c.md) | 拡張範囲の長文（512K / 1M。基準モデル、最小と最大のモデル） | 9 | 72 | 216 | 20.2 | 24 |
| [4d](tier-4d.md) | YaRN の影響（基準モデル、同じ入力で設定だけ変える） | 1 | 16 | 48 | 1.1 | 16 |
| [5](tier-5.md) | 起動オプションを1つずつ変える（基準モデル、最大と最小のモデル。自動 tune を含む） | 3 | 276 | 828 | 4.0 | 276 |


## モデル

| エンジン | family | model | GB | 種別 | 測った版（リポジトリ @ コミット、RUN_ID の models.json） |
| --- | --- | --- | ---: | --- | --- |
| Strata | qwen | Q2_0 | 67.3 | 元重みの量子化 (ISTA) | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | qwen | IQ2_XS | 68.0 | 元重みの量子化 (ISTA) | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | qwen | IQ3_XXS | 75.8 | 元重みの量子化 (ISTA) | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | qwen | IQ3_S | 83.6 | 元重みの量子化 (ISTA) | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | coder | IQ1_M | 58.4 | expert 半減の剪定版 | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF @ `bba8885`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF/tree/bba88856f8c3c0c9e40e45f82d05e228b814ac43) **differs** ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | gyro | Gyro-S (v1) | 58.5 | 元重みの量子化 (trellis、最初の版) | [agentionai/Qwen3.8-Flash-Next-Gyro-GGUF @ `1ada084`](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/tree/1ada08422e404aca51ab9df665f089f34c419c6b) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | gyro | Gyro-M (v1) | 92.0 | 元重みの量子化 (trellis、最初の版) | [agentionai/Qwen3.8-Flash-Next-Gyro-GGUF @ `1ada084`](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/tree/1ada08422e404aca51ab9df665f089f34c419c6b) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | gyro | Gyro-S (v2) | 58.5 | 元重みの量子化 (trellis、2026-11-24 の版) | 記録なし ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json), [2026-11-27-fix](../../../published/plain/rtx5090-128g/2026-11-27-fix/models.json)) |
| Strata | gyro | Gyro-S (v3) | 58.5 | 元重みの量子化 (trellis、2026-12-03 の版) | 記録なし ([2026-12-14-gyro](../../../published/plain/rtx5090-128g/2026-12-14-gyro/models.json)) |
| Strata | gyro | Gyro-M (v2) | 92.0 | 元重みの量子化 (trellis、2026-11-27 の版) | 記録なし ([2026-12-14-gyro](../../../published/plain/rtx5090-128g/2026-12-14-gyro/models.json)) |
| Strata | gyro | Gyro-L | 108.3 | 元重みの量子化 (trellis、最大、Strata の一覧に無いファイル) | 記録なし ([2026-12-14-gyro-l](../../../published/plain/rtx5090-128g/2026-12-14-gyro-l/models.json)) |
| Strata | unsloth | UD-IQ4_XS (pre-v3.1) | 93.7 | 元重みの量子化 (Unsloth、v3.1 前の版) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | UD-Q4_K_XL (pre-v3.1) | 111.3 | 元重みの量子化 (Unsloth、v3.1 でも同じ) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | UD-Q5_K_XL | 158.3 | 元重みの量子化 (Unsloth、v3.1 でも同じ) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | UD-Q6_K_XL | 169.2 | 元重みの量子化 (Unsloth、v3.1 でも同じ) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | Q8_0 | 188.2 | 元重みの量子化 (Unsloth、v3.1 でも同じ)、品質の参照点 | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json), [2026-11-04-long](../../../published/plain/rtx5090-128g/2026-11-04-long/models.json), [2026-11-04-q8-t3](../../../published/plain/rtx5090-128g/2026-11-04-q8-t3/models.json)) |
| Strata | unsloth | UD-IQ1_M (v3.1) | 68.0 | 元重みの量子化 (Unsloth v3.1) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-Q2_0 (v3.1) | 70.5 | 元重みの量子化 (Unsloth v3.1) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-IQ2_XS (v3.1) | 75.8 | 元重みの量子化 (Unsloth v3.1) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-Q2_K_XL (v3.1) | 79.6 | 元重みの量子化 (Unsloth v3.1) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-IQ3_XXS (v3.1) | 83.6 | 元重みの量子化 (Unsloth v3.1) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-Q3_K_XL (v3.1) | 89.5 | 元重みの量子化 (Unsloth v3.1) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-IQ4_XS (v3.1) | 93.7 | 元重みの量子化 (Unsloth v3.1、UD-IQ4_XS の新しい版) | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | swift | IQ2_XS | 69.1 | fine-tune（思考が短い） | [ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `99bb8f7`](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | swift | IQ3_XXS | 76.0 | fine-tune（思考が短い） | [ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `99bb8f7`](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | swift | IQ3_S | 83.7 | fine-tune（思考が短い） | [ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `99bb8f7`](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | nvfp4 | NVFP4 | 128.0 | 元重みの量子化 (GPTQ) | [Maximilian228/Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata @ `640a1db`](https://huggingface.co/Maximilian228/Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata/tree/640a1db97446ddd5e89d2b70ecd0297987192c93) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json), [2026-11-27-fix](../../../published/plain/rtx5090-128g/2026-11-27-fix/models.json)) |
| Strata | nvfp4 | NVFP4-NVIDIA | 128.0 | 元重みの量子化 (RTN) | [Maximilian228/Qwen3.8-Flash-Next-NVIDIA-NVFP4-Strata @ `cca8f7f`](https://huggingface.co/Maximilian228/Qwen3.8-Flash-Next-NVIDIA-NVFP4-Strata/tree/cca8f7fee5ce0af932097340a75e06df25c4e57d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | nvfp4 | NVFP4-QAD | 102.3 | FP4 向け再学習版 | [nvidia/Qwen3.8-Flash-Next-FP4-Local @ `b9ce18a`](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-FP4-Local/tree/b9ce18a6887e18c089fdea8509a33e63429a3300) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Sync-Strata | sync | Sync-XS | 24.1 | Sync-Strata の量子化 (RAM 24 GB 以下向け) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-S | 28.1 | Sync-Strata の量子化 (RAM 32 GB 向け) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-M | 34.6 | Sync-Strata の量子化 (RAM 48 GB 以上向け) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-L | 47.6 | Sync-Strata の量子化 (最大、Sync-Strata 0.2.0 から) | 記録なし (2026-12-13-sync-0.2.0) |
| Strata | hy4-flash | SQ-64 | 62.0 | Strata の量子化 (別モデル Hy4-Flash、64 GB RAM 向け) | [strata-engine/Hy4-Flash-Strata @ `995bac2`](https://huggingface.co/strata-engine/Hy4-Flash-Strata/tree/995bac227ab7e0d221772be641e2b5954a9fac06) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | hy4-flash | SQ-96 | 89.6 | Strata の量子化 (別モデル Hy4-Flash、96 GB RAM 向け) | [strata-engine/Hy4-Flash-Strata @ `995bac2`](https://huggingface.co/strata-engine/Hy4-Flash-Strata/tree/995bac227ab7e0d221772be641e2b5954a9fac06) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | hy4-flash | SQ-128 | 113.7 | Strata の量子化 (別モデル Hy4-Flash、128 GB RAM 向け、元重みに最も近い) | [strata-engine/Hy4-Flash-Strata @ `995bac2`](https://huggingface.co/strata-engine/Hy4-Flash-Strata/tree/995bac227ab7e0d221772be641e2b5954a9fac06) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-IQ2_XXS | 44.4 | ISTA-DASLab の量子化 (Hy4.1-Flash、GSQ-RCO) | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-IQ2_S | 54.1 | ISTA-DASLab の量子化 (Hy4.1-Flash、GSQ-RCO) | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-Q2_K_XL | 58.9 | ISTA-DASLab の量子化 (Hy4.1-Flash、GSQ-RCO) | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-Q3_K_S | 68.7 | ISTA-DASLab の量子化 (Hy4.1-Flash、GSQ-RCO) | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | inkling-2-mini | SQ-10 | 10.5 | Strata の量子化 (別モデル Inkling-2-Mini、小さく速い) | [strata-engine/Inkling-2-Mini-Strata @ `04996a1`](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata/tree/04996a1e2c45009b6a04f2af126cb6bdb2ba3587) ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | SQ-15 | 14.3 | Strata の量子化 (別モデル Inkling-2-Mini、作者の推奨) | [strata-engine/Inkling-2-Mini-Strata @ `04996a1`](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata/tree/04996a1e2c45009b6a04f2af126cb6bdb2ba3587) ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | SQ-20 (v2) | 19.4 | Strata の量子化 (別モデル Inkling-2-Mini、元重みと同じ、0.2.23 からのファイル) | 記録なし ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-IQ3_S | 11.4 | ISTA-DASLab の量子化 (別モデル Inkling-2-Mini、GSQ-RCO、Strata が配るビルド) | 記録なし ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-IQ3_XXS | 10.6 | ISTA-DASLab の量子化 (別モデル Inkling-2-Mini、GSQ-RCO、Strata の一覧に無いファイル) | 記録なし ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-Q2_K_XL | 9.8 | ISTA-DASLab の量子化 (別モデル Inkling-2-Mini、GSQ-RCO、Strata の一覧に無いファイル) | 記録なし ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-IQ2_S | 9.0 | ISTA-DASLab の量子化 (別モデル Inkling-2-Mini、GSQ-RCO、Strata の一覧に無いファイル) | 記録なし ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | ling-3.2-air | SQ-96 | 86.8 | Strata の量子化 (別モデル Ling-3.2-Air、唯一のビルド) | 記録なし ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | Compact | 33.3 | Strata の量子化 (別モデル Qwen4-35B-A3B、最小、PLE 表 Q8_0 込み) | [strata-engine/Qwen4-35B-A3B-Strata @ `e41f363`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/e41f3637798568c4e0f7844bf14c217bbbe0f69e) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | Balanced | 44.4 | Strata の量子化 (別モデル Qwen4-35B-A3B、中間、PLE 表 Q8_0 込み) | [strata-engine/Qwen4-35B-A3B-Strata @ `e41f363`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/e41f3637798568c4e0f7844bf14c217bbbe0f69e) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | Ultra | 49.8 | Strata の量子化 (別モデル Qwen4-35B-A3B、最大、PLE 表 Q8_0 込み) | [strata-engine/Qwen4-35B-A3B-Strata @ `e41f363`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/e41f3637798568c4e0f7844bf14c217bbbe0f69e) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | UD-Q4_K_XL | 36.2 | Unsloth の量子化 (別モデル Qwen4-35B-A3B、Strata の既定の GGUF) | [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | UD-IQ4_XS | 32.0 | Unsloth の量子化 (別モデル Qwen4-35B-A3B、24 GB カード向け) | [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | UD-IQ3_XXS | 28.7 | Unsloth の量子化 (別モデル Qwen4-35B-A3B、最小の GGUF) | [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-IQ3_S | 38.4 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO、3.50 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `57c1c9f`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/57c1c9fe6aeb68330d48cbe970f17e514896ba88) + [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-08-qwen4-gsq](../../../published/plain/rtx5090-128g/2026-12-08-qwen4-gsq/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-IQ3_XXS | 37.3 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO、3.25 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `57c1c9f`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/57c1c9fe6aeb68330d48cbe970f17e514896ba88) ([2026-12-08-qwen4-gsq](../../../published/plain/rtx5090-128g/2026-12-08-qwen4-gsq/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-IQ2_S | 35.1 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO、2.75 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `57c1c9f`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/57c1c9fe6aeb68330d48cbe970f17e514896ba88) ([2026-12-08-qwen4-gsq](../../../published/plain/rtx5090-128g/2026-12-08-qwen4-gsq/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q3_K_XXS | 36.2 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO の K-quant、3.00 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q3_K | 38.4 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO の K-quant、3.50 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q3_K_XL | 40.5 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO の K-quant、4.00 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q4_K_S | 42.7 | ISTA-DASLab の量子化 (別モデル Qwen4-35B-A3B、GSQ-RCO の K-quant、4.50 bpw) | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Sync-Strata | melc | Melc-L | 27.0 | Sync-Strata の量子化 (別モデル Qwen4-35B-A3B、3.0 ビット、Sync-Strata 0.2.0 から。大きさは pack 12.9 GB と、このモデルだけが読む trunk 2.6 GB・PLE 表 11.5 GB) | 記録なし (2026-12-13-sync-0.2.0) |
| Strata | glimmer | GSQ-RCO-IQ2_XS | 11.0 | ISTA-DASLab の量子化 (Muse-Glimmer 1.5 30B、GSQ-RCO) | 記録なし ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | GSQ-RCO-IQ2_S | 11.8 | ISTA-DASLab の量子化 (Muse-Glimmer 1.5 30B、GSQ-RCO) | 記録なし ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | GSQ-RCO-IQ3_XXS | 12.6 | ISTA-DASLab の量子化 (Muse-Glimmer 1.5 30B、GSQ-RCO) | 記録なし ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | GSQ-RCO-IQ3_S | 13.4 | ISTA-DASLab の量子化 (Muse-Glimmer 1.5 30B、GSQ-RCO) | 記録なし ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | UD-Q4_K_XL | 15.7 | Unsloth の量子化 (Muse-Glimmer 1.5 30B、Dynamic 4-bit) | 記録なし ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | NVFP4 | 16.4 | Unsloth の量子化 (Muse-Glimmer 1.5 30B、NVFP4) | 記録なし ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |


## 全ケース共通の条件

- どのケースも3回測る（seed 1 / 2 / 3）。Tier 0 の基準モデルは起動しなおしを含めて9回。standard-v1 はスイート全体を3回実行する。
- 専用プロファイルとポートで `--vision off --parallel 1 --tune skip` を指定する。drafter は原則 MTP に固定し、専用の drafter があるモデルはカタログに従う（Hy4-Flash は DFly2、Hy4.1-Flash は DFly2.1）。対応モデルでは Tier 1 の decode を DFlash2 でも測る。Tier 5 では drafter なしも測る。表の起動オプションは各モデルの標準条件との差分を示す。
- 同じ「起動セッション」のケースは、エンジンを1回起動したまま続けて回す（Tier 1・2・3・4a の 128K は同じセッション）。実行順は記録する。
- sampling（temperature 以外）: top_p 0.95 / top_k 20 / min_p 0 / presence_penalty 0 / repetition_penalty 1.0 を毎回明示する（Tier 0 の作者条件だけ例外）。
- thinking は毎回明示する。指定しないと、Web 画面で共有された Chat 設定 → 起動 config の値で埋まるため（`serve/server.py` の effort_default）。
  - off（effort none）: `"reasoning_effort": "none"` と `"chat_template_kwargs": {"enable_thinking": false}`
  - on（effort high）: `"reasoning_effort": "xhigh"` と `"chat_template_kwargs": {"enable_thinking": true}`、`reasoning_budget_tokens` も明示（出力 cap の 3/4。cap ≥ 1,024 で budget を省くと Strata の answer_room が同じ値を自動で入れる）
  - standard-v1（Tier 2）は公式の指定（xhigh、budget 0）のまま。cap 2,048 の sanity では answer_room により思考が 1,536 で閉じられる点を記録する
  - 各セッションの最初に `GET /settings`（共有設定が空であること）と `GET /config` を保存し、prompt token 数で effort の文が入ったかを確かめる
- 各セッションの最初に warm-up を1回（回数には含めない）。prefix cache の再利用を避けるため各リクエストに固有 ID を入れる（Tier 4 の2問目以降は意図的に再利用する）。
- OOM・起動失敗・timeout・skip も結果として残す。


<details><summary>コーディングのケースの成果物の置き場所</summary>

Tier 0・3 のコーディングは「港に寄港する帆船」の情景（英文のプロンプトで、情景は題だけを示し、3D ボクセルアートで、単一の HTML ファイルで答えるよう指定する。全文は prompts/coding-harbor.json）。出力の形がケースごとに違っても、必ず次の形に展開する。

```
<run-id>/cases/<case id>/artifact/
  response.md     最終回答の全文（thinking は requests.jsonl 側）
  files/          コードブロックから取り出したファイル（ファイル名が書かれていればその名前、なければ言語ごとの既定名）
  manifest.json   取り出したファイル、名前の決め方、形式（単体 HTML / 要サーバー / その他）、README の有無、起動方法
  screenshot.png  単体 HTML か静的サーバーで開けた場合のみ。headless Chrome でページを 10 秒動かしてから撮る
  console.txt     そのときのエラー（捕まえられなかった例外、console.error、読み込みの失敗）。manifest の screenshot に、描画されたか（ほぼ一色・輪郭なしなら空白）と、固まったか（読み込みが CDN で止まっただけなら「読み込み待ち」）も残る
```

3回分は `artifact/` の下に seed ごとのフォルダ（`seed-1/` など）で分ける。

</details>


<details><summary>見積もりの前提（rtx5090-128g の初回の計測の中央値。ほかの環境は env.json の assume で上書き）</summary>

```json
{
  "decode_tps": {
    "small": 240,
    "edge": 100,
    "large": 80,
    "nvfp4": 165
  },
  "prefill_tps": [
    [
      8192,
      3200
    ],
    [
      65536,
      5700
    ],
    [
      262144,
      6000
    ],
    [
      null,
      2500
    ]
  ],
  "prefill_factor": {
    "edge": 0.4,
    "large": 0.35,
    "nvfp4": 0.6
  },
  "launch_base_s": 20,
  "launch_s_per_gb": 0.45,
  "launch_extra_s": {
    "edge": 60
  },
  "tune_s_per_gb": {
    "quick": 4.5,
    "thorough": 20
  },
  "warmup_s": 8,
  "request_overhead_s": 0.2,
  "reasoning_tokens": {
    "none": 0,
    "low": 50,
    "medium": 100,
    "high": 150,
    "xhigh": 200
  },
  "game_reasoning_tokens": {
    "none": 0,
    "low": 3000,
    "medium": 6000,
    "high": 66000
  },
  "game_answer_tokens": 20000,
  "task_answer_tokens": 550,
  "long_answer_tokens": 150,
  "sanity_output_tokens": 150,
  "standard_runs": 3,
  "long_cached_tokens": 16384,
  "standard_run_overhead_s": 60
}
```

</details>
