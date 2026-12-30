"""Offline checks for the Hy4.1 catalog, launch and provenance. Run with python3 -I -m unittest discover -s tests."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import acquire
import bench_runner
import case_plan
import catalog
import engines
import envs
import install_configs
import model_files
import overnight
import own_build
import preflight
from engines.strata_cli import serving_pids


class Hy41(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / 'models' / 'hy4-flash'
        self.folder.mkdir(parents=True)
        self.enterContext(patch.object(envs, 'strata_models_dir', return_value=self.root / 'models'))
        self.enterContext(patch.object(own_build, 'PRESETS', self.root / 'presets'))
        self.enterContext(patch.object(own_build, 'STRATA_INSTALL', self.root))
        self.enterContext(patch.object(model_files, 'MANIFEST', self.root / 'absent.json'))
        self.enterContext(patch.object(overnight, 'manifest', return_value={'models_root': str(self.root), 'files': []}))
        bases = catalog.load()
        self.base = catalog.by_family(bases)['hy4.1-flash']
        self.keys = [(e['family'], e['model']) for e in self.base['builds']]
        # Tiny local files exercise the same size and finish-mark checks as the actual downloads.
        for pin in self.base['shared_files'] + [e['pinned'] for e in self.base['builds']]:
            data = pin['file'].encode()
            pin.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        self.enterContext(patch.object(catalog, 'load', return_value=bases))
        self.engine = engines.get('strata', dry=True)

    def test_family_and_presets(self):
        self.assertEqual(4, len(self.keys))
        names = set()
        for fam, model in self.keys:
            args = own_build.select_args(fam, model)
            self.assertEqual(own_build.build_of_argv(args), (fam, model))
            self.assertEqual(args[-2:], ['--family', 'hy4-flash'])
            name = args[args.index('--preset') + 1]
            self.assertNotIn('.', name)
            names.add(name)
            self.assertEqual(json.loads((own_build.PRESETS / f'{name}.json').read_text())['model'], model)
            self.assertEqual(own_build.pinned_file(fam, model).parent, self.folder)
            self.assertEqual(preflight.pack_path(fam, model), self.root / 'packs' / f'hy4-flash-{model.lower()}')
            self.assertNotIn('--mtp', install_configs.install_args(fam, model, 0))
        self.assertEqual(len(names), 4)
        self.assertEqual(own_build.select_args('hy4-flash', 'SQ-128'),
                         ['--family', 'hy4-flash', '--model', 'SQ-128'])
        self.assertEqual(own_build.build_of_argv(['--preset', 'jbench-ling-3.2-air-sq-96', '--family', 'ling-3.2-air']),
                         ('ling-3.2-air', 'SQ-96'))
        self.assertNotIn(own_build.preset_name('glimmer', 'GSQ-RCO-IQ2_S'), names)

    def test_draft_counts(self):
        self.assertEqual(case_plan.drafter_measures('hy4.1-flash'), 'decode tok/s, DFly2.1 採用率')
        self.assertEqual(case_plan.drafter_measures('hy4-flash'), 'decode tok/s')
        self.assertEqual(case_plan.drafter_measures('qwen'), 'decode tok/s, MTP 採用率')

    def test_shared_files_and_run_record(self):
        missing = [f for i in acquire.model_items(self.keys) for f in i['_files']]
        self.assertEqual(len({p['path'] for p in missing}), 6)
        expected = sum(len(name.encode()) for name in {p['file'] for p in missing})
        self.assertEqual(overnight.missing_by_disk(missing)[self.folder][0], expected)
        for pin in missing:
            Path(pin['path']).write_bytes(pin['file'].encode())
            Path(pin['path'] + '.done').write_text('sha256 ' + pin['sha256'])
        for fam, model in self.keys:
            self.assertIsNone(own_build.pinned_state(fam, model))
            model_files.record(self.root, rows=[{'family': fam, 'model': model}])
        record = json.loads((self.root / 'models.json').read_text())
        self.assertEqual(len(record['models']), 4)
        for entry in record['models']:
            self.assertEqual(entry['state'], 'verified')
            self.assertEqual(len(entry['sources'][0]['files']), 3)
        draft = self.folder / self.base['shared_files'][1]['file']
        draft.with_name(draft.name + '.done').write_text('sha256 ' + '0' * 64)
        self.assertIn('sha256', own_build.pinned_state(*self.keys[0]))
        self.assertTrue(all(e['state'] == 'differs' for e in model_files.snapshot(self.keys)['models']))
        draft.write_bytes(b'')
        self.assertIn('bytes', own_build.pinned_state(*self.keys[0]))

    def test_space_for_last_setup(self):
        # Three 4 GB packs already written when the last installer checks for 40 GB free.
        with patch.object(preflight, 'check') as check, patch.object(preflight.shutil, 'disk_usage') as usage:
            usage.return_value.free = 51_000_000_000
            preflight.disk_checks(self.keys)
            self.assertFalse(check.call_args.args[1])
            preflight.pack_path(*self.keys[0]).mkdir(parents=True)
            preflight.disk_checks(self.keys)
            self.assertTrue(check.call_args.args[1])

    def test_installed_config_needs_the_same_companions(self):
        key = self.keys[0]
        args = [word for f in own_build.pinned_files(*key) for word in (f.get('flag', '--native'), f['path'])]
        cfg = own_build.config_path(*key)
        cfg.write_text(json.dumps({'args': args, 'gpu': [0]}))
        with patch.object(install_configs, 'plan_download_gb', return_value=0):
            self.assertIsNone(install_configs.needs_install(*key, 0))
            self.assertIsNotNone(install_configs.needs_install(*key, 1))
            cfg.write_text(json.dumps({'args': args[:-2], 'gpu': [0]}))
            self.assertIn('--draft-model', install_configs.needs_install(*key, 0))

    def test_launch_checks_real_flags_and_paths(self):
        fam, model = self.keys[0]
        row = dict(family=fam, model=model, launch_opts='', context=131072)
        argv = self.engine.launch_args(row)
        self.assertEqual(argv[argv.index('--drafting') + 1], 'dfly')
        self.assertNotIn('--mtp', argv)
        files = own_build.pinned_files(fam, model)
        self.assertEqual(argv[argv.index('--dfly-model') + 1], files[2]['path'])
        self.assertEqual(argv[argv.index('--engram') + 1], files[1]['path'])
        off = self.engine.launch_args(dict(row, launch_opts='--drafting off'))
        self.assertNotIn('--dfly-model', off)
        self.assertEqual(off[off.index('--engram') + 1], files[1]['path'])
        line = 'engine started: strata-hy4 --serve --context 131072 --draft dfly ' + ' '.join(
            f'{f.get("flag", "--native")} {f["path"]}' for f in files)
        log = self.root / 'test.engine.log'
        info = dict(engine_log=str(log), engine_log_offset=0, argv=argv)
        log.write_text(line)
        self.assertTrue(self.engine.verify(row, info, self.root), info)
        for choice in ('131072', '--draft dfly', *(f['path'] for f in files)):
            with self.subTest(choice=choice):
                log.write_text(line.replace(choice, 'wrong'))
                self.assertFalse(self.engine.verify(row, info.copy(), self.root))
        self.assertFalse(self.engine.verify(row, {'argv': argv}, self.root))
        self.assertIn('--vision off', self.engine.not_applied(argv, line + ' --vision-shard mmproj.gguf'))
        self.assertEqual(self.engine.not_applied(
            ['--family', 'hy4-flash', '--model', 'SQ-128', '--context', '131072'],
            'engine started: strata-hy4 --serve --max-context 131072 --draft dfly2'), [])

    def test_serving_process(self):
        for pid, (exe, args) in enumerate([('strata-hy4', '--serve'), ('strata', 'launch'),
                                           ('bash', '-c strata --serve'), ('strata', '--serve')], 1):
            p = self.root / str(pid)
            p.mkdir()
            (p / 'exe').symlink_to('/bin/' + exe)
            (p / 'cmdline').write_bytes(f'{exe}\0{args}\0'.encode())
        self.assertEqual(serving_pids(self.root), [1, 4])

    def test_telemetry_after_gpu_disconnect(self):
        tel = bench_runner.Telemetry(self.root / 'telemetry.csv')
        with patch.object(bench_runner.subprocess, 'run') as run:
            run.return_value = subprocess.CompletedProcess([], 0, '23799, 497.20, 76, 2895, 100\n')
            tel.samples.append([1, *tel.gpu_sample(), 4000, 30, 90000])
            run.return_value = subprocess.CompletedProcess([], 9, 'No devices were found\n')
            tel.samples.append([2, *tel.gpu_sample(), 4010, 32, 89990])
            run.side_effect = subprocess.TimeoutExpired('nvidia-smi', 5)
            self.assertEqual(tel.gpu_sample(), [None] * 5)
        self.assertEqual(tel.samples[-1][1:6], [None] * 5)
        window = tel.window(1, 2)
        self.assertEqual(window['power_peak_w'], 497.2)
        self.assertEqual(window['disk_read_mib'], 2)
        self.assertEqual(window['mem_avail_min_mib'], 89990)


if __name__ == '__main__':
    unittest.main()
