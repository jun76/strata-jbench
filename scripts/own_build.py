"""Builds jbench keeps the files of itself: a model file Strata's setup does not list (catalog/models/, "own").

Strata starts a model from its run config (install/strata-<tag>.json). A build with "own" in the catalog is another
file of a model Strata knows (Gyro-S v2: the same name, size and tensor types as Gyro-S, other expert weights), so
Strata is told to start the model it knows ("as") with STRATA_INSTALL_DIR pointing at a folder of jbench's own
(tools/strata-install/<install>/, not in Git) whose run config names jbench's file and a pack built from it. Strata's
saved run configs and the files of the model it knows are never touched, and both can be measured side by side.

    "own": {"as": ["gyro", "Gyro-S"], "install": "gyro-s-v2", "repo": "...", "revision": "...", "file": "...", "sha256": "..."}

    python3 -I scripts/own_build.py                          # every such build and its state on this PC
    python3 -I scripts/own_build.py prepare gyro Gyro-S-v2   # the pack and the run config (the file is fetched first:
                                                             # hf download, then provision.py set-models <install>)

prepare needs the run config Strata wrote for the model it knows ("as": installed on this PC) and writes nothing
outside the folder of the file and tools/strata-install/. After each launch the runner checks that the engine's
command line names jbench's file: a launch that ran Strata's setup would write the known model's paths back.

A build with "pinned" has its main file pinned by the catalog (repo, revision, file, bytes, sha256). The base model
may also pin companion files beside it (shared_files or drafter.sidecar). Three kinds of main file:

    "pinned": {...}                      a build Strata lists under the same name (GSQ-RCO-IQ3_S): the file is in
                                         Strata's own folder for the family, with its finish mark
    "pinned": {"as": "SQ-20", ...}       a build Strata lists under another name (SQ-20-v2: Strata 0.2.23 calls the new
                                         file SQ-20 as it called the old one); launched and installed under Strata's name
    "pinned": {"custom": {"base": "GSQ-RCO-IQ3_S", "group": "<provision models group>"}, ...}
                                         a file Strata does not list, run as one of Strata's custom builds (0.2.23 on):
                                         every launch names it (--model-path FILE --custom-label <model>) with the
                                         settings of "base"; Strata writes a run config of its own for it
                                         (strata-<family>-custom-<slug>.json) and never copies the file

For all three the runner checks that the engine was started on the pinned file.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import catalog  # noqa: E402
import provision  # noqa: E402

INSTALLS = ROOT / 'tools' / 'strata-install'
STRATA_INSTALL = Path.home() / '.local/share/strata/install'
CONTROL = Path.home() / '.local/share/strata/components/control'


def own(fam, model):
    """The build's "own" record, or None for a build Strata's setup lists."""
    for base in catalog.load():
        for e in base['builds']:
            if (e['family'], e['model']) == (fam, model):
                return e.get('own')
    return None


def builds():
    return [(f, m) for f, m, *_ in catalog.builds() if own(f, m)]


def pinned(fam, model):
    """The build's "pinned" record (one file the catalog pins), or None."""
    for base in catalog.load():
        for e in base['builds']:
            if (e['family'], e['model']) == (fam, model):
                return e.get('pinned')
    return None


def custom(fam, model):
    """The "custom" part of a pinned build Strata does not list ({"base", "group"}), or None."""
    return (pinned(fam, model) or {}).get('custom')


def slug(text):
    """Strata's slug of a custom build's name (strata_control/custom_models.py)."""
    return re.sub(r'-{2,}', '-', re.sub(r'[^a-z0-9]+', '-', str(text).lower())).strip('-')[:40] or 'build'


def target(fam, model):
    """(family, model) as Strata knows it."""
    o = own(fam, model)
    if o:
        return tuple(o['as'])
    p = pinned(fam, model) or {}
    # Strata groups different generations under one CLI family (Hy4 and Hy4.1).
    sfam = catalog.by_family().get(fam, {}).get('strata_family', fam)
    return sfam, p.get('as') or (p.get('custom') or {}).get('base') or model


