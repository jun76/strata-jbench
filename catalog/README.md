# catalog/ — what jbench can measure, as data

The plan builder and the runner read these files instead of naming models in code. Adding a base model or a build is an
edit here; `python3 -I scripts/catalog.py` lists the catalog and reports what is wrong in it, and
`python3 -I scripts/build_cases.py` then shows the plan it gives.

## models/<base>.json

One file per base model. What is said at the top holds for every build of it.

| Key | What it is |
| --- | --- |
| `base` | The id (the file's name) |
| `order` | Where it comes on the pages and in the lists (ascending) |
| `label` | Its name for readers |
| `tokenizer` | Builds with the same tokenizer are fed the same number of tokens by a fixture, so their tok/s compare directly; across tokenizers they are a reference only |
| `trained_context` | The trained length in tokens. Past it Strata uses YaRN, and the long-context cases are marked as the extended range |
| `max_context` | The longest context its engine takes (`null`: no limit of its own). Longer cases are not made |
| `thinking` | `false`: served with thinking off only. Its thinking-on cases are not made and the coding task is asked with thinking off |
| `lineup` | `main` or `other`. The representatives of the long-context and launch-option cases (the largest, the smallest) are picked among the `main` builds; an `other` base model still gets its own largest build there |
| `drafter` | `{"pin": "mtp", "also": {"dflash2": [families]}}`: the runner pins this drafter at launch, and the families listed are measured once more with the other one. `{"builtin": "dfly2", "label": "DFly2", "reports_counts": false}`: the model has a drafter of its own, the runner pins no MTP layer and checks that the engine started with it (`--draft <builtin>`); `"launch": [...]` is what the launch adds where Strata would not turn it on by itself (Inkling-2-Mini: `--drafting dflash2`); `reports_counts: false` when the engine's responses carry no draft counts (no acceptance rate) |
| `long` | `"all"`: every build of the family reads Tiers 4b and 4c's long documents (up to `max_context`), not only the representatives the plan picks (Muse-Glimmer 1.5 30B, from 2026-12-25) |
| `long_fixtures` | a name: Tiers 4b and 4c send `long-<length>-<name>`, the same documents cut with the family's own tokenizer (`scripts/build_fixtures.py --long-for <name>`), where the default ones, counted with Qwen3.8's, do not fit |
| `strata_family` | The family name used by the CLI, install configs and model directory when Strata puts several generations under one name. The catalog family still identifies the cases and results. |
| `shared_files` | Files used by all pinned builds of this base at the same repository and revision as the main file. Each entry gives its engine `flag`, `file` name, `bytes` and `sha256`. |
| `pack_gb`, `setup_free_gb` | Estimated space for each new pack and minimum free space required by Strata before preparing one. Hy4.1 writes about 3.7 GB per pack and its installer checks for 40 GB free. |
| `builds` | The builds, in page order |

A build:

| Key | What it is |
| --- | --- |
| `family`, `model` | Strata's names (`strata launch --family F --model M`). They are the case ids and the folders. A family belongs to one base model |
| `size_gb` | The download's size (GB), for the size classes of the estimates and for picking representatives |
| `role` | One line on what it is, in Japanese (its English and Chinese are in `scripts/i18n.py` `TR`) |
| `derivative` | `true` for a fine-tune or a pruned version: not a quantization of the original weights, so it is outside the official profile of standard-v1 and never a representative while another build is there |
| `display` | The name on the pages where the plain name would mislead (Unsloth's sets before and after Dynamic v3.1 share names) |
| `launch` | Launch words of the build's own, given to `strata launch` and to setup (Qwen4's `--ple q8`) |
| `engine_has` | Words the engine's command line must name for the build, else its cases fail (`setting not applied`) |

Notes on particular builds (kept here, JSON has no comments):

- **Unsloth, Qwen3.8-Flash-Next.** Unsloth re-published its repository on 2026-11-04 as Dynamic v3.1 under the same
  names. Of the sets Strata pinned before (commit 38bb39ee), UD-IQ4_XS and UD-Q4_K_XL were replaced on the Hub then;
  Strata keeps the old UD-Q4_K_XL and calls the new UD-IQ4_XS `UD-IQ4_XS-v31` (another file: 345 of 1224 tensors of
  another type). UD-Q5_K_XL, UD-Q6_K_XL and Q8_0 are the same files still. The v3.1 sets need engine 0.1.57 or later.
- **Hy4-Flash** (Strata 0.2.18 on): its own engine program (strata-hy4). The size is the build's file (Strata's hy4_fit
  footprint is within 0.6 GB of it); the Engram shard every build shares (67.6 GB) is a lookup table read as needed and
  is not counted.
