#!/usr/bin/env python3
"""Integration checks for experiment resource reporting on the supported Linux host."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest


HELPERS = Path(__file__).resolve().with_name('run_helpers.sh')


@unittest.skipUnless(sys.platform.startswith('linux') and Path('/usr/bin/time').exists(),
                     'requires Linux and GNU time')
class ResourceSummaryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.environment = dict(os.environ, RESULTS_ROOT=str(self.root / 'results'),
                                AE_STOP_GRACE_SECONDS='0.05')
        for key in list(self.environment):
            if key.startswith('AE_RESOURCE_') or key in ('RESULTS_DIR', 'AE_REUSE_RESULTS_DIR',
                                                         'AE_LOG_ACTIVE', 'AE_RUN_HEADER_PRINTED'):
                self.environment.pop(key, None)

    def fixture(self, name, body):
        path = self.root / name
        path.write_text('set -euo pipefail\n'
                        'source "$1"\n'
                        'ae_init_results_dir test "$(dirname "$0")"\n'
                        'ae_start_run_log test\n'
                        'ae_install_signal_traps\n' + body + '\n')
        return path

    def run_fixture(self, body, environment=None):
        script = self.fixture('run.sh', body)
        result = subprocess.run(['bash', str(script), str(HELPERS)],
                                env=environment or self.environment,
                                capture_output=True, text=True, timeout=20)
        return result, self.summary()

    def summary(self):
        paths = list((self.root / 'results').glob('*/resource_summary.json'))
        self.assertEqual(len(paths), 1)
        return json.loads(paths[0].read_text())

    def test_waited_grandchild_and_sequential_commands_use_maximum(self):
        result, data = self.run_fixture('''ae_run python3 -c 'import subprocess,sys; subprocess.run([sys.executable,"-c","b=bytearray(96*1024*1024)"],check=True)'
ae_run python3 -c 'b=bytearray(64*1024*1024)'
touch "${RESULTS_DIR}/data.csv"
mkdir "${RESULTS_DIR}/figures"''')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(data['samples']), 2)
        self.assertTrue(data['measurement_complete'])
        self.assertGreaterEqual(data['peak_rss_kib'], 96 * 1024)
        self.assertLess(data['peak_rss_kib'], 180 * 1024)
        self.assertLess(data['peak_rss_kib'], sum(s['max_rss_kib'] for s in data['samples']))
        self.assertGreater(data['elapsed_s'], 0)
        self.assertEqual(len(data['data_files']), 1)
        self.assertIsNotNone(data['figures_dir'])
        self.assertEqual(result.stdout.count('resource_summary='), 1)
        log = next(Path(data['results_dir']).glob('test_*.log')).read_text()
        self.assertIn('resource_peak_rss_gib=', log)

    def test_failure_keeps_exit_status_and_records_resources(self):
        result, data = self.run_fixture("ae_run python3 -c 'import sys; b=bytearray(32*1024*1024); sys.exit(7)'\necho should_not_run")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(data['exit_code'], 7)
        self.assertEqual(data['samples'][0]['exit_code'], 7)
        self.assertTrue(data['measurement_complete'])
        self.assertNotIn('should_not_run', result.stdout)

    def test_exec_alias_prints_one_summary(self):
        child = self.fixture('child.sh', 'ae_run python3 -c "b=bytearray(8*1024*1024)"')
        result, data = self.run_fixture('export AE_REUSE_RESULTS_DIR=1\nexec bash "$(dirname "$0")/child.sh" "$1"')
        self.assertTrue(child.exists())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count('resource_summary='), 1)
        self.assertEqual(len(list(Path(data['results_dir']).glob('resource_usage.*'))), 1)
        self.assertEqual(len(data['samples']), 1)

    def test_reused_results_measure_only_current_invocation(self):
        environment = dict(self.environment, AE_REUSE_RESULTS_DIR='1',
                           RESULTS_DIR=str(self.root / 'results' / 'reused'))
        (self.root / 'results').mkdir()
        first, previous = self.run_fixture("ae_run python3 -c 'b=bytearray(96*1024*1024)'", environment)
        second, current = self.run_fixture("ae_run python3 -c 'b=bytearray(8*1024*1024)'", environment)
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        self.assertLess(current['peak_rss_kib'], previous['peak_rss_kib'])
        self.assertEqual(len(current['samples']), 1)
        self.assertEqual(len(list(Path(current['results_dir']).glob('resource_usage.*/summary.json'))), 2)

    def test_missing_sample_is_unavailable_not_zero(self):
        result, data = self.run_fixture('touch "${AE_RESOURCE_METRICS_DIR}/command.incomplete"')
        self.assertEqual(result.returncode, 0)
        self.assertFalse(data['measurement_complete'])
        self.assertIsNone(data['peak_rss_kib'])
        self.assertIn('resource_peak_rss_gib=unavailable', result.stdout)

    def test_termination_keeps_signal_status(self):
        ready = self.root / 'ready'
        script = self.fixture('terminate.sh',
            'ae_run python3 -c \'import pathlib,time,sys; pathlib.Path(sys.argv[1]).touch(); time.sleep(60)\' "$(dirname "$0")/ready"')
        process = subprocess.Popen(['bash', str(script), str(HELPERS)], env=self.environment,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 10
            while not ready.exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue(ready.exists())
            process.send_signal(signal.SIGTERM)
            stdout, stderr = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 143, stderr)
            data = self.summary()
            self.assertEqual(data['exit_code'], 143)
            if not data['measurement_complete']:
                self.assertIsNone(data['peak_rss_kib'])
            self.assertEqual(stdout.count('resource_summary='), 1)
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()


if __name__ == '__main__':
    unittest.main()
