[日本語](README.md) · [English](README.en.md) · [中文](README.zh.md)

[← 环境一览](../../README.zh.md)

# Strata 基准测试 用例一览: GeForce RTX 5090 · 128 GB RAM

**部门: 纯模型（无 harness）** — 模型与引擎本身的性能。不经过智能体 harness：由 runner 直接调用 strata launch 启动的引擎的 OpenAI 兼容 API（/v1/chat/completions）。不使用 tool call。 [部门一览](../../../divisions/README.md)

每个 Tier 一张用例表（每行一个用例）。全部参数与结果见各 Tier 的 CSV（tier-<Tier>.csv）。证据列中的 RUN_ID 打开该用例的记录（summary.json、发送的请求、响应、成果物）。由 `scripts/build_cases.py` 生成。

## 运行环境

| | |
| --- | --- |
| GPU | NVIDIA GeForce RTX 5090 (32 GB, PCIe 5.0 x16) · driver 580.196.07 / CUDA 13.0 · 功耗上限 500 W（默认 575 W） |
| CPU | Intel Core i7-14700 · 20 核 / 28 线程，最高 5.4 GHz · governor powersave · PL1 65 W / PL2 219 W |
| 内存 | 128 GB（DDR5-5600 64 GB × 2，2 通道；操作系统可见 123.2 GiB） |
| 主板 | MSI Z790 GAMING PLUS WIFI (MS-7E06) |
| 模型存放 | Fanxiang S880E 2TB (NVMe) |
| OS | Ubuntu 26.10 (Linux 7.3.0-23-generic) |
| 推理引擎 | strata 0.2.46 (build 0.1.98) · Sync-Strata 0.2.0 |

未使用 Strata 桌面应用。用 CLI <code>strata launch --no-tui</code> 在专用端口（18600）启动引擎，由 <code>scripts/bench_runner.py</code> 直接调用其 OpenAI 兼容的 HTTP API（<code>POST /v1/chat/completions</code>，流式）进行测量。只有 Tier 2 是对同一引擎运行 Strata 自带的基准测试 <code>strata bench run --suite standard-v1</code>。

环境 <code>rtx5090-128g</code> · RUN_ID 2026-12-30-hy41-gsq-rco 的记录（machine.json）

## 概要

- 用例: 3,877
- 正式测量请求: 12,879
- 引擎启动: 281
- 预估: 71 小时
- 基准模型: qwen IQ3_S （env.json 的 ref，否则为 Strata 针对此 RAM + VRAM 推荐的模型）
- 完成: 3,601
- 失败: 113


## 各 Tier 明细

| Tier | 内容 | 模型 | 用例 | 请求 | 预估 h | 完成 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [0](tier-0.zh.md) | 验证测量工具（基准模型 × 启动 3 次、用 Gyro-S 对照作者的数值、确认编程成果的展开） | 2 | 25 | 183 | 0.5 | 25 |
| [1](tier-1.zh.md) | 所有模型的基础速度（decode 5 种 × temperature 3 档，prefill 4K / 32K / 128K）；支持 DFlash2 的模型的 decode 也用 DFlash2 测量 | 68 | 1,554 | 4,662 | 6.4 | 1482 |
| [2](tier-2.zh.md) | 官方 standard-v1（thinking xhigh，temperature 1.0），整个套件 3 次 | 63 | 945 | 2,835 | 8.8 | 915 |
| [3](tier-3.zh.md) | 推理 effort none / high × 4 题，编程（帆船）仅 high（所有模型） | 68 | 607 | 1,821 | 21.8 | 588 |
| [4a](tier-4a.zh.md) | 预留上下文的代价（128K / 256K / 1M 下相同的 4K 输入） | 68 | 178 | 534 | 3.5 | 175 |
| [4b](tier-4b.zh.md) | 训练长度内的长文本（32K / 128K / 256K；基准模型、各系列最大的模型、最小的模型） | 17 | 204 | 612 | 4.7 | 100 |
| [4c](tier-4c.zh.md) | 扩展范围的长文本（512K / 1M；基准模型、最小与最大的模型） | 9 | 72 | 216 | 20.2 | 24 |
| [4d](tier-4d.zh.md) | YaRN 的影响（基准模型，相同输入只改设置） | 1 | 16 | 48 | 1.1 | 16 |
| [5](tier-5.zh.md) | 每次只改一个启动选项（基准模型、最大与最小的模型；含自动 tune） | 3 | 276 | 828 | 4.0 | 276 |


