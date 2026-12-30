"""Check the branch boundary without starting a server or measuring cases."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import case_plan
import config
import engines
import envs
import recipe


class BranchEngine(unittest.TestCase):
    def test_config_and_recipe(self):
        fixed = engines.DEFAULT
        self.assertEqual(engines.ids(), [fixed])
        cfg = config.defaults()
        self.assertEqual(cfg['engine'], fixed)
        text = recipe.text(cfg)
        self.assertEqual(recipe.parse(text)['engine'], fixed)
        for other in {'strata', 'sync-strata', 'endpoint'} - {fixed}:
            self.assertTrue(config.problems({'engine': other}))
            with self.assertRaises(SystemExit):
                engines.get(other, dry=True)
            with self.assertRaises(SystemExit):
                recipe.parse(text.replace('engine: ' + fixed, 'engine: ' + other))
            self.assertFalse(config.of_engine(fixed)({'engine': other}))

    def test_plan_and_archive(self):
        self.assertTrue(case_plan.MODELS)
        for choices in case_plan.ENGINES_OF.values():
            self.assertEqual(choices, [engines.DEFAULT])
        for env in envs.page_ids(True, 'plain'):
            runs = envs.run_dirs(env, True, 'plain')
            self.assertEqual({engines.of_run(run)[0] for run in runs}, {engines.DEFAULT})
            cfg = envs.load(env, True)
            # R10 predates engine-specific model lists. Include its recorded cases.
            rows = case_plan.build(cfg)
            rows += case_plan.measured_rows(cfg, rows, case_plan.result_ids(env, True))
            self.assertEqual({r['engine'] for r in rows}, {engines.DEFAULT})
            if engines.DEFAULT == 'sync-strata':
                self.assertLessEqual({r['step'] for r in rows}, {'1', '3', '4a'})
                self.assertTrue(all(r['context'] <= 262144 for r in rows))