- **Hy4.1-Flash** (Strata 0.2.46): ISTA-DASLab's [GSQ-RCO GGUF builds](https://huggingface.co/ISTA-DASLab/Hy4.1-flash-GSQ-RCO-GGUF/tree/d889a8ef40bc02a08db0719920607c095de81541).
  jbench uses `hy4.1-flash` for the cases and a separate launch preset per build. Strata uses `hy4-flash`
  for both generations. Put the four GGUF files, the shared BF16 Engram (126.7 GB) and the Q8 DFly2.1 (0.91 GB)
  in `<data_dir>/models/hy4-flash/`, each with a verified `.done` mark. The six files take 353.7 GB together.
  The optional vision file adds 0.78 GB. Tests run with vision off. The size column counts the main file alone.
  Launch uses `--drafting dfly --dfly-model FILE --engram FILE`. Control 0.1.98 accepts a plan without the
  DFly file path but requires it when starting an installed build. On CUDA the engine line must show `--draft dfly`, the pinned `--native`,
  `--engram` and `--draft-model` files and the requested `--context`. The long documents use the pack's
  `hy_v4` pre-tokenizer (`scripts/build_fixtures.py --long-for hy4.1` with the Q3_K_S pack installed).
- **Inkling-2-Mini** (Strata 0.2.19 on): its own engine program (strata-inkling), Strata's `.strata` v1.1 builds. The
  size is the build's file (Strata's inkling_fit footprint is the same).
  Since Strata 0.2.23 its only drafter is DFlash 2 (`dflash2.safetensors` beside the model: Strata's pre-quantized copy,
  551,600,700 bytes; DSpark is gone), and Strata's default is a probe that turns it on only where it gains, so the
  launch asks for it (`"launch"`). The same release replaced SQ-20's file (`Inkling-2-Mini-SQv2-20.strata`, the 16 KiB
  layout) under the same name: here it is `SQ-20-v2`, and the SQ-20 of 0.2.22 and before is no longer a build of the
  catalog (its results are in the snapshots of the runs that measured it). The GSQ-RCO builds are ISTA-DASLab's GGUF
  files: Strata offers IQ3_S; IQ3_XXS, Q2_K_XL and IQ2_S are run as Strata's custom builds with IQ3_S's settings.
- **Ling-3.2-Air** (Strata 0.2.25 on): its own engine program (strata-ling32), one build, SQ-96 (`.strata` v1.1).
  The Hub holds it in two parts (`.part-aa`, `.part-ab`, joined in order into `Ling-3.2-Air-SQ-96.strata`, the file
  Strata pins: `"parts"`). Its drafter is the MTP sidecar `Ling-3.2-Air-MTP.strata` beside it; Strata's default is
  `--mtp auto` (the engine decides by the card's experts and the link), so the launch forces it (`--mtp on`) and the
  runner looks for `--spec mtp` on the engine's command line (`"engine"`). Thinking is off by default in Strata;
  every request states it.
- **Qwen4-35B-A3B** (Strata 0.2.26 on): two kinds of build in one family, all in `<models>/qwen4-35b-a3b`. Strata's own
  `.strata` builds (Compact, Balanced, Ultra; engine strata-q4-lite) read a PLE n-gram table beside the model: Strata
  picks Q8_0 (21.8 GB) by itself where the RAM holds it and Q4 elsewhere, so the catalog pins it (`"launch": ["--ple",
  "q8"]`, also given to setup) and the runner checks that the engine's command line names the table (`"engine_has"`).
  The size is the model file and that table. Unsloth's GGUF quants (UD-Q4_K_XL, UD-IQ4_XS, UD-IQ3_XXS; the qwen4exp
  engine) carry the table in their shard 2, the same bytes in every quant; their MTP drafter is built at install from
  Qwen's own MTP layer. Both kinds have the MTP drafter (`--mtp on`; the engine line shows `--mtp`). Strata's builds
  take up to 512K of context, the GGUF builds 1M (`max_context` 512K for the family).

- **Muse-Glimmer 1.5 30B** (Strata 0.2.40): four ISTA-DASLab GSQ-RCO builds in `<models>/glimmer`.
  Their shared DFlash 2 file (`drafter.sidecar`) is in the same repository, at its own revision (`sidecar.revision`: ISTA
  replaced the file on 2026-12-23; Strata 0.2.41 still pins the earlier 1.65 GB one, and runs before 2026-12-24 measured it).
  Both files need a verified `.done` mark. Strata selects the drafter with `--mtp on` and the engine
  receives `--draft FILE`. Vision is off for these cases.
  Unsloth's UD-Q4_K_XL and NVFP4 are listed too, pinned as `strata_control/glimmer_family.py` pins them, with the same
  drafter file. The picture reader (mmproj) is kept out of the folder, or setup puts it into the run config.
  The model has no way to turn thinking off: Strata maps `none` to `low`, so the thinking-off cases may think a little.

