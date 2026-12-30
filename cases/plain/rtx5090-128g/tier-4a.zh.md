[日本語](tier-4a.md) · [English](tier-4a.en.md) · [中文](tier-4a.zh.md)

[← 用例一览](README.zh.md)

# Tier 4a: 预留上下文的代价（128K / 256K / 1M 下相同的 4K 输入）

GeForce RTX 5090 · 128 GB RAM · 10 个用例 / 30 个请求。其他参数（输入内容、测量内容、备注、seed、timeout、启动会话）见 [tier-4a.csv](tier-4a.csv)。

| 状态 | case id | model | context | 配置 | 启动选项（相对默认） | fixture | effort | temp | 并发 | 输入 token | 输出 cap | 次数 | 结果 | 证据 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| done | `T4a-sync-Sync-XS-ctxcost-128K` | sync Sync-XS | 128K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 5935.3 / decode 303.4 / TTFT ms 705.0 / 接受率 0.626 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-XS-ctxcost-128K/) |
| done | `T4a-sync-Sync-XS-ctxcost-256K` | sync Sync-XS | 256K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 6001.2 / decode 301.8 / TTFT ms 700.9 / 接受率 0.649 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-XS-ctxcost-256K/) |
| done | `T4a-sync-Sync-S-ctxcost-128K` | sync Sync-S | 128K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 5861.0 / decode 260.3 / TTFT ms 717.1 / 接受率 0.666 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-S-ctxcost-128K/) |
| done | `T4a-sync-Sync-S-ctxcost-256K` | sync Sync-S | 256K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 5926.1 / decode 241.0 / TTFT ms 710.6 / 接受率 0.603 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-S-ctxcost-256K/) |
| done | `T4a-sync-Sync-M-ctxcost-128K` | sync Sync-M | 128K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 5267.3 / decode 227.9 / TTFT ms 796.6 / 接受率 0.62 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-M-ctxcost-128K/) |
| done | `T4a-sync-Sync-M-ctxcost-256K` | sync Sync-M | 256K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 5228.5 / decode 237.0 / TTFT ms 802.8 / 接受率 0.653 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-M-ctxcost-256K/) |
| done | `T4a-sync-Sync-L-ctxcost-128K` | sync Sync-L | 128K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 3534.1 / decode 213.6 / TTFT ms 1180.2 / 接受率 0.662 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-L-ctxcost-128K/) |
| done | `T4a-sync-Sync-L-ctxcost-256K` | sync Sync-L | 256K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 3501.8 / decode 204.1 / TTFT ms 1191.1 / 接受率 0.628 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-sync-Sync-L-ctxcost-256K/) |
| done | `T4a-melc-Melc-L-ctxcost-128K` | melc Melc-L | 128K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 10014.6 / decode 415.2 / TTFT ms 424.5 / 接受率 0.686 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-melc-Melc-L-ctxcost-128K/) |
| done | `T4a-melc-Melc-L-ctxcost-256K` | melc Melc-L | 256K | baseline |  | ctxcost-4k | none | 0.7 | 1 | 4,096 | 512 | 3 | prefill 9920.6 / decode 397.4 / TTFT ms 429.5 / 接受率 0.684 | [2026-12-13-sync-0.2.0](../../../published/plain/rtx5090-128g/2026-12-13-sync-0.2.0/cases/T4a-melc-Melc-L-ctxcost-256K/) |
