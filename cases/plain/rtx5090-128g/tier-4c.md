[日本語](tier-4c.md) · [English](tier-4c.en.md) · [中文](tier-4c.zh.md)

[← ケース一覧](README.md)

# Tier 4c: 拡張範囲の長文（512K / 1M。基準モデル、最小と最大のモデル）

GeForce RTX 5090 · 128 GB RAM · 72 ケース / 216 リクエスト。ほかのパラメータ（入力の内容、見るもの、備考、seed、timeout、起動セッション）は [tier-4c.csv](tier-4c.csv)。

| 状態 | case id | model | context | 設定 | 起動オプションの差分 | fixture | effort | temp | 並列 | 入力 token | 出力 cap | 回数 | 結果 | エビデンス |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| done | `T4c-qwen-IQ3_S-long-512K-q-d10` | qwen IQ3_S | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 6467.1 / decode 116.6 / TTFT ms 81122.9 / 採用率 0.25 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-512K-q-d10/) |
| done | `T4c-qwen-IQ3_S-long-512K-q-d50` | qwen IQ3_S | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4768.7 / decode 135.8 / TTFT ms 7036.0 / 採用率 0.576 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-512K-q-d50/) |
| done | `T4c-qwen-IQ3_S-long-512K-q-d90` | qwen IQ3_S | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4805.5 / decode 133.1 / TTFT ms 6986.7 / 採用率 0.367 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-512K-q-d90/) |
| done | `T4c-qwen-IQ3_S-long-512K-q-multi` | qwen IQ3_S | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4778.4 / decode 139.5 / TTFT ms 7025.5 / 採用率 0.772 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-512K-q-multi/) |
| done | `T4c-qwen-IQ3_S-long-1M-q-d10` | qwen IQ3_S | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 4863.1 / decode 96.8 / TTFT ms 215797.7 / 採用率 0.672 / 正答 1/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-1M-q-d10/) |
| done | `T4c-qwen-IQ3_S-long-1M-q-d50` | qwen IQ3_S | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3114.6 / decode 101.3 / TTFT ms 10859.1 / 採用率 0.478 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-1M-q-d50/) |
| done | `T4c-qwen-IQ3_S-long-1M-q-d90` | qwen IQ3_S | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3116.1 / decode 118.7 / TTFT ms 10859.1 / 採用率 0.679 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-1M-q-d90/) |
| done | `T4c-qwen-IQ3_S-long-1M-q-multi` | qwen IQ3_S | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3120.0 / decode 146.6 / TTFT ms 10852.1 / 採用率 0.733 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-qwen-IQ3_S-long-1M-q-multi/) |
| done | `T4c-gyro-Gyro-S-long-512K-q-d10` | gyro Gyro-S (v1) | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 6479.3 / decode 230.5 / TTFT ms 80972.4 / 採用率 0.882 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-512K-q-d10/) |
| done | `T4c-gyro-Gyro-S-long-512K-q-d50` | gyro Gyro-S (v1) | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4805.1 / decode 250.8 / TTFT ms 6985.0 / 採用率 0.833 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-512K-q-d50/) |
| done | `T4c-gyro-Gyro-S-long-512K-q-d90` | gyro Gyro-S (v1) | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4813.9 / decode 186.5 / TTFT ms 6973.5 / 採用率 0.545 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-512K-q-d90/) |
| done | `T4c-gyro-Gyro-S-long-512K-q-multi` | gyro Gyro-S (v1) | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4814.2 / decode 223.4 / TTFT ms 6981.9 / 採用率 0.694 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-512K-q-multi/) |
| done | `T4c-gyro-Gyro-S-long-1M-q-d10` | gyro Gyro-S (v1) | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 4866.5 / decode 123.3 / TTFT ms 215645.2 / 採用率 0.652 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-1M-q-d10/) |
| done | `T4c-gyro-Gyro-S-long-1M-q-d50` | gyro Gyro-S (v1) | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3120.8 / decode 136.7 / TTFT ms 10844.8 / 採用率 0.682 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-1M-q-d50/) |
| done | `T4c-gyro-Gyro-S-long-1M-q-d90` | gyro Gyro-S (v1) | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3122.8 / decode 131.8 / TTFT ms 10829.5 / 採用率 0.601 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-1M-q-d90/) |
| done | `T4c-gyro-Gyro-S-long-1M-q-multi` | gyro Gyro-S (v1) | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3123.8 / decode 173.1 / TTFT ms 10836.9 / 採用率 0.806 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-gyro-Gyro-S-long-1M-q-multi/) |
| done | `T4c-nvfp4-NVFP4-long-512K-q-d10` | nvfp4 NVFP4 | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 3503.0 / decode 128.4 / TTFT ms 149617.4 / 採用率 0.619 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-512K-q-d10/) |
| done | `T4c-nvfp4-NVFP4-long-512K-q-d50` | nvfp4 NVFP4 | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4703.7 / decode 179.8 / TTFT ms 7131.2 / 採用率 0.75 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-512K-q-d50/) |
| done | `T4c-nvfp4-NVFP4-long-512K-q-d90` | nvfp4 NVFP4 | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4941.1 / decode 167.7 / TTFT ms 6814.1 / 採用率 0.727 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-512K-q-d90/) |
| done | `T4c-nvfp4-NVFP4-long-512K-q-multi` | nvfp4 NVFP4 | 512K (YaRN 2) | baseline |  | long-512K | none | 0.7 | 1 | 524,288 | 512 | 3 | prefill 4935.5 / decode 146.2 / TTFT ms 6819.6 / 採用率 0.749 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-512K-q-multi/) |
| done | `T4c-nvfp4-NVFP4-long-1M-q-d10` | nvfp4 NVFP4 | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3101.6 / decode 96.9 / TTFT ms 338159.0 / 採用率 0.522 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-1M-q-d10/) |
| done | `T4c-nvfp4-NVFP4-long-1M-q-d50` | nvfp4 NVFP4 | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3024.4 / decode 93.3 / TTFT ms 11177.9 / 採用率 0.492 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-1M-q-d50/) |
| done | `T4c-nvfp4-NVFP4-long-1M-q-d90` | nvfp4 NVFP4 | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3152.2 / decode 110.5 / TTFT ms 10738.7 / 採用率 0.667 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-1M-q-d90/) |
| done | `T4c-nvfp4-NVFP4-long-1M-q-multi` | nvfp4 NVFP4 | 1M (YaRN 4) | baseline |  | long-1M | none | 0.7 | 1 | 1,048,576 | 512 | 3 | prefill 3156.4 / decode 111.9 / TTFT ms 10725.6 / 採用率 0.753 / 正答 3/3 | [2026-11-25-main](../../../published/plain/rtx5090-128g/2026-11-25-main/cases/T4c-nvfp4-NVFP4-long-1M-q-multi/) |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-512K-q-d10` | glimmer GSQ-RCO-IQ2_XS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-512K-q-d50` | glimmer GSQ-RCO-IQ2_XS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-512K-q-d90` | glimmer GSQ-RCO-IQ2_XS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-512K-q-multi` | glimmer GSQ-RCO-IQ2_XS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-1M-q-d10` | glimmer GSQ-RCO-IQ2_XS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-1M-q-d50` | glimmer GSQ-RCO-IQ2_XS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-1M-q-d90` | glimmer GSQ-RCO-IQ2_XS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_XS-long-1M-q-multi` | glimmer GSQ-RCO-IQ2_XS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-512K-q-d10` | glimmer GSQ-RCO-IQ2_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-512K-q-d50` | glimmer GSQ-RCO-IQ2_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-512K-q-d90` | glimmer GSQ-RCO-IQ2_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-512K-q-multi` | glimmer GSQ-RCO-IQ2_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-1M-q-d10` | glimmer GSQ-RCO-IQ2_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-1M-q-d50` | glimmer GSQ-RCO-IQ2_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-1M-q-d90` | glimmer GSQ-RCO-IQ2_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ2_S-long-1M-q-multi` | glimmer GSQ-RCO-IQ2_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-512K-q-d10` | glimmer GSQ-RCO-IQ3_XXS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-512K-q-d50` | glimmer GSQ-RCO-IQ3_XXS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-512K-q-d90` | glimmer GSQ-RCO-IQ3_XXS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-512K-q-multi` | glimmer GSQ-RCO-IQ3_XXS | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-1M-q-d10` | glimmer GSQ-RCO-IQ3_XXS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-1M-q-d50` | glimmer GSQ-RCO-IQ3_XXS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-1M-q-d90` | glimmer GSQ-RCO-IQ3_XXS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_XXS-long-1M-q-multi` | glimmer GSQ-RCO-IQ3_XXS | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-512K-q-d10` | glimmer GSQ-RCO-IQ3_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-512K-q-d50` | glimmer GSQ-RCO-IQ3_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-512K-q-d90` | glimmer GSQ-RCO-IQ3_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-512K-q-multi` | glimmer GSQ-RCO-IQ3_S | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-1M-q-d10` | glimmer GSQ-RCO-IQ3_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-1M-q-d50` | glimmer GSQ-RCO-IQ3_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-1M-q-d90` | glimmer GSQ-RCO-IQ3_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-GSQ-RCO-IQ3_S-long-1M-q-multi` | glimmer GSQ-RCO-IQ3_S | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-512K-q-d10` | glimmer UD-Q4_K_XL | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-512K-q-d50` | glimmer UD-Q4_K_XL | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-512K-q-d90` | glimmer UD-Q4_K_XL | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-512K-q-multi` | glimmer UD-Q4_K_XL | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-1M-q-d10` | glimmer UD-Q4_K_XL | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-1M-q-d50` | glimmer UD-Q4_K_XL | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-1M-q-d90` | glimmer UD-Q4_K_XL | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-UD-Q4_K_XL-long-1M-q-multi` | glimmer UD-Q4_K_XL | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-512K-q-d10` | glimmer NVFP4 | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-512K-q-d50` | glimmer NVFP4 | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-512K-q-d90` | glimmer NVFP4 | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-512K-q-multi` | glimmer NVFP4 | 512K | baseline |  | long-512K-glimmer | none | 0.7 | 1 | 524,288 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-1M-q-d10` | glimmer NVFP4 | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-1M-q-d50` | glimmer NVFP4 | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-1M-q-d90` | glimmer NVFP4 | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
| planned | `T4c-glimmer-NVFP4-long-1M-q-multi` | glimmer NVFP4 | 1M | baseline |  | long-1M-glimmer | none | 0.7 | 1 | 1,048,576 | 512 | 3 |  |  |