PRESETS = Path.home() / '.config/strata/launch-presets'   # strata_cli/launch/store.py preset_dir (beside the profiles)


def shared_name(fam, model):
    """Another family of the catalog has a build of the same name (any letter case). Strata 0.2.29's `strata launch
    --model M` then goes wrong two ways: it looks M up among the custom builds by name before it looks at --family
    (cmd.py settings_from_args, custom.find: Niko1221/Strata#8781), so Qwen4's GSQ-RCO-IQ2_S became the Inkling custom
    build jbench registered under that name on 2026-11-28; and the launch profile is named from the model and the context
    alone, so two families' builds of one name share it and the second launch is refused (Niko1221/Strata#7911)."""
    low = str(model).lower()
    return any(f != fam and m.lower() == low for f, m, *_ in catalog.builds())


def preset_name(fam, model):
    # Strata normalizes a dot to a hyphen when it opens the preset file.
    return f'jbench-{slug(fam)}-{slug(model)}'


def select_args(fam, model):
    """How a launch (or a launch --plan) names the build: `--family F --model M`, or for a build whose name another family
    shares (shared_name), a launch preset of jbench's own that holds only the family and the model (`--preset P --family
    F`). With no --model the custom builds are not searched, and the preset's name is the launch profile's, so neither
    collision happens. The preset is written here when it is missing or names something else; every other choice is
    given on the command line as for any build. Strata keeps it with the app's profiles (launch-presets/)."""
    sfam, smodel = target(fam, model)
    # A custom build goes through a preset as well: Strata names a launch's saved state from the preset, else from the
    # model and the context (strata_cli/launch/runner.py launch_name_of), and a custom build started with --model <base>
    # gets its base's name (Gyro-L on Gyro-M: gyro-m-128k), which a saved launch of the base refuses ("belongs to
    # ...-gyro-gyro-m", 2026-12-14); the preset's name is the build's own.
    # The default profile of all Hy4.1 GGUF builds is the same, even across quantizations.
    if own(fam, model) or not (fam != sfam or custom(fam, model) or shared_name(fam, model)):
        return ['--family', sfam, '--model', smodel]
    name = preset_name(fam, model)
    path = PRESETS / f'{name}.json'
    try:
        have = json.loads(path.read_text())
    except (OSError, ValueError):
        have = {}
    if (have.get('family'), have.get('model'), have.get('name')) != (sfam, smodel, name):
        PRESETS.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'schema': 'strata.launch/1', 'name': name, 'family': sfam, 'model': smodel},
                                   indent=2) + '\n')
    # a custom build names its base too: with --model-path alone Strata does not know the file's size
    return ['--preset', name, '--family', sfam] + (['--model', smodel] if custom(fam, model) else [])


def build_of_argv(argv):
    """(family, model) of a recorded launch line, either form of select_args."""
    if '--preset' not in argv:
        return argv[argv.index('--family') + 1], argv[argv.index('--model') + 1]
    # Allow older session records that used the dotted family name (e.g. ling-3.2-air).
    p = argv[argv.index('--preset') + 1].replace('.', '-')
    return next(((f, m) for f, m, *_ in catalog.builds() if preset_name(f, m) == p), (argv[argv.index('--family') + 1], None))


def tag(fam, model):
    if custom(fam, model):
        return f'{fam}-custom-{slug(model)}'
    fam, model = target(fam, model)
    return model.lower() if fam == 'qwen' else f'{fam}-{model.lower()}'


def pinned_file(fam, model):
    """Where a pinned build's file is: Strata's own folder for the family, or for a custom build the folder recorded
    for its group (tools/provision.json). None when no folder is recorded."""
    p = pinned(fam, model)
    if not p:
        return None
    if p.get('custom'):
        where = provision.models(p['custom']['group']).get('path')
        return Path(where) / p['file'] if where else None
    import envs
    return envs.strata_models_dir() / target(fam, model)[0] / p['file']


