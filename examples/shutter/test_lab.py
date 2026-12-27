"""Numbers used by the shutter storyboard."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("shutter_lab", Path(__file__).with_name("lab.py"))
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)


class Check(unittest.TestCase):
    def test_examples(self):
        for a, b, result in [(600, 0.5, 300), (600, 0.05, 30), (0, 1, 0)]:
            with self.subTest(a=a, b=b):
                self.assertAlmostEqual(lab.measure(a, b), result, places=5)

    def test_reject_bad_inputs(self):
        for invalid in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                lab.measure(invalid, 0.5)
