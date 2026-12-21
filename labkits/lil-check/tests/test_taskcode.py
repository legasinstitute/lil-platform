import os
import tempfile
import unittest

from lilcheck import cli, taskcode

# Shared example: portal/tests/test_portal.py checks the same values.
EXAMPLE_KEY = "ABCD-EFGH-2345-WXYZ"  # gitleaks:allow (made-up test value)
EXAMPLE_CODE = taskcode.task_code(EXAMPLE_KEY, "cc-w01-m2")


class TaskCodeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["LIL_HOME"] = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_code_shape_and_stability(self):
        self.assertRegex(EXAMPLE_CODE, r"^TASK-[A-Z2-7]{5}-[A-Z2-7]{5}$")
        self.assertEqual(EXAMPLE_CODE, taskcode.task_code("abcdefgh2345wxyz", "cc-w01-m2"))
        self.assertNotEqual(EXAMPLE_CODE, taskcode.task_code(EXAMPLE_KEY, "cc-w01-m3"))
        self.assertEqual(EXAMPLE_CODE, "TASK-DM6CF-VNHV3")

    def test_login_and_footer(self):
        self.assertIn("lil-check login", taskcode.footer("cc-w01-m2"))
        self.assertEqual(cli.main(["login", "not a key"]), 2)
        self.assertEqual(cli.main(["login", "abcd efgh 2345 wxyz"]), 0)
        self.assertIn(EXAMPLE_CODE, taskcode.footer("cc-w01-m2"))
