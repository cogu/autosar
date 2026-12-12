"""Unit tests for package version attribute."""

import os
import sys
import tomllib
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))
import autosar  # noqa: E402


class VersionTests(unittest.TestCase):

    def test_version_attribute(self):
        self.assertIsInstance(autosar.__version__, str)
        self.assertTrue(len(autosar.__version__) > 0)
        self.assertIn("__version__", autosar.__all__)

    def test_pyproject_dynamic_version(self):
        pyproject_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../pyproject.toml'))
        with open(pyproject_path, "rb") as fp:
            data = tomllib.load(fp)
        self.assertIn("version", data["project"]["dynamic"])
        self.assertEqual(data["tool"]["setuptools"]["dynamic"]["version"], {"attr": "autosar.__version__"})


if __name__ == '__main__':
    unittest.main()
