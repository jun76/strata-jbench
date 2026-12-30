"""Strata itself, driven by its CLI: `strata launch ... --no-tui --restart` on the bench's port.

The runner's own launch code until the engines got an interface (AGENTS.md 5 has the reasons behind each check).
"""
import json
import os
import re
import shlex
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catalog  # noqa: E402
import model_files  # noqa: E402
import own_build  # noqa: E402
from engines import Engine  # noqa: E402

# Families whose builds carry their own drafter (catalog "drafter": {"builtin": ...}; also skipped by preflight's MTP
# check), with the --draft value serve gives their engine (serve/hy4_kind.py, serve/inkling_kind.py)
OWN_DRAFTER = {f: b['drafter']['builtin'] for f, b in catalog.by_family().items() if 'builtin' in b['drafter']}
# What the launch adds to have that drafter on (catalog "drafter": {"launch": [...]}): Inkling-2-Mini's default since
# 0.2.23 is "auto", a probe at the first start that turns DFlash 2 on only where it gains 1.10x, so it is asked for.
DRAFTER_LAUNCH = {f: b['drafter'].get('launch') or [] for f, b in catalog.by_family().items() if 'builtin' in b['drafter']}
# How the engine's command line shows that drafter (catalog "drafter": {"engine": [flag, value]}), where serve does not
# say --draft <builtin>: Ling-3.2-Air's MTP sidecar is --mtp FILE --spec mtp (serve/ling32_kind.py, a forced --mtp on).
# A flag alone (["--mtp"]) is enough where the value differs by build (Qwen4: the sidecar file or the GGUF build's mtp-rt).
DRAFTER_ENGINE = {f: tuple(b['drafter'].get('engine') or ('--draft', b['drafter']['builtin']))
                  for f, b in catalog.by_family().items() if 'builtin' in b['drafter']}
SHARED_FILES = {f: b['shared_files'] for f, b in catalog.by_family().items() if b.get('shared_files')}


def drafting_args(family, model):
    """The baseline drafter, for both the plan check and the actual launch."""
    args = list(DRAFTER_LAUNCH.get(family, ['--drafting', 'mtp', '--mtp', 'on']))
    if 'dfly' in args:
        # Control 0.1.98 accepts --drafting dfly at --plan but needs the path at launch.
        # The CLI calls this --dfly-model, the running engine --draft-model.
        for flag, path in own_build.shared_files(family, model):
            if flag == '--draft-model':
                args += ['--dfly-model', str(path)]
    return args


def serving_pids(proc=Path('/proc')):
    """Include shape engines (strata-hy4 --serve, etc.). A shell quoting a launch is not the engine."""
    found = []
    for exe in proc.glob('[0-9]*/exe'):
        try:
            name = exe.readlink().name
            if name != 'strata' and not name.startswith('strata-'):
                continue
            argv = exe.with_name('cmdline').read_bytes().split(b'\0')
        except OSError:
            continue
        if argv[1:2] == [b'--serve']:
            found.append(int(exe.parent.name))
    return sorted(found)


def kill_session(sid):
    """SIGTERM, then SIGKILL after 15 s, every process of session sid (found by /proc, not by name)."""
    def members():
        found = []
        for stat in Path('/proc').glob('[0-9]*/stat'):
            try:
                fields = stat.read_text().rsplit(')', 1)[1].split()
            except OSError:
                continue
            if int(fields[3]) == sid:                     # after "(comm)": state ppid pgrp session
                found.append(int(stat.parent.name))
        return found
    for sig in (15, 9):
        for pid in members():
            try:
                os.kill(pid, sig)
            except OSError:
                pass
        for _ in range(15):
            if not members():
                return
            time.sleep(1)