def pinned_files(fam, model):
    """The main file and its companions with absolute paths and source pins, in one place for all disk checks."""
    pin = pinned(fam, model)
    path = pinned_file(fam, model) if pin else None
    if not path:
        return []
    base = catalog.by_family()[fam]
    files = [pin, *base.get('shared_files', [])]
    if sidecar := base['drafter'].get('sidecar'):
        files.append(sidecar)
    return [{'repo': pin['repo'], 'revision': pin['revision'], **item, 'path': str(path.with_name(item['file']))}
            for item in files]


def shared_files(fam, model):
    """Engine flags and paths that must be on the run config and the actual engine command line."""
    if not catalog.by_family().get(fam, {}).get('shared_files'):
        return []
    return [(item['flag'], Path(item['path'])) for item in pinned_files(fam, model) if 'flag' in item]


def pinned_state(fam, model):
    """None when a pinned build's file is on disk as pinned, else what is missing. The SHA-256 is checked when the
    file is fetched (its finish mark, <file>.done, holds it); here the size and the mark."""
    p = pinned(fam, model)
    fetch = f'hf download {p["repo"]} {p["file"]} --revision {p["revision"]} --local-dir DIR'
    if p.get('parts'):   # hosted in parts (Ling-3.2-Air's SQ-96): joined in order into the one file
        fetch = f'hf download {p["repo"]} {" ".join(p["parts"])} --revision {p["revision"]}, then cat them in order into {p["file"]}'
    files = pinned_files(fam, model)
    if not files:
        return f'no folder recorded for it: {fetch}, then python3 -I scripts/provision.py set-models {p["custom"]["group"]} --path DIR'
    for item in files[1:]:
        path = Path(item['path'])
        problem = check_pin(path, item, f'hf download {item["repo"]} {path.name} --revision {item["revision"]} --local-dir DIR')
        if problem:
            return problem
    return check_pin(Path(files[0]['path']), p, fetch)


def check_pin(f, p, fetch):
    if not f.is_file():
        return f'{f} is missing ({fetch}; check its SHA-256 {p["sha256"]} and write "sha256 <hash>" into {f.name}.done)'
    if f.stat().st_size != p['bytes']:
        return f'{f} has {f.stat().st_size} bytes, the pin {p["bytes"]}'
    mark = f.with_name(f.name + '.done')
    if not mark.is_file() or mark.read_text().split()[-1:] != [p['sha256']]:
        return f'{mark} does not say sha256 {p["sha256"]} (sha256sum {f})'
    return None


def expected_file(fam, model):
    """The file the engine has to be started on, for a build with files of jbench's own or a pinned one; else None."""
    return model_file(fam, model) if own(fam, model) else pinned_file(fam, model)


def install_dir(fam, model):
    o = own(fam, model)
    return INSTALLS / o['install'] if o else STRATA_INSTALL


def config_path(fam, model):
    return install_dir(fam, model) / f'strata-{tag(fam, model)}.json'


def env(fam, model):
    """Keep the installed engine across launches, including the preflight smoke test."""
    # Strata can fetch a newer model engine on each launch. Preflight checks the
    # signed feed separately with strata update --check before measuring.
    launch_env = dict(os.environ, STRATA_NO_AUTO_UPDATE='1')
    if own(fam, model):
        launch_env['STRATA_INSTALL_DIR'] = str(install_dir(fam, model))
    return launch_env


def build_entry(fam, model):
    for base in catalog.load():
        for e in base['builds']:
            if (e['family'], e['model']) == (fam, model):
                return e
    return {}


def build_launch(fam, model):
    """The build's own launch words (catalog "launch"): Qwen4-35B-A3B's .strata builds pin --ple q8, the PLE table Strata
    picks by itself where the RAM holds it, so that a launch never falls back to q4 unnoticed. install_configs passes them
    to setup too."""
    return list(build_entry(fam, model).get('launch') or [])


def engine_has(fam, model):
    """What the engine's command line must name for this build (catalog "engine_has"): the PLE-Q8_0 table above."""
    return list(build_entry(fam, model).get('engine_has') or [])


