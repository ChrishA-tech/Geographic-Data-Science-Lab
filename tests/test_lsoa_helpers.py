"""Tiny-fixture tests for the LSOA starter helpers.

The script has no .py extension and its heavy geospatial imports happen
inside functions, so it can be loaded directly with the standard library.
"""

import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "lsoa spatial starter"
loader = importlib.machinery.SourceFileLoader("lsoa_starter", str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
lsoa = importlib.util.module_from_spec(spec)
loader.exec_module(lsoa)


class CheckFileTests(unittest.TestCase):
    def test_missing_file_raises_data_error(self):
        with self.assertRaises(lsoa.DataError):
            lsoa.check_file("does-not-exist.csv", "Points", {".csv"})

    def test_empty_and_wrong_extension_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "points.csv"
            empty.touch()
            with self.assertRaises(lsoa.DataError):
                lsoa.check_file(str(empty), "Points", {".csv"})
            wrong = Path(tmp) / "points.json"
            wrong.write_text("x")
            with self.assertRaises(lsoa.DataError):
                lsoa.check_file(str(wrong), "Points", {".csv"})

    def test_valid_file_returned(self):
        with tempfile.TemporaryDirectory() as tmp:
            points = Path(tmp) / "points.csv"
            points.write_text("Longitude,Latitude\n-2.98,53.41\n")
            self.assertEqual(lsoa.check_file(str(points), "Points", {".csv"}), points)


class FindColumnTests(unittest.TestCase):
    def test_finds_code_and_name_columns(self):
        columns = ["LSOA21CD", "LSOA21NM", "geometry"]
        self.assertEqual(lsoa.find_column(columns, "LSOA", "CD", "code"), "LSOA21CD")
        self.assertEqual(lsoa.find_column(columns, "LSOA", "NM", "name"), "LSOA21NM")

    def test_missing_column_raises_data_error(self):
        with self.assertRaises(lsoa.DataError):
            lsoa.find_column(["geometry"], "LSOA", "CD", "code")


class ParseArgsTests(unittest.TestCase):
    def test_defaults(self):
        args = lsoa.parse_args(["--lsoa", "a.gpkg", "--points", "b.csv"])
        self.assertEqual(args.lon, "Longitude")
        self.assertEqual(args.lat, "Latitude")
        self.assertEqual(args.out, "results")
        self.assertIsNone(args.region)


if __name__ == "__main__":
    unittest.main()