Where a property belongs to the pair of an engine and a model rather than to the model (the drafter, today), it will
move to the engine's entry when engines get a catalog of their own.

## engines/<engine>.json

One managed engine per checkout. The branch fixes the engine and its builds.

The engine ID in saved settings must match this entry.

| Key | What it is |
| --- | --- |
| `id`, `order`, `label`, `source` | The id (the file's name), its place on the pages, its name, where it comes from |
| `adapter` | The module in `scripts/engines/` that drives it: `strata_cli` (Strata's CLI), `sync_cli` (Sync-Strata's launcher) |
| `managed` | `true`: jbench starts and stops it and checks what it asked for. `false`: attach only; the results say so and are never mixed with the others |
| `steps` | The Tiers it is asked (`null`: all). Another engine than Strata gets none of Strata's launch options (the DFlash2 launches, Tier 5) |
| `max_context` | The longest context it takes (`null`: no limit of its own) |
| `tracks` | How it can be set, with each track's settings: `exact` (approximations that change the output off), `default` (as it comes), `custom` |
| `approximations` | The options that trade quality for speed, with their `exact` and `default` values, for readers |
| `pin` | The release jbench fetches for itself: version, archive (URL, bytes, SHA-256), the installer's arguments |
| `about` | One paragraph for readers, in Japanese, English and Chinese |

A build names the engines that run it with `"engines": [...]` in `models/<base>.json` (Strata where it says nothing).

A build with `"own"` is a file Strata's setup does not list, of a model it does (Gyro-S v2: the same name, size and
tensor types as Gyro-S, other expert weights). jbench keeps the file, a pack built from it and a run config in a
folder of its own, and starts the model Strata knows (`"as"`) with `STRATA_INSTALL_DIR` pointing there, so Strata's
saved run configs and the known model's files stay as they are (`scripts/own_build.py`: `prepare`, and the state on
this PC). `"repo"`, `"revision"`, `"file"` and `"sha256"` say where the file comes from.

A build with `"pinned"` has its main file pinned by the catalog (`"repo"`, `"revision"`, `"file"`, `"bytes"`, `"sha256"`).
The runner records this file and its pinned companions directly in `models.json`. Strata's source checkout is not asked
about them, so they are absent from `downloads/manifest.json`. With nothing else it is a build Strata lists under the same name,
its file in Strata's own folder for the family with its finish mark (`<file>.done`: `sha256 <hash>`). With `"as"` it is
a build Strata lists under another name (`SQ-20-v2`: Strata's `SQ-20`). With `"custom": {"base", "group"}` it is a file
Strata does not list, run as one of Strata's custom builds (0.2.23 on): every launch names the file where it is
(`--model-path`, in the folder `tools/provision.json` records for `group`) and the build (`--custom-label`), with the
settings of `base`; Strata writes a run config of its own for it (`strata-<family>-custom-<slug>.json`) and never
copies the file. For all of them the runner fails a launch whose engine was not started on the pinned file
(`scripts/own_build.py` lists them and their state on this PC).

## tasks.json

`tasks`: what a run can do, by name. A task is tied to the plan's cases by `match` (`step`: the Tiers it covers;
`fixture_prefix`: the fixtures within them), so every case belongs to exactly one task (`scripts/catalog.py` checks the
plans on this PC). `label`, `question` (what it answers) and `sends` (what is sent, in plain words) are for readers, in
Japanese, English and Chinese. `metrics` are the metrics it gives (ids of metrics.json), `headline` its headline number,
`models` which models get it (`all`, `representatives`, `reference`), `engines` / `drivers` where it is limited to some.

`presets`: bundles of tasks. An entry may narrow a task with `only` (a case's field -> the values kept): `quick` keeps
just the cases the headline numbers are read from.

## metrics.json

`metrics`: every metric in one line: its unit, which way is better, and where the number comes from (`engine`: the
engine's own timings in the response; `client`: the runner's clock; `judge`: a check of the answer or the page;
`runner`, `proxy`: the runner's and the recording proxy's records).

`headlines`: the numbers shown first and compared across environments. Each is one metric of one task under one fixed
condition (`where`: a case's fields), never a summary over several kinds of cases, so that it can be said in one line.