## 模型

| 引擎 | family | model | GB | 类别 | 测量的版本（仓库 @ 提交，RUN_ID 的 models.json） |
| --- | --- | --- | ---: | --- | --- |
| Strata | qwen | Q2_0 | 67.3 | 原始权重量化（ISTA） | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | qwen | IQ2_XS | 68.0 | 原始权重量化（ISTA） | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | qwen | IQ3_XXS | 75.8 | 原始权重量化（ISTA） | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | qwen | IQ3_S | 83.6 | 原始权重量化（ISTA） | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `ed59f92`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/ed59f92082b1e93c0e96d60a8b11aab089b52f09) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | coder | IQ1_M | 58.4 | expert 减半的剪枝版 | [ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF @ `bba8885`](https://huggingface.co/ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-Coder-GGUF/tree/bba88856f8c3c0c9e40e45f82d05e228b814ac43) **differs** ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | gyro | Gyro-S (v1) | 58.5 | 原始权重量化（trellis，最初的版本） | [agentionai/Qwen3.8-Flash-Next-Gyro-GGUF @ `1ada084`](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/tree/1ada08422e404aca51ab9df665f089f34c419c6b) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | gyro | Gyro-M (v1) | 92.0 | 原始权重量化（trellis，最初的版本） | [agentionai/Qwen3.8-Flash-Next-Gyro-GGUF @ `1ada084`](https://huggingface.co/agentionai/Qwen3.8-Flash-Next-Gyro-GGUF/tree/1ada08422e404aca51ab9df665f089f34c419c6b) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | gyro | Gyro-S (v2) | 58.5 | 原始权重量化（trellis，2026-11-24 版） | 无记录 ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json), [2026-11-27-fix](../../../published/plain/rtx5090-128g/2026-11-27-fix/models.json)) |
| Strata | gyro | Gyro-S (v3) | 58.5 | 原始权重量化（trellis，2026-12-03 版） | 无记录 ([2026-12-14-gyro](../../../published/plain/rtx5090-128g/2026-12-14-gyro/models.json)) |
| Strata | gyro | Gyro-M (v2) | 92.0 | 原始权重量化（trellis，2026-11-27 版） | 无记录 ([2026-12-14-gyro](../../../published/plain/rtx5090-128g/2026-12-14-gyro/models.json)) |
| Strata | gyro | Gyro-L | 108.3 | 原始权重量化（trellis，最大；Strata 列表中没有的文件） | 无记录 ([2026-12-14-gyro-l](../../../published/plain/rtx5090-128g/2026-12-14-gyro-l/models.json)) |
| Strata | unsloth | UD-IQ4_XS (pre-v3.1) | 93.7 | 原始权重量化（Unsloth，v3.1 之前的版本） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | UD-Q4_K_XL (pre-v3.1) | 111.3 | 原始权重量化（Unsloth，v3.1 中未变） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | UD-Q5_K_XL | 158.3 | 原始权重量化（Unsloth，v3.1 中未变） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | UD-Q6_K_XL | 169.2 | 原始权重量化（Unsloth，v3.1 中未变） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json)) |
| Strata | unsloth | Q8_0 | 188.2 | 原始权重量化（Unsloth，v3.1 中未变），质量参照点 | [unsloth/Qwen3.8-Flash-Next-GGUF @ `38bb39e`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/38bb39ee97821de2c9009abb7e93950eec396e66) ([2026-11-03-main](../../../published/plain/rtx5090-128g/2026-11-03-main/models.json), [2026-11-04-long](../../../published/plain/rtx5090-128g/2026-11-04-long/models.json), [2026-11-04-q8-t3](../../../published/plain/rtx5090-128g/2026-11-04-q8-t3/models.json)) |
| Strata | unsloth | UD-IQ1_M (v3.1) | 68.0 | 原始权重量化（Unsloth v3.1） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-Q2_0 (v3.1) | 70.5 | 原始权重量化（Unsloth v3.1） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-IQ2_XS (v3.1) | 75.8 | 原始权重量化（Unsloth v3.1） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-Q2_K_XL (v3.1) | 79.6 | 原始权重量化（Unsloth v3.1） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-IQ3_XXS (v3.1) | 83.6 | 原始权重量化（Unsloth v3.1） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-Q3_K_XL (v3.1) | 89.5 | 原始权重量化（Unsloth v3.1） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | unsloth | UD-IQ4_XS (v3.1) | 93.7 | 原始权重量化（Unsloth v3.1，UD-IQ4_XS 的新版本） | [unsloth/Qwen3.8-Flash-Next-GGUF @ `d962011`](https://huggingface.co/unsloth/Qwen3.8-Flash-Next-GGUF/tree/d96201194f103c906994f283f504209dc8d2a10c) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | swift | IQ2_XS | 69.1 | fine-tune（思考较短） | [ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `99bb8f7`](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | swift | IQ3_XXS | 76.0 | fine-tune（思考较短） | [ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `99bb8f7`](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | swift | IQ3_S | 83.7 | fine-tune（思考较短） | [ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF @ `99bb8f7`](https://huggingface.co/ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF/tree/99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | nvfp4 | NVFP4 | 128.0 | 原始权重量化（GPTQ） | [Maximilian228/Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata @ `640a1db`](https://huggingface.co/Maximilian228/Qwen3.8-Flash-Next-NVFP4-GPTQ-Strata/tree/640a1db97446ddd5e89d2b70ecd0297987192c93) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json), [2026-11-27-fix](../../../published/plain/rtx5090-128g/2026-11-27-fix/models.json)) |
| Strata | nvfp4 | NVFP4-NVIDIA | 128.0 | 原始权重量化（RTN） | [Maximilian228/Qwen3.8-Flash-Next-NVIDIA-NVFP4-Strata @ `cca8f7f`](https://huggingface.co/Maximilian228/Qwen3.8-Flash-Next-NVIDIA-NVFP4-Strata/tree/cca8f7fee5ce0af932097340a75e06df25c4e57d) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | nvfp4 | NVFP4-QAD | 102.3 | 针对 FP4 重新训练的版本 | [nvidia/Qwen3.8-Flash-Next-FP4-Local @ `b9ce18a`](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-FP4-Local/tree/b9ce18a6887e18c089fdea8509a33e63429a3300) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Sync-Strata | sync | Sync-XS | 24.1 | Sync-Strata 的量化（适合 24 GB 及以下内存） | 无记录 (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-S | 28.1 | Sync-Strata 的量化（适合 32 GB 内存） | 无记录 (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-M | 34.6 | Sync-Strata 的量化（适合 48 GB 及以上内存） | 无记录 (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-L | 47.6 | Sync-Strata 的量化（最大，自 Sync-Strata 0.2.0 起） | 无记录 (2026-12-13-sync-0.2.0) |
| Strata | hy4-flash | SQ-64 | 62.0 | Strata 的量化（另一模型 Hy4-Flash，面向 64 GB 内存） | [strata-engine/Hy4-Flash-Strata @ `995bac2`](https://huggingface.co/strata-engine/Hy4-Flash-Strata/tree/995bac227ab7e0d221772be641e2b5954a9fac06) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | hy4-flash | SQ-96 | 89.6 | Strata 的量化（另一模型 Hy4-Flash，面向 96 GB 内存） | [strata-engine/Hy4-Flash-Strata @ `995bac2`](https://huggingface.co/strata-engine/Hy4-Flash-Strata/tree/995bac227ab7e0d221772be641e2b5954a9fac06) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | hy4-flash | SQ-128 | 113.7 | Strata 的量化（另一模型 Hy4-Flash，面向 128 GB 内存，最接近原始权重） | [strata-engine/Hy4-Flash-Strata @ `995bac2`](https://huggingface.co/strata-engine/Hy4-Flash-Strata/tree/995bac227ab7e0d221772be641e2b5954a9fac06) ([2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-IQ2_XXS | 44.4 | ISTA-DASLab 的量化（Hy4.1-Flash，GSQ-RCO） | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-IQ2_S | 54.1 | ISTA-DASLab 的量化（Hy4.1-Flash，GSQ-RCO） | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-Q2_K_XL | 58.9 | ISTA-DASLab 的量化（Hy4.1-Flash，GSQ-RCO） | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | hy4.1-flash | GSQ-RCO-Q3_K_S | 68.7 | ISTA-DASLab 的量化（Hy4.1-Flash，GSQ-RCO） | [ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF @ `d889a8e`](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541) ([2026-12-30-hy41-gsq-rco](../../../published/plain/rtx5090-128g/2026-12-30-hy41-gsq-rco/models.json)) |
| Strata | inkling-2-mini | SQ-10 | 10.5 | Strata 的量化（另一模型 Inkling-2-Mini，小而快） | [strata-engine/Inkling-2-Mini-Strata @ `04996a1`](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata/tree/04996a1e2c45009b6a04f2af126cb6bdb2ba3587) ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | SQ-15 | 14.3 | Strata 的量化（另一模型 Inkling-2-Mini，作者推荐） | [strata-engine/Inkling-2-Mini-Strata @ `04996a1`](https://huggingface.co/strata-engine/Inkling-2-Mini-Strata/tree/04996a1e2c45009b6a04f2af126cb6bdb2ba3587) ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | SQ-20 (v2) | 19.4 | Strata 的量化（另一模型 Inkling-2-Mini，与原权重相同，0.2.23 起的文件） | 无记录 ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-IQ3_S | 11.4 | ISTA-DASLab 的量化（另一模型 Inkling-2-Mini，GSQ-RCO，Strata 提供的版本） | 无记录 ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-IQ3_XXS | 10.6 | ISTA-DASLab 的量化（另一模型 Inkling-2-Mini，GSQ-RCO，Strata 列表中没有的文件） | 无记录 ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-Q2_K_XL | 9.8 | ISTA-DASLab 的量化（另一模型 Inkling-2-Mini，GSQ-RCO，Strata 列表中没有的文件） | 无记录 ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | inkling-2-mini | GSQ-RCO-IQ2_S | 9.0 | ISTA-DASLab 的量化（另一模型 Inkling-2-Mini，GSQ-RCO，Strata 列表中没有的文件） | 无记录 ([2026-11-28-inkling](../../../published/plain/rtx5090-128g/2026-11-28-inkling/models.json)) |
| Strata | ling-3.2-air | SQ-96 | 86.8 | Strata 的量化（另一模型 Ling-3.2-Air，唯一的构建） | 无记录 ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | Compact | 33.3 | Strata 的量化（另一模型 Qwen4-35B-A3B，最小，含 PLE-Q8_0 表） | [strata-engine/Qwen4-35B-A3B-Strata @ `e41f363`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/e41f3637798568c4e0f7844bf14c217bbbe0f69e) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | Balanced | 44.4 | Strata 的量化（另一模型 Qwen4-35B-A3B，中间，含 PLE-Q8_0 表） | [strata-engine/Qwen4-35B-A3B-Strata @ `e41f363`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/e41f3637798568c4e0f7844bf14c217bbbe0f69e) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | Ultra | 49.8 | Strata 的量化（另一模型 Qwen4-35B-A3B，最大，含 PLE-Q8_0 表） | [strata-engine/Qwen4-35B-A3B-Strata @ `e41f363`](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/e41f3637798568c4e0f7844bf14c217bbbe0f69e) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | UD-Q4_K_XL | 36.2 | Unsloth 的量化（另一模型 Qwen4-35B-A3B，Strata 默认的 GGUF） | [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | UD-IQ4_XS | 32.0 | Unsloth 的量化（另一模型 Qwen4-35B-A3B，面向 24 GB 显卡） | [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | UD-IQ3_XXS | 28.7 | Unsloth 的量化（另一模型 Qwen4-35B-A3B，最小的 GGUF） | [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-05-qwen4-ling](../../../published/plain/rtx5090-128g/2026-12-05-qwen4-ling/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-IQ3_S | 38.4 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO，3.50 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `57c1c9f`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/57c1c9fe6aeb68330d48cbe970f17e514896ba88) + [unsloth/Qwen4-35B-A3B-GGUF @ `85a5118`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c) ([2026-12-08-qwen4-gsq](../../../published/plain/rtx5090-128g/2026-12-08-qwen4-gsq/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-IQ3_XXS | 37.3 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO，3.25 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `57c1c9f`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/57c1c9fe6aeb68330d48cbe970f17e514896ba88) ([2026-12-08-qwen4-gsq](../../../published/plain/rtx5090-128g/2026-12-08-qwen4-gsq/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-IQ2_S | 35.1 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO，2.75 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `57c1c9f`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/57c1c9fe6aeb68330d48cbe970f17e514896ba88) ([2026-12-08-qwen4-gsq](../../../published/plain/rtx5090-128g/2026-12-08-qwen4-gsq/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q3_K_XXS | 36.2 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO 的 K-quant，3.00 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q3_K | 38.4 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO 的 K-quant，3.50 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q3_K_XL | 40.5 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO 的 K-quant，4.00 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Strata | qwen4-35b-a3b | GSQ-RCO-Q4_K_S | 42.7 | ISTA-DASLab 的量化（另一模型 Qwen4-35B-A3B，GSQ-RCO 的 K-quant，4.50 bpw） | [ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF @ `fb2076c`](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/tree/fb2076cf859b596140ca665b2f51b4d5ed91568d) ([2026-12-16-kquants](../../../published/plain/rtx5090-128g/2026-12-16-kquants/models.json)) |
| Sync-Strata | melc | Melc-L | 27.0 | Sync-Strata 的量化（另一个模型 Qwen4-35B-A3B，3.0 位，自 Sync-Strata 0.2.0 起；大小为 12.9 GB 的 pack，加上只有该模型读取的 2.6 GB trunk 和 11.5 GB PLE 表） | 无记录 (2026-12-13-sync-0.2.0) |
| Strata | glimmer | GSQ-RCO-IQ2_XS | 11.0 | ISTA-DASLab 的量化（Muse-Glimmer 1.5 30B，GSQ-RCO） | 无记录 ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | GSQ-RCO-IQ2_S | 11.8 | ISTA-DASLab 的量化（Muse-Glimmer 1.5 30B，GSQ-RCO） | 无记录 ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | GSQ-RCO-IQ3_XXS | 12.6 | ISTA-DASLab 的量化（Muse-Glimmer 1.5 30B，GSQ-RCO） | 无记录 ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | GSQ-RCO-IQ3_S | 13.4 | ISTA-DASLab 的量化（Muse-Glimmer 1.5 30B，GSQ-RCO） | 无记录 ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | UD-Q4_K_XL | 15.7 | Unsloth 的量化（Muse-Glimmer 1.5 30B，Dynamic 4-bit） | 无记录 ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |
| Strata | glimmer | NVFP4 | 16.4 | Unsloth 的量化（Muse-Glimmer 1.5 30B，NVFP4） | 无记录 ([2026-12-25-glimmer](../../../published/plain/rtx5090-128g/2026-12-25-glimmer/models.json)) |


## 所有用例的共同条件

- 每个用例测 3 次（seed 1 / 2 / 3）。Tier 0 的基准模型含重新启动共 9 次。standard-v1 整个套件运行 3 次。
- 使用专用 profile 和端口，指定 `--vision off --parallel 1 --tune skip`。默认将 drafter 固定为 MTP，有专用 drafter 的模型按目录设置（Hy4-Flash 用 DFly2，Hy4.1-Flash 用 DFly2.1）。Tier 1 还对支持 DFlash2 的模型测量使用它时的 decode。Tier 5 包含不使用 drafter 的测试。表中启动选项只列出各模型相对其基准条件的变化。
- 同一“启动会话”的用例在一次引擎启动中连续运行（Tier 1、2、3、4a 的 128K 共用一个会话）。记录运行顺序。
- sampling（temperature 以外）：每次都显式指定 top_p 0.95 / top_k 20 / min_p 0 / presence_penalty 0 / repetition_penalty 1.0（仅 Tier 0 的作者条件例外）。
- thinking 每次都显式指定。不指定时，会依次用 Web 界面共享的 Chat 设置 → 启动 config 的值填充（`serve/server.py` 的 effort_default）。
  - off（effort none）：`"reasoning_effort": "none"` 和 `"chat_template_kwargs": {"enable_thinking": false}`
  - on（effort high）：`"reasoning_effort": "xhigh"` 和 `"chat_template_kwargs": {"enable_thinking": true}`，并显式指定 `reasoning_budget_tokens`（输出 cap 的 3/4；cap ≥ 1,024 且省略 budget 时，Strata 的 answer_room 会自动填入相同的值）
  - standard-v1（Tier 2）保持官方设置（xhigh，budget 0）。cap 2,048 的 sanity 中 answer_room 会在 1,536 处结束思考，这一点会记录下来
  - 每个会话开始时保存 `GET /settings`（共享设置应为空）和 `GET /config`，并用 prompt token 数确认 effort 的提示已加入
- 每个会话开始时做 1 次 warm-up（不计入次数）。每个请求带唯一 ID，以免复用 prefix cache（Tier 4 从第 2 题起有意复用）。
- OOM、启动失败、超时、skip 也作为结果保留。


<details><summary>编程用例的成果存放位置</summary>

Tier 0、3 的编程任务是“帆船停靠港口”的场景（英文提示，场景只给出标题，要求以 3D 体素艺术、用单个 HTML 文件回答；全文见 prompts/coding-harbor.json）。无论每个用例的输出形式如何，都按以下结构展开：

```
<run-id>/cases/<case id>/artifact/
  response.md     最终回答全文（thinking 在 requests.jsonl 中）
  files/          从代码块中取出的文件（写了文件名就用该名称，否则用各语言的默认名）
  manifest.json   取出的文件、命名方式、形式（单个 HTML / 需要服务器 / 其他）、有无 README、运行方法
  screenshot.png  仅当能以单个 HTML 或静态服务器打开时。在 headless Chrome 中让页面运行 10 秒后截图
  console.txt     当时的错误（未捕获的异常、console.error、加载失败）；manifest 的 screenshot 还记录是否画出了内容（几乎一种颜色或没有轮廓则为空白）以及页面是否卡死
```

3 次的结果在 `artifact/` 下按 seed 分文件夹（`seed-1/` 等）。

</details>


<details><summary>预估的前提（rtx5090-128g 首次测量的中位数；其他环境在 env.json 的 assume 中覆盖）</summary>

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
