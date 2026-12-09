import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.filter_customers import within_limit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = PROJECT_ROOT / "src" / "filter_customers.py"


class TestSFilterCustomers(unittest.TestCase):

    def test_within_limit(self):
        line_near = {'longitude': '-6.2603', 'latitude': '53.3498'}
        # test with the coordinates of the Eiffel Tower
        line_far = {'longitude': '2.2944813000000295', 'latitude': '48.85837009999999'}
        self.assertTrue(within_limit(line_near, 100))
        self.assertFalse(within_limit(line_far, 100))

    def test_zero_limit_includes_the_office(self):
        self.assertTrue(within_limit({"latitude": 53.339428, "longitude": -6.257664}, 0))

    def test_antipodal_point(self):
        opposite = {"latitude": -53.339428, "longitude": 173.742336}
        self.assertFalse(within_limit(opposite, 20_000))
        self.assertTrue(within_limit(opposite, 20_020))


class TestCLI(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.input_file = self.directory / "customer records.jsonl"

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=self.directory,
            capture_output=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )

    def write_customers(self, *customers: dict) -> None:
        self.input_file.write_text(
            "".join(json.dumps(customer) + "\n" for customer in customers),
            encoding="utf-8",
        )

    def test_default_file_does_not_depend_on_working_directory(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(len(result.stdout.splitlines()), 16)

    def test_limit_only_uses_default_file(self):
        result = self.run_cli("0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_custom_limit_and_path_are_both_used_and_ids_sort_numerically(self):
        self.write_customers(
            {"user_id": 10, "name": "Mairéad", "latitude": 53.339428, "longitude": -6.257664},
            {"user_id": 2, "name": "Alex", "latitude": "53.339428", "longitude": "-6.257664"},
            {"user_id": 1, "name": "Casey", "latitude": 53.4, "longitude": -6.257664},
        )
        result = self.run_cli("0.5", self.input_file.name)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, "User ID: 2 Name : Alex\nUser ID: 10 Name : Mairéad\n")

    def test_invalid_limits_are_usage_errors(self):
        for value in ("not-a-number", "nan", "inf", "-1"):
            with self.subTest(value=value):
                result = self.run_cli(value)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("finite, nonnegative number", result.stderr)

    def test_missing_input_is_reported_on_stderr(self):
        result = self.run_cli("100", self.input_file.name)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn(self.input_file.name, result.stderr)

    def test_malformed_record_suppresses_output_and_does_not_echo_customer_data(self):
        valid = {"user_id": 5, "name": "Sensitive", "latitude": 53.339428, "longitude": -6.257664}
        cases = (
            ('{"name": "Sensitive"', "valid JSON object"),
            ("[]", "expected a JSON object"),
            (json.dumps({**valid, "user_id": "5"}), "user_id must be an integer"),
            (json.dumps({**valid, "user_id": True}), "user_id must be an integer"),
            (json.dumps({**valid, "latitude": 91}), "latitude must be a number"),
            (json.dumps({**valid, "longitude": "inf"}), "longitude must be a number"),
            (json.dumps({**valid, "name": "Sensitive\n"}), "printable characters"),
        )
        for record, error in cases:
            with self.subTest(error=error):
                self.input_file.write_text(json.dumps(valid) + "\n" + record, encoding="utf-8")
                result = self.run_cli("100", self.input_file.name)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn("line 2:", result.stderr)
                self.assertIn(error, result.stderr)
                self.assertNotIn("Sensitive", result.stderr)

    def test_invalid_encoding_is_reported_on_stderr(self):
        self.input_file.write_bytes(b"\xff")
        result = self.run_cli("100", self.input_file.name)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("valid UTF-8", result.stderr)


if __name__ == '__main__':
    unittest.main()
