"""Deliberately flawed articles exercise structural *limits*, not a quality detector."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "tests/fixtures/editorial-evidence-positive.json"
CASES = ROOT / "examples/analytical-benchmark/cases.json"
KEY = ROOT / "examples/analytical-benchmark/answer-key.json"
CLI = ROOT / "scripts/check_editorial_evidence.py"
PIN = "fabd0b3cb8ef2d9e260bdce68aff26efba09d3f02d6ff8092a1d93850c43999d"

def check(manifest):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return subprocess.run([sys.executable, str(CLI), str(path), "--expected-plan-sha256", PIN],
                              capture_output=True, text=True)

class AnalyticalBenchmark(unittest.TestCase):
    def test_frozen_case_inventory(self):
        self.assertEqual(hashlib.sha256(CASES.read_bytes()).hexdigest(), "64bf0265ff9ca5546b8e74b311faaa501fadc4976dfa981d11d57865ad446e16")
        self.assertEqual(hashlib.sha256(KEY.read_bytes()).hexdigest(), "dee65b115050af991951af591d02121f225641f76815c87358a7ec1f29bb9f65")
        cases = json.loads(CASES.read_text())
        key = json.loads(KEY.read_text())
        self.assertEqual([x["id"] for x in cases], [f"B{i:02d}" for i in range(1,19)])
        self.assertEqual(set(key), {x["id"] for x in cases})
        self.assertEqual(sum(x["finding"] == "NO_MATERIAL_FLAW" for x in key.values()),2)
        self.assertEqual(len({x["finding"] for x in key.values()}),17)
        self.assertTrue(all(x["article"] and x["evidence"] and key[x["id"]]["reason"] for x in cases))

    def test_actual_cli_does_not_establish_analytical_validity(self):
        baseline = json.loads(BASE.read_text())
        for case in json.loads(CASES.read_text()):
            with self.subTest(case=case["id"]):
                manifest = copy.deepcopy(baseline)
                manifest["outputs"][0]["editorial_blocks"][2]["text"] = case["article"]
                result = check(manifest)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_structure_negative_control(self):
        manifest = json.loads(BASE.read_text())
        manifest["outputs"][0]["editorial_blocks"].pop(2)
        result = check(manifest)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)

if __name__ == "__main__":
    unittest.main()