class Adapter(Engine):
    api_model = 'strata'

    def probe(self):
        try:
            r = subprocess.run(['strata', '--version'], capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError) as e:
            return {'ok': False, 'reason': f'strata is not on PATH ({e})'}
        m = re.match(r'strata (\S+) \(build (\S+);', r.stdout)
        return {'ok': r.returncode == 0, 'version': m.group(1) if m else r.stdout.strip()[:80],
                'build': m.group(2) if m else None, 'where': 'the strata CLI on PATH (the user\'s install)',
                'provision': 'user'}

    def update_check(self):
        """strata update --check: the components a run uses (the engines, the control) against Strata's signed feed. The
        desktop app is not one of them (the plain division drives the CLI)."""
        v = self.probe().get('version')
        try:
            r = subprocess.run(['strata', 'update', '--check', '--output', 'json'], capture_output=True, text=True, timeout=120)
            d = json.loads(r.stdout)
        except (OSError, subprocess.SubprocessError, ValueError) as e:
            return {'installed': v, 'latest': None, 'newer': [], 'error': f'strata update --check: {e}'}
        newer = []
        for name, c in [('engine', d.get('engine') or {}), ('control', d.get('control') or {}),
                        *[(f'{x.get("title")} engine', x) for x in d.get('shape_engines') or []]]:
            if c.get('status') == 'available':
                ver = lambda x: x.get('version') if isinstance(x, dict) else x  # noqa: E731
                newer.append(f'{name} {ver(c.get("installed"))} -> {ver(c.get("offered"))}')
        app = (d.get('app') or {}).get('offered')
        return {'installed': v, 'latest': app if newer else v, 'newer': newer, 'error': None}

    def launch_args(self, row):
        opts = row['launch_opts']
        if opts.startswith('configs/'):
            opts = ''
        if '<P コアの論理 CPU>' in opts:
            opts = opts.replace('<P コアの論理 CPU>', self.ctx.get('p_cores') or '')
        # --family F --model M, or a preset of jbench's own for a name two families share (own_build.select_args)
        args = ['strata', 'launch', *own_build.select_args(row['family'], row['model']), '--context', str(row['context']),
                '--vision', 'off', '--parallel', '1', '--tune', 'skip', '--access', 'local', '--port', str(self.port),
                '--no-tui', '--restart', '--gpu', str(self.gpu), *own_build.launch_extra(row['family'], row['model'])]
        # The drafter is pinned to MTP: since 0.2.10, Auto picks DFlash2 for some families and MTP for others, which would
        # mix two drafters across the models. Tier 5 changes it with its own --drafting.
        # --mtp on as well: when a launch runs setup (a changed choice), --drafting off makes it pass --mtp off, which saves
        # "mtp": false in the model's installed config (~/.local/share/strata/install/strata-<tag>.json) and drops --mtp from
        # its args; every later launch of that model then ran without the draft layer (qwen IQ3_S in 2026-11-03-main).
        # --mtp on makes such a setup write it back on; a launch that runs no setup cannot, so preflight checks the installed
        # configs and verify checks that the layer loaded.
        # A family with a drafter of its own (Hy4-Flash: DFly2, built into its builds; Inkling-2-Mini: DFlash 2, a file
        # beside the model) has no MTP layer: it starts with its own (asked for where the catalog says how), and only
        # Tier 5's --drafting off changes that.
        if '--drafting' not in opts:
            args += drafting_args(row['family'], row['model'])
        return args + shlex.split(opts)

    @staticmethod
    def not_applied(args, log):
        """The launch choices the engine's own command line ("engine started: … --serve …" in its log) does not show:
        an unknown --set name only warns, so a setting that never reached the engine would measure the default (AGENTS.md 5)."""
        m = re.search(r'engine started: .*?--serve (.*)', log)
        eng = m.group(1).split() if m else []
        has = lambda flag, value=None: flag in eng and (value is None or (eng.index(flag) + 1 < len(eng) and eng[eng.index(flag) + 1] == value))  # noqa: E731
        want = []
        a = dict(zip(args, args[1:]))   # each flag with the word after it
        # the context: --max-context on strata-engine and strata-inkling, --ctx on strata-ling32 (serve/ling32_kind.py),
        # --max-ctx on strata-q4-lite, --context on Hy4.1 GGUF
        want.append((next((f for f in ('--max-context', '--ctx', '--max-ctx', '--context') if f in eng), '--max-context'), a.get('--context')))
        family, model = own_build.build_of_argv(args) if '--preset' in args else (a.get('--family'), a.get('--model'))
        if a.get('--drafting') == 'off':
            if '--mtp' in eng or ('--draft' in eng and not has('--draft', 'off')) or '--draft-model' in eng:
                return ['--drafting off, but the engine has a drafter (--mtp / --draft)']
        elif family in OWN_DRAFTER:
            # its own drafter: serve adds --draft <it> only when the engine says it has one (serve/hy4_kind.py,
            # serve/inkling_kind.py), else starts without it with one log line; a case meant to measure the drafter must not
            # run without
            d = DRAFTER_ENGINE[family]
            want.append((d[0], d[1] if len(d) > 1 else None))
        if a.get('--kv'):
            want.append(('--kv', a['--kv']))
        if a.get('--parallel', '1') != '1':
            want.append(('--batch', a['--parallel']))
        if a.get('--pool-cores'):
            want.append(('--pool-cores', a['--pool-cores']))
        if a.get('--vision') == 'gpu':
            want.append(('--vision', None))
        extra = []
        if family in SHARED_FILES:
            # Rechecking a saved session on another machine can use the file names. At launch verify() also
            # checks the absolute paths, including the folder that carried the verified finish marks.
            files = [('--native', own_build.pinned(family, model)['file'])]
            files.extend((i['flag'], i['file']) for i in SHARED_FILES[family]
                         if i['flag'] != '--draft-model' or a.get('--drafting') != 'off')
            for flag, name in files:
                if not has(flag) or eng.index(flag) + 1 == len(eng) or Path(eng[eng.index(flag) + 1]).name != name:
                    extra.append(f'{flag} {name}')
            if a.get('--vision') == 'off' and '--vision-shard' in eng:
                extra.append('--vision off')
        for i, x in enumerate(args):
            if x == '--set' and i + 1 < len(args) and '=' in args[i + 1]:
                k, v = args[i + 1].split('=', 1)
                if (k, v) == ('rope-scaling', 'none'):
                    # launch drops its own --rope-scaling yarn and passes nothing (none is the engine's default): the engine
                    # line must have no other scaling, and the engine says so in its log
                    if (has('--rope-scaling') and not has('--rope-scaling', 'none')) or 'no rope scaling is active' not in log:
                        extra.append('--rope-scaling none')
                    continue
                want.append(('--' + k, v))
        if not eng:
            return ['no "engine started" line in the engine log']
        return [f'{f} {v}' if v is not None else f for f, v in want if not has(f, v)] + extra

    def start(self, row, session_dir):
        own_build.before_launch(row['family'], row['model'])
        args = self.launch_args(row)
        timeout = self.ctx.get('launch_timeout', 3 * 3600)
        t0 = time.time()
        # a launch with --data-dir (a build with files of jbench's own) saves that folder as Strata's data folder:
        # it is put back once the launch has returned (own_build.restore_data_dir)
        data_before = own_build.saved_data_dir() if '--data-dir' in args else None
        restore = (lambda: own_build.restore_data_dir(data_before)) if '--data-dir' in args else (lambda: None)
        # its own session, so that a launch given up on can be killed with everything it started: the tuner
        # (strata.py tune) outlives the CLI and goes on starting engines, which the next session would launch beside
        p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True,
                             env=own_build.env(row['family'], row['model']))
        try:
            stdout, stderr = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_session(p.pid)
            stdout, stderr = p.communicate()
            restore()
            (session_dir / 'launch.txt').write_text(shlex.join(args) + '\n\n' + stdout + stderr
                                                    + f'\n[launch timed out after {timeout} s]\n')
            return {'argv': args, 'rc': None, 'launch_s': round(time.time() - t0, 1),
                    'error': f'launch timed out after {timeout} s'}
        changed = restore()
        (session_dir / 'launch.txt').write_text(shlex.join(args) + '\n\n' + stdout + stderr + (
            f"\n[jbench: the launch saved {changed} as Strata's data folder; put back to {data_before}]\n" if changed else ''))
        info = {'argv': args, 'rc': p.returncode, 'launch_s': round(time.time() - t0, 1)}
        if p.returncode != 0 or 'Ready:' not in stdout:
            info['error'] = (stdout + stderr)[-800:]
            return info
        m = re.search(r'Engine log\s+(\S+)', stdout)
        if m and Path(m.group(1)).exists():
            info['engine_log'] = m.group(1)
            # the log is appended to across starts: keep this start's part only (from its last "engine started" line)
            info['engine_log_offset'] = max(0, Path(m.group(1)).read_text(errors='replace').rfind('engine started'))
        return info

    def verify(self, row, info, session_dir):
        if not info.get('engine_log'):
            if row['family'] in SHARED_FILES:
                info['error'] = 'no engine log to verify the model and its shared files'
                info['setting_missing'] = ['engine log']
                return False
            return True
        args = info['argv']
        text = Path(info['engine_log']).read_text(errors='replace')
        part = text[info['engine_log_offset']:]
        # a build with files of jbench's own: a launch that ran Strata's setup writes the known model's paths back
        # (and a build the catalog pins the file of: Strata keeps an older file of the same build running where it has one)
        mine = own_build.expected_file(row['family'], row['model'])
        # (strata-engine and strata-inkling take the file as --native FILE, strata-ling32 as --model FILE)
        first = part.split('\n', 1)[0] + ' '
        if mine and f'--native {mine} ' not in first and f'--model {mine} ' not in first:
            info['error'] = f'the engine was not started on {mine} (python3 -I scripts/own_build.py)'
            info['setting_missing'] = ['own file']
            return False
        lacking = [w for w in own_build.engine_has(row['family'], row['model']) if w not in first]
        lacking += [f'{flag} {path}' for flag, path in own_build.shared_files(row['family'], row['model'])
                    if not (flag == '--draft-model' and '--drafting off' in row['launch_opts'])
                    if f'{flag} {path} ' not in first]
        if lacking:   # a build's own choice the engine line has to show (catalog "engine_has": Qwen4's PLE-Q8_0 table)
            info['error'] = f'the engine command line does not name {", ".join(lacking)}'
            info['setting_missing'] = lacking
            return False
        # MTP asked for but not loaded: the engine serves (with suffix drafts only), so only its log tells
        if '--drafting' in args and args[args.index('--drafting') + 1] == 'mtp' and 'draft layer loaded' not in part:
            info['error'] = 'MTP asked for (--drafting mtp) but the engine log has no "strata mtp: draft layer loaded"'
            info['mtp_missing'] = True
            return False
        # a saved tuning (a preset the tuner made active for these choices, Tier 5's --tune or the app's) is put over every
        # start with the same choices, the --set values included: NVFP4 128K ran with --prefill auto:32768 from the tune
        # of 2026-11-04 through 2026-11-25-main, and its --set prefill=N launches never got their N
        tuned = None if self.tunes(row) else self.saved_tuning(Path(info['engine_log'].replace('.engine.log', '.json')))
        if tuned:
            info['error'] = f'a saved tuning changed this launch: {tuned} (strata presets off, AGENTS.md 5)'
            info['setting_missing'] = ['saved tuning']
            return False
        missing = self.not_applied(args, part)
        if missing:
            info['error'] = 'launch choices not in the engine command line: ' + ', '.join(missing)
            info['setting_missing'] = missing
            return False
        return True

    @staticmethod
    def tunes(row):
        return '--tune' in row['launch_opts'] and 'skip' not in row['launch_opts']

    @staticmethod
    def saved_tuning(config):
        """What Strata's saved tuning changes in a start from this run config (strata presets effective), or None: the
        preset's name and the options it sets. A preset that changes nothing (the tuner found no faster setting) is None."""
        if not Path(config).is_file():
            return None
        r = subprocess.run(['strata', 'presets', 'effective', str(config), '--output', 'json'], capture_output=True, text=True,
                           timeout=120, cwd='/tmp')
        try:
            d = json.loads(r.stdout[r.stdout.index('{'):])
        except ValueError:
            return None
        what = {k: d[k] for k in ('changed', 'env', 'sampling', 'per_request') if d.get(k)}
        if not d.get('applied') or not what:
            return None
        return f'preset {(d.get("preset") or {}).get("name")!r} sets {json.dumps(what, ensure_ascii=False)}'

    def after_launch(self, row, info, session_dir):
        if self.tunes(row):
            return f'the tuner saved preset(s) {self.save_tune_presets(session_dir, time.time() - info["launch_s"])}'
        return None

    @staticmethod
    def save_tune_presets(session_dir, since):
        """A tune launch (--tune quick / thorough) saves what it found as a Strata preset, active for those choices (the
        desktop app's too). Keep every preset made since this launch began in the session folder: configs/tuned/ is built from
        it (scripts/tuned_configs.py), and the list says which presets the bench added."""
        r = subprocess.run(['strata', 'presets', 'list', '--output', 'json'], capture_output=True, text=True, timeout=120)
        try:
            made = [x for x in json.loads(r.stdout).get('presets', [])
                    if datetime.fromisoformat(x['created']).timestamp() >= since - 5]
        except (ValueError, KeyError, TypeError):
            made = []
        full = []
        for x in made:
            q = subprocess.run(['strata', 'presets', 'show', x['id']], capture_output=True, text=True, timeout=120)
            try:
                full.append({**json.loads(q.stdout), 'active': x.get('active')})
            except ValueError:
                full.append(x)
        (session_dir / 'tune-presets.json').write_text(json.dumps(full, ensure_ascii=False, indent=2) + '\n')
        return [x['name'] for x in made]

    def pid(self):
        pids = serving_pids()
        return pids[0] if len(pids) == 1 else None

    def collect_log(self, info, session_dir):
        if info.get('engine_log'):
            text = Path(info['engine_log']).read_text(errors='replace')
            start = text.rfind('\n', 0, info.get('engine_log_offset', 0)) + 1
            (session_dir / 'engine.log').write_text(text[start:])

    def stop(self, session_dir=None):
        r = subprocess.run(['strata', 'launch', '--stop'], capture_output=True, text=True, timeout=300)
        if session_dir:
            (session_dir / 'stop.txt').write_text(r.stdout + r.stderr)
        for _ in range(60):
            if not serving_pids():
                return
            time.sleep(2)

    def describe(self, rows):
        return {**self.probe(), 'models_json': model_files.record(self.run_dir, rows=rows) if self.run_dir else None}
