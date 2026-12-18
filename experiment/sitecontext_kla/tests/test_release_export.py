import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "export_sitecontext_release.py"
SPEC = importlib.util.spec_from_file_location("export_sitecontext_release", SCRIPT)
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class ReleaseExportTests(unittest.TestCase):
    def test_average_precision_handles_ties(self):
        self.assertAlmostEqual(release.average_precision([0.9, 0.8, 0.8], [1, 0, 1]), 5 / 6)

    def test_prediction_rows_match_sites_and_labels(self):
        sites = {("P1", 3): {"label": "1"}, ("P2", 7): {"label": "0"}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "predictions.csv"
            with path.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["accession", "position_1based", "label", "score"])
                writer.writerow(["P1", 3, 1, 0.8])
                writer.writerow(["P2", 7, 0, 0.2])
            self.assertEqual(release.read_predictions(path, sites), {("P1", 3): 0.8, ("P2", 7): 0.2})
            sites[("P1", 3)]["label"] = "0"
            with self.assertRaisesRegex(ValueError, "label mismatch"):
                release.read_predictions(path, sites)


if __name__ == "__main__":
    unittest.main()
