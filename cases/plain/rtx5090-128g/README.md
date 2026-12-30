[日本語](README.md) · [English](README.en.md) · [中文](README.zh.md)

[← 環境の一覧](../../README.md)

# Strata ベンチ ケース一覧: GeForce RTX 5090 · 128 GB RAM

**部門: プレーン（ハーネスなし）** — モデルとエンジンそのものの性能。エージェント用のハーネスは通さず、sync up --api-only で立てたエンジンの OpenAI 互換 API（/v1/chat/completions）をランナーが直接呼ぶ。tool call は使わない。 [部門の一覧](../../../divisions/README.md)

Tier ごとにケースの表がある（1行が1ケース）。全パラメータと結果は Tier ごとの CSV（tier-<Tier>.csv）。エビデンス列の RUN_ID は、そのケースの記録（summary.json、送ったリクエスト、応答、成果物）のフォルダ。生成: `scripts/build_cases.py`。

## 実行環境

| | |
| --- | --- |
| GPU | NVIDIA GeForce RTX 5090 (32 GB, PCIe 5.0 x16) · driver 580.196.07 / CUDA 13.0 · 電力上限 500 W（既定 575 W） |
| CPU | Intel Core i7-14700 · 20 コア / 28 スレッド、最大 5.4 GHz · governor powersave · PL1 65 W / PL2 219 W |
| メモリ | 128 GB（DDR5-5600 64 GB × 2、2 チャネル。OS から見えるのは 123.2 GiB） |
| マザーボード | MSI Z790 GAMING PLUS WIFI (MS-7E06) |
| モデルの置き場所 | Fanxiang S880E 2TB (NVMe) |
| OS | Ubuntu 26.10 (Linux 7.3.0-15-generic) |
| 推論エンジン | Sync-Strata 0.2.0 |

Strata のデスクトップアプリは使っていない。CLI の <code>strata launch --no-tui</code> でエンジンを専用ポート（18600）に起動し、OpenAI 互換の HTTP API（<code>POST /v1/chat/completions</code>、ストリーミング）を <code>scripts/bench_runner.py</code> から直接呼んで測る。Tier 2 だけは Strata 同梱のベンチ <code>strata bench run --suite standard-v1</code> を同じエンジンに向けて実行する。

環境 <code>rtx5090-128g</code> · RUN_ID 2026-12-13-sync-0.2.0 の記録（machine.json）

## 概要

- ケース: 145
- 本計測リクエスト: 435
- エンジン起動: 10
- 見積もり: 2 時間
- 基準モデル: – （env.json の ref、なければ Strata がこの RAM + VRAM に勧めるモデル）
- 完了: 145
- 失敗: 0


## Tier ごとの内訳

| Tier | 内容 | モデル | ケース | リクエスト | 見積 h | 完了 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [1](tier-1.md) | 全モデルの基礎速度（decode 5種 × temperature 3水準、prefill 4K / 32K / 128K）。decode は DFlash2 対応のモデルで DFlash2 でも測る | 5 | 90 | 270 | 0.3 | 90 |
| [3](tier-3.md) | 推論エフォート none / high × 4問、コーディング（帆船）は high のみ（全モデル） | 5 | 45 | 135 | 1.7 | 45 |
| [4a](tier-4a.md) | 容量の確保コスト（128K / 256K / 1M に同じ 4K 入力） | 5 | 10 | 30 | 0.1 | 10 |


## モデル

| エンジン | family | model | GB | 種別 | 測った版（リポジトリ @ コミット、RUN_ID の models.json） |
| --- | --- | --- | ---: | --- | --- |
| Sync-Strata | sync | Sync-XS | 24.1 | Sync-Strata の量子化 (RAM 24 GB 以下向け) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-S | 28.1 | Sync-Strata の量子化 (RAM 32 GB 向け) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-M | 34.6 | Sync-Strata の量子化 (RAM 48 GB 以上向け) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | sync | Sync-L | 47.6 | Sync-Strata の量子化 (最大、Sync-Strata 0.2.0 から) | 記録なし (2026-12-13-sync-0.2.0) |
| Sync-Strata | melc | Melc-L | 27.0 | Sync-Strata の量子化 (別モデル Qwen4-35B-A3B、3.0 ビット、Sync-Strata 0.2.0 から。大きさは pack 12.9 GB と、このモデルだけが読む trunk 2.6 GB・PLE 表 11.5 GB) | 記録なし (2026-12-13-sync-0.2.0) |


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
