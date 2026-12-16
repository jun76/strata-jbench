#!/usr/bin/env python3
"""Download pinned Strata weights without loading models or changing serving configs."""
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import time
from urllib.parse import urlparse


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def write_json(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    temp.replace(path)


# Every model the benchmark knows, in download order: providers interleaved first, then each provider's other choices;
# Unsloth's Dynamic v3.1 sets (2026-11-04) last. scripts/build_cases.py MODELS is the list of record (sizes, roles);
# scripts/setup_acquire.py passes the ones the environment measures (env.json "models") with --choose.
ORDER = [('qwen', 'Q2_0'), ('gyro', 'Gyro-S'), ('unsloth', 'UD-IQ4_XS'),
         ('qwen', 'IQ2_XS'), ('gyro', 'Gyro-M'),
         ('unsloth', 'UD-Q4_K_XL'), ('qwen', 'IQ3_XXS'), ('coder', 'IQ1_M'),
         ('qwen', 'IQ3_S'),
         ('unsloth', 'UD-Q5_K_XL'), ('unsloth', 'UD-Q6_K_XL'), ('unsloth', 'Q8_0'),
         ('swift', 'IQ2_XS'), ('swift', 'IQ3_XXS'), ('swift', 'IQ3_S'),
         ('nvfp4', 'NVFP4'), ('nvfp4', 'NVFP4-NVIDIA'), ('nvfp4', 'NVFP4-QAD'),
         ('unsloth', 'UD-IQ1_M'), ('unsloth', 'UD-Q2_0'), ('unsloth', 'UD-IQ2_XS'), ('unsloth', 'UD-Q2_K_XL'),
         ('unsloth', 'UD-IQ3_XXS'), ('unsloth', 'UD-Q3_K_XL'), ('unsloth', 'UD-IQ4_XS-v31'),
         ('hy4-flash', 'SQ-64'), ('hy4-flash', 'SQ-96'), ('hy4-flash', 'SQ-128'),
         ('inkling-2-mini', 'SQ-10'), ('inkling-2-mini', 'SQ-15'), ('inkling-2-mini', 'SQ-20'),
         ('qwen4-35b-a3b', 'Compact'), ('qwen4-35b-a3b', 'Balanced'), ('qwen4-35b-a3b', 'Ultra'),
         ('qwen4-35b-a3b', 'UD-Q4_K_XL'), ('qwen4-35b-a3b', 'UD-IQ4_XS'), ('qwen4-35b-a3b', 'UD-IQ3_XXS'),
         ('qwen4-35b-a3b', 'GSQ-RCO-IQ3_S'), ('qwen4-35b-a3b', 'GSQ-RCO-IQ3_XXS'), ('qwen4-35b-a3b', 'GSQ-RCO-IQ2_S'),
         ('qwen4-35b-a3b', 'GSQ-RCO-Q3_K_XXS'), ('qwen4-35b-a3b', 'GSQ-RCO-Q3_K'), ('qwen4-35b-a3b', 'GSQ-RCO-Q3_K_XL'), ('qwen4-35b-a3b', 'GSQ-RCO-Q4_K_S')]
# Hy4-Flash (Strata 0.2.18 on): not in setup.py's file pins but in strata_control/hy4_family.py (FILES: bytes and SHA-256),
# fetched from huggingface.co/strata-engine/Hy4-Flash-Strata, which Strata names at main (terminal/data/hy4-sources.json).
# The commit is pinned here so that models.json can say which upload was measured: main on 2026-11-22.
HY4_REPO = 'strata-engine/Hy4-Flash-Strata'
HY4_REVISION = '995bac227ab7e0d221772be641e2b5954a9fac06'
# Inkling-2-Mini (Strata 0.2.19 on): strata_control/inkling_family.py pins the builds and the Vision shard; Strata names
# huggingface.co/strata-engine/Inkling-2-Mini-Strata at main (terminal/data/inkling-sources.json), pinned here at the
# commit whose SHA256SUMS.txt matches it. tokenizer.json and chat_template.jinja beside them are fetched too (setup
# fetches them when it builds the tokenizer; Strata pins their sizes only).
INKLING_REPO = 'strata-engine/Inkling-2-Mini-Strata'
INKLING_REVISION = '04996a1e2c45009b6a04f2af126cb6bdb2ba3587'
# tokenizer.json and chat_template.jinja: Strata pins their sizes only; these are the files at that commit
INKLING_TOKENIZER_SHA256 = {'tokenizer.json': '7f332727f9a3f093dd452a39cc978e6757627e5dad1b0673aa4e75174f236dd6',
                            'chat_template.jinja': '53a9035f3255945704b5857657cfb00c1165090c0641c4f782a0cbf268cc16dc'}

# Qwen4-35B-A3B (Strata 0.2.26 on): strata_control/qwen4_family.py pins Strata's .strata builds with the files that go with them
# (FILES) and Unsloth's GGUF quants (GGUF_QUANTS, GGUF_FILES at GGUF_REVISION). Strata names
# huggingface.co/strata-engine/Qwen4-35B-A3B-Strata at main (terminal/data/qwen4-sources.json), pinned here at main on 2026-12-08
# (0.2.29: MTP.strata replaced under the same local name, fetched by its remote name REMOTE_NAMES).
# ISTA-DASLab's GSQ-RCO builds (0.2.29 on) are GGUF builds too: shard 1 from ISTA's repo (gguf_source), the Q8_0 PLE table from Unsloth's.
# Their four K-quants (Control 0.1.82 on, KQ_BUILDS: Q3_K_XXS, Q3_K, Q3_K_XL, Q4_K_S) the same way, shard 1 at KQ_REVISION; the draft layer is inside it.
# A .strata build takes the PLE-Q8_0 table (Strata picks q8 where the RAM holds it; the catalog pins --ple q8), the Vision shard and
# the MTP sidecar; a GGUF build takes its shard 1, the shared shard 2 (the PLE table) and mmproj-BF16 (its drafter is built at install).
QWEN4_REPO = 'strata-engine/Qwen4-35B-A3B-Strata'
QWEN4_REVISION = 'be0314cb8e869650794a139c336a62af475ec561'


def build_manifest(s, source, models, chosen=None):
    """The pinned files of the chosen models (FAMILY:MODEL strings; None: every model of ORDER), in ORDER's order."""
    if chosen is None:
        choices = list(ORDER)
    else:
        want = {tuple(c.split(':', 1)) for c in chosen}
        unknown = want - set(ORDER)
        if unknown:
            raise ValueError(f'not a model of the benchmark: {sorted(":".join(u) for u in unknown)}')
        choices = [c for c in ORDER if c in want]
    files = []

    def add(url, destination, family, model):
        pin = s['file_pin'](url)
        if not pin:
            raise ValueError(f'No upstream file pin: {url}')
        files.append({'family': family, 'model': model, 'url': url,
                      'path': str(destination.relative_to(models)), 'bytes': pin[0], 'sha256': pin[1]})

    for family, model in choices:
        if family == 'hy4-flash':
            # The build, the Engram shard every build shares and the Vision shard (Strata's default set: files_of), in
            # <models>/hy4-flash, the folder Strata reads them from (setup.py hy4_folder).
            h = s['hy4_family']
            for name in h.files_of(model, vision=True):
                size, sha = h.FILES[name]
                files.append({'family': family, 'model': model,
                              'url': f'https://huggingface.co/{HY4_REPO}/resolve/{HY4_REVISION}/{name}',
                              'path': f'{h.FAMILY}/{name}', 'bytes': size, 'sha256': sha})
        elif family == 'inkling-2-mini':
            # The build, the Vision shard (Strata's default set: files_of) and tokenizer.json, in <models>/inkling-2-mini,
            # the folder Strata reads them from (setup.py inkling_folder).
            h = s['inkling_family']
            for name in [*h.files_of(model, vision=True), h.TOKENIZER_FILE, h.CHAT_TEMPLATE_FILE]:
                size, sha = h.FILES.get(name) or h.TOKENIZER_FILES[name]
                files.append({'family': family, 'model': model,
                              'url': f'https://huggingface.co/{INKLING_REPO}/resolve/{INKLING_REVISION}/{name}',
                              'path': f'{h.FAMILY}/{name}', 'bytes': size,
                              'sha256': sha or INKLING_TOKENIZER_SHA256[name]})
        elif family == 'qwen4-35b-a3b':
            h = s['qwen4_family']
            if model in h.GGUF_BUILDS:
                files_ = h.gguf_files(model)
                remote = h.gguf_remote(model)
                for role in ('shard1', 'shard2', 'mmproj'):
                    name, size, sha = files_[role]
                    repo, revision = h.gguf_source(model, role)
                    files.append({'family': family, 'model': model,
                                  'url': f'https://huggingface.co/{repo}/resolve/{revision}/{remote.get(role, name)}',
                                  'path': f'{h.FAMILY}/{name}', 'bytes': size, 'sha256': sha})
            else:
                for name in h.files_of(model, vision=True, mtp=True, ple='Q8'):
                    size, sha = h.FILES[name]
                    files.append({'family': family, 'model': model,
                                  'url': f'https://huggingface.co/{QWEN4_REPO}/resolve/{QWEN4_REVISION}/{getattr(h, "REMOTE_NAMES", {}).get(name, name)}',
                                  'path': f'{h.FAMILY}/{name}', 'bytes': size, 'sha256': sha})
        elif family == 'nvfp4':
            for role, repo, revision, filename, size, sha in s['ready_files'](model):
                add(f'https://huggingface.co/{repo}/resolve/{revision}/{filename}',
                    models / repo.replace('/', '--') / filename, family, model)
            fam = s['FAMILIES'][family]
            add(fam['mmproj_hf'] + fam['mmproj'], models / fam['mmproj'], family, model)
        else:
            fam = s['FAMILIES'][family]
            folder = models / (fam['tag'] + model)
            for i in range(1, s['model_shards'](fam, model) + 1):
                filename = s['model_file'](fam, model, i)
                add(s['model_hf'](fam, model) + filename, folder / filename, family, model)
            add(fam['mmproj_hf'] + fam['mmproj'], models / fam['mmproj'], family, model)
    # Exact same destination (shared encoders / Engram / DSpark) is downloaded once.
    unique = {}
    for f in files:
        if f['path'] in unique and unique[f['path']]['sha256'] != f['sha256']:
            raise ValueError(f'Conflicting path: {f["path"]}')
        unique.setdefault(f['path'], f)
    return {'created_at': now(), 'source_commit': subprocess.check_output(
            ['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip(),
            'source_setup_sha256': hashlib.sha256((source / 'setup.py').read_bytes()).hexdigest(),
            'models_root': str(models), 'choices': choices, 'files': list(unique.values()),
            'scope': f'{len(choices)} of the {len(ORDER)} models the benchmark knows (Qwen3.8-Flash-Next variants, Hy4-Flash, Inkling-2-Mini and Qwen4-35B-A3B) (the environment\'s env.json "models"). '
                     'Excludes Qwen3.6, Orca, DeepSeek. QAD checkpoint download only; conversion separate.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'run'])
    parser.add_argument('--source', type=Path, default=Path.home() / 'Strata')
    parser.add_argument('--models', type=Path, default=Path.home() / '.local/share/strata/Strata-data/models')
    parser.add_argument('--state', type=Path, default=Path(__file__).resolve().parents[1] / 'downloads')
    # Hold a model back for a later run, e.g. until a conversion has freed disk.
    parser.add_argument('--exclude', action='append', default=[], metavar='FAMILY:MODEL')
    # prepare: the models to list (default: every model of ORDER); scripts/setup_acquire.py passes the environment's
    parser.add_argument('--choose', action='append', default=None, metavar='FAMILY:MODEL')
    args = parser.parse_args()
    if (args.source / 'terminal' / 'setup.py').exists():   # Strata 0.2.18 on keeps setup.py in terminal/
        args.source = args.source / 'terminal'
    args.state.mkdir(parents=True, exist_ok=True)
    lock = (args.state / 'queue.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    sys.path.insert(0, str(args.source))
    # Download is explicitly authorized. Never allow unpinned or alternate-source fallback.
    os.environ.pop('STRATA_NO_ACQUIRE', None)
    os.environ.pop('STRATA_ALLOW_UNPINNED', None)
    os.environ['STRATA_SOURCE'] = 'huggingface'
    s = runpy.run_path(str(args.source / 'setup.py'), run_name='download_weights_only')
    # ready_fetch normally checks these separately; make its exact upstream pins
    # available to the shared resumable downloader too.
    for repo, meta in s['NVFP4_REPOS'].items():
        s['REPO_PINS'][repo] = {Path(name).name: (size, sha)
                              for name, (role, size, sha) in meta['files'].items()}
    # Hugging Face CLI's saved token is picked up on each HF request. Redirects
    # to signed storage URLs must never carry that token to a different host.
    import urllib.request
    try:
        from huggingface_hub import get_token
    except ImportError:
        def get_token():
            token_file = Path(os.environ.get('HF_TOKEN_PATH', str(Path.home() / '.cache/huggingface/token')))
            return os.environ.get('HF_TOKEN') or (token_file.read_text().strip() if token_file.exists() else None)

    class AuthRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
            if redirected is not None and urlparse(newurl).hostname != 'huggingface.co':
                redirected.remove_header('Authorization')
            return redirected

    opener = urllib.request.build_opener(AuthRedirect())
    def authenticated_open(req, timeout=None):
        s['acquisition'].require('a download')
        if urlparse(req.full_url).hostname == 'huggingface.co':
            token = get_token()
            if token:
                req.add_header('Authorization', 'Bearer ' + token)
        return opener.open(req, timeout=timeout)
    s['download'].__globals__['_urlopen'] = authenticated_open

    def hf_download(url, dst, what):
        """The pinned file through the Hugging Face CLI (Xet, parallel; faster than setup.py's single stream), into a
        staging folder beside the models (same disk, so the move is a rename) that keeps its partial files for a resume.
        Files on other hosts go through setup.py's download."""
        u = urlparse(url)
        parts = u.path.strip('/').split('/')
        if u.hostname != 'huggingface.co' or len(parts) < 5 or parts[2] != 'resolve':
            return s['download'](url, dst, what)
        if dst.exists() and s['done'](dst):
            return
        s['acquisition'].require(what)
        repo, rev, name = '/'.join(parts[:2]), parts[3], '/'.join(parts[4:])
        # staging on the destination's own disk, so the move is a rename (a model folder may link to another disk)
        same = os.stat(dst.parent).st_dev == os.stat(args.models).st_dev
        staging = (args.models if same else dst.parent.resolve()) / '.hf-staging' / repo.replace('/', '--')
        print(f'{now()} hf download {repo}@{rev[:12]} {name} ({what})', flush=True)
        subprocess.run([sys.executable, '-m', 'huggingface_hub.cli.hf', 'download', repo, name, '--revision', rev,
                        '--local-dir', str(staging)], check=True, env=dict(os.environ, HF_XET_HIGH_PERFORMANCE='1'))
        shutil.move(staging / name, dst)   # a rename on the same disk; a copy where a model folder links to another
    manifest_path = args.state / 'manifest.json'
    if args.action == 'prepare':
        manifest = build_manifest(s, args.source, args.models, args.choose)
        write_json(manifest_path, manifest)
        print(f"Prepared {len(manifest['choices'])} models, {len(manifest['files'])} paths", flush=True)
        return
    manifest = json.loads(manifest_path.read_text())
    # A family Strata reads only from its own models folder (envs.STRATA_FOLDER_ONLY) is fetched there: the folder in
    # the models root links to it, so `strata install` finds the files and does not fetch them a second time.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import envs
    for family in sorted({f['family'] for f in manifest['files']} & set(envs.STRATA_FOLDER_ONLY)):
        want = envs.strata_models_dir() / family
        here = args.models / family
        if here.resolve() == want.resolve():
            continue
        if here.is_symlink() or (here.exists() and any(here.iterdir())):
            raise RuntimeError(f'{here} is not Strata\'s folder for {family} ({want}): Strata would fetch the files '
                               f'again. Move the files to {want} and link {here} there.')
        want.mkdir(parents=True, exist_ok=True)
        if here.exists():
            here.rmdir()
        here.symlink_to(want)
        print(f'{here} -> {want} (Strata reads {family} from there)', flush=True)
    if hashlib.sha256((args.source / 'setup.py').read_bytes()).hexdigest() != manifest['source_setup_sha256']:
        raise RuntimeError('setup.py changed after manifest creation; refusing changed download code')
    if Path(manifest['models_root']) != args.models:
        raise RuntimeError('Model directory differs from manifest')
    # Index existing checked Strata files, enabling hardlinks for byte-identical shards.
    pins = {name: (size, sha) for table in s['REPO_PINS'].values() for name, (size, sha) in table.items()}
    pins.update(s.get('UNSLOTH_V31_SHARDS', {}))   # Unsloth v3.1's files are pinned by commit, not in REPO_PINS
    checked = {}
    for path in args.models.rglob('*.gguf'):
        pin = pins.get(path.name)
        if pin and path.stat().st_size == pin[0] and s['done'](path):
            checked.setdefault(pin[1], path)
    status = {'pid': os.getpid(), 'started_at': now(), 'state': 'running', 'files': {}}

    def save():
        status['updated_at'] = now()
        write_json(args.state / 'status.json', status)

    save()
    excluded = {tuple(item.split(':', 1)) for item in args.exclude}
    for f in manifest['files']:
        if (f['family'], f['model']) in excluded:
            status['files'][f['path']] = {'state': 'excluded', 'bytes': f['bytes']}
            continue
        dst = args.models / f['path']
        status['current'] = f['path']
        status['files'][f['path']] = {'state': 'downloading', 'started_at': now(), 'bytes': f['bytes']}
        save()
        for attempt in range(1, 4):
            try:
                dst.parent.mkdir(parents=True, exist_ok=True)
                other = checked.get(f['sha256'])
                if not dst.exists() and other and other != dst:
                    # Verify existing source before reusing it, including old .done markers without hashes.
                    s['verify_sha256'](other, f['bytes'], f['sha256'])
                    os.link(other, dst)
                    s['mark'](dst, f"sha256 {f['sha256']}")
                else:
                    part = dst.with_name(dst.name + '.part')
                    allocated = part.stat().st_blocks * 512 if part.exists() else 0
                    # the hf CLI's partial file (hf_download's staging folder; one file is fetched at a time, named by hash)
                    allocated += sum(p.stat().st_blocks * 512 for d in {args.models, dst.parent.resolve()}
                                     for p in (d / '.hf-staging').glob('**/*.incomplete'))
                    remaining = 0 if dst.exists() and s['done'](dst) else max(0, f['bytes'] - allocated)
                    if shutil.disk_usage(dst.parent).free < remaining + 10_000_000_000:  # 10 GB headroom (preflight.py checks the same)
                        status['state'] = 'paused_low_disk'
                        save()
                        return
                    hf_download(f['url'], dst, f"{f['family']} {f['model']}: {dst.name}")
                    s['verify_sha256'](dst, f['bytes'], f['sha256'])
                checked[f['sha256']] = dst
                status['files'][f['path']].update(state='verified', completed_at=now(), attempt=attempt)
                save()
                break
            except (Exception, SystemExit) as exc:
                status['files'][f['path']].update(state='failed', error=str(exc), attempt=attempt)
                save()
                if attempt < 3:
                    time.sleep(30)
        # A failed file is preserved in status while the other model downloads continue.
    status['state'] = 'completed_with_errors' if any(f['state'] == 'failed' for f in status['files'].values()) else 'completed'
    status.pop('current', None)
    save()


if __name__ == '__main__':
    main()