def launch_extra(fam, model):
    """What a strata launch of this build adds: --model-path, the file to use where it is, and --data-dir, the build's
    data folder (its pack and the link to the drafter). A launch that runs Strata's setup (any context but the one the
    run config was written for) otherwise takes the known model's file: on 2026-11-26 it fetched Gyro-S (58.5 GB) into
    the build's data folder and started that. With --model-path alone the pack is built again in a folder Strata
    derives from the file's path, where no drafter is."""
    if engram := dict(shared_files(fam, model)).get('--engram'):
        return ['--engram', str(engram)] + build_launch(fam, model)
    if custom(fam, model):   # one of Strata's custom builds: the file where it is, under the build's name
        f = pinned_file(fam, model)
        return ['--model-path', str(f), '--custom-label', model] + build_launch(fam, model) if f else []
    f = model_file(fam, model) if own(fam, model) else None
    return (['--model-path', str(f), '--data-dir', str(data_dir(fam, model))] if f else []) + build_launch(fam, model)


STRATA_SETTINGS = Path.home() / '.config/strata/settings.json'


def saved_data_dir():
    """Strata's saved data folder ("data_dir" in ~/.config/strata/settings.json), or None when it has none."""
    try:
        return json.loads(STRATA_SETTINGS.read_text()).get('data_dir')
    except (OSError, ValueError):
        return None


def restore_data_dir(before):
    """Put Strata's saved data folder back to what it was before a launch with --data-dir: strata launch saves the
    folder it is given as the default for the next start and for the app (it passes setup --set-default-data-dir
    whenever --data-dir is there), so after a Gyro-S v2 launch Strata's own downloads went to the build's data folder
    and Hy4-Flash and Inkling-2-Mini were looked for there (2026-11-27). Only "data_dir" is written, and only when
    the launch changed it. Returns the folder the launch had saved, or None when nothing was changed."""
    try:
        doc = json.loads(STRATA_SETTINGS.read_text())
    except (OSError, ValueError):
        return None
    now = doc.get('data_dir')
    if now == before:
        return None
    if before is None:
        doc.pop('data_dir', None)
    else:
        doc['data_dir'] = before
    tmp = STRATA_SETTINGS.with_name(STRATA_SETTINGS.name + '.jbench-tmp')
    tmp.write_text(json.dumps(doc, indent=1))
    tmp.replace(STRATA_SETTINGS)
    return now


def before_launch(fam, model):
    """A launch that runs Strata's setup rewrites the run config it starts from. With --model-path and --data-dir it
    writes this build's paths again; should the config name another file all the same, it is written again here."""
    if own(fam, model) and state(fam, model) and not state_files(fam, model):
        prepare(fam, model, quiet=True)


def state_files(fam, model):
    """What is missing of the build's files (the model file, the pack), or None."""
    f = model_file(fam, model)
    if not f or not f.is_file():
        return state(fam, model)
    return None if (pack_dir(fam, model) / 'native_experts.txt').is_file() else 'no pack'


def model_file(fam, model):
    o = own(fam, model)
    where = provision.models(o['install']).get('path')
    return Path(where) / o['file'] if where else None


def data_dir(fam, model):
    """The folder Strata takes for the build's data folder: it reads the drafter from <pack>/../../dflash2, so the
    pack is kept as Strata keeps its own (<data>/packs/<tag>) and dflash2 there is a link to Strata's."""
    f = model_file(fam, model)
    return f.parent.parent / (f.parent.name + '-data') if f else None


def pack_dir(fam, model):
    d = data_dir(fam, model)
    return d / 'packs' / tag(fam, model) if d else None


def state(fam, model):
    """None when the build can be launched, else what is missing."""
    f = model_file(fam, model)
    if not f:
        o = own(fam, model)
        return (f'no folder recorded for it: hf download {o["repo"]} {o["file"]} --revision {o["revision"]} --local-dir DIR, '
                f'then python3 -I scripts/provision.py set-models {o["install"]} --path DIR')
    if not f.is_file():
        return f'{f} is missing'
    conf = config_path(fam, model)
    if not conf.is_file() or not (pack_dir(fam, model) / 'native_experts.txt').is_file():
        return f'not prepared: python3 -I scripts/own_build.py prepare {fam} {model}'
    if str(f) not in conf.read_text():
        return f'{conf} does not name {f}: python3 -I scripts/own_build.py prepare {fam} {model}'
    return None


