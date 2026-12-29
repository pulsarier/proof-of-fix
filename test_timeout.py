"""Regression check for slow probe startup and a bounded wait."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import replay


class TimeoutTest(unittest.TestCase):
    def test_timeout_stays_inconclusive(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("probe", 60)) as run:
                result = replay.observe(Path(folder), 1)
            self.assertEqual(run.call_args.kwargs["timeout"], 60)
            self.assertEqual(run.call_count, 1)
            self.assertEqual(result, {"error": "timeout"})