def control():
    """Strata's active Control folder (its Python and tools/iq_pack.py)."""
    return CONTROL / json.loads((CONTROL / 'active.json').read_text())['folder']


def prepare(fam, model, quiet=False):
    o = own(fam, model)
    if not o:
        raise SystemExit(f'{fam} {model} is not a build with "own" in the catalog')
    f = model_file(fam, model)
    if not f or not f.is_file():
        raise SystemExit(state(fam, model))
    known = STRATA_INSTALL / f'strata-{tag(fam, model)}.json'
    if not known.is_file():
        raise SystemExit(f'{known} is missing: Strata has to have {" ".join(o["as"])} installed (its run config is the pattern)')
    cfg = json.loads(known.read_text())
    args = cfg['args']
    old_file, old_pack = args[args.index('--native') + 1], args[args.index('--pack') + 1]
    pack, ctl = pack_dir(fam, model), control()
    pack.parent.mkdir(parents=True, exist_ok=True)
    # the drafters are the model's, not the build's: links to Strata's, or a launch that runs setup with --data-dir
    # fetches them again (the MTP draft layer, 5.2 GB, at the 1M launch of test-gyro-v2-ctx2)
    shared = [Path(old_pack).parent.parent / 'dflash2']
    if '--mtp' in args:
        shared.append(Path(args[args.index('--mtp') + 1]).parent)
    for src in shared:
        link = data_dir(fam, model) / src.name
        if src.is_dir() and not link.exists():
            link.symlink_to(src)
    if not (pack / 'native_experts.txt').is_file():
        pack_args = ['--compat-bf16'] if '--compat-bf16' in (o.get('pack_args') or ['--compat-bf16']) else []
        r = subprocess.run([str(ctl / 'python/bin/python3.12'), str(ctl / 'tools/iq_pack.py'), '--gguf', str(f), '--out', str(pack),
                            *pack_args], cwd='/tmp')
        if r.returncode:
            raise SystemExit(f'iq_pack.py exited {r.returncode}')

    def sub(x):
        if isinstance(x, str):
            x = x.replace(old_file, str(f)).replace(old_pack, str(pack))
            for part in Path(x).parts:      # a run config written by an older Control names that Control's folder
                if x.startswith(str(CONTROL)) and part != ctl.name and (CONTROL / part).parent == CONTROL and part[0].isdigit():
                    x = x.replace(f'/control/{part}', f'/control/{ctl.name}')
            return x
        if isinstance(x, list):
            return [sub(i) for i in x]
        if isinstance(x, dict):
            return {k: sub(v) for k, v in x.items()}
        return x
    cfg = sub(cfg)
    conf = config_path(fam, model)
    conf.parent.mkdir(parents=True, exist_ok=True)
    cfg['log'] = str(conf.with_suffix('.log'))
    conf.write_text(json.dumps(cfg, indent=1) + '\n')
    provision.put('models', o['install'], pack=str(pack), install=str(conf.parent), prepared_with=f'Control {ctl.name} tools/iq_pack.py')
    if not quiet:
        print(f'{fam} {model}: {conf.relative_to(ROOT)} (file {f}, pack {pack})')


def main():
    if sys.argv[1:2] == ['prepare'] and len(sys.argv) == 4:
        return prepare(sys.argv[2], sys.argv[3])
    for fam, model in builds():
        o = own(fam, model)
        print(f'{fam} {model}: started as {" ".join(o["as"])} from tools/strata-install/{o["install"]}/: {state(fam, model) or "ok"}')
    for fam, model, *_ in catalog.builds():
        if pinned(fam, model):
            how = 'a custom build' if custom(fam, model) else 'Strata\'s ' + target(fam, model)[1]
            print(f'{fam} {model}: pinned file, started as {how}: {pinned_state(fam, model) or "ok"} ({pinned_file(fam, model)})')


if __name__ == '__main__':
    main()
