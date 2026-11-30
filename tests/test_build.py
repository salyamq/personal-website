"""Unit tests for build.py (review finding R-10).

Run: uv run --with-requirements requirements-dev.txt python -m unittest tests/test_build.py
"""
import copy
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import build  # noqa: E402


class ContentChecks(unittest.TestCase):
    def setUp(self):
        self.content = build.load_content()

    def test_real_content_is_valid(self):
        self.assertEqual(build.check(self.content), [])

    def test_null_value_is_rejected(self):
        broken = copy.deepcopy(self.content)
        broken["ru"]["home"]["intro"] = None  # reviewer: rendered as "None" before
        problems = build.check(broken)
        self.assertTrue(any("home.intro" in p for p in problems), problems)

    def test_number_value_is_rejected(self):
        broken = copy.deepcopy(self.content)
        for lang in build.LANGS:
            broken[lang]["home"]["role"] = 42
        problems = build.check(broken)
        self.assertTrue(any("home.role" in p for p in problems), problems)

    def test_missing_key_in_one_language_is_rejected(self):
        broken = copy.deepcopy(self.content)
        del broken["kk"]["contact"]["subject"]
        self.assertTrue(any("kk: missing contact.subject" in p for p in build.check(broken)))

    def test_forbidden_content_is_rejected(self):
        broken = copy.deepcopy(self.content)
        broken["en"]["home"]["intro"] += " My GPA is high."
        self.assertTrue(any("GPA" in p for p in build.check(broken)))


class StagedBuild(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.dist = self.tmp / "dist"
        self.dist.mkdir()
        (self.dist / "marker.txt").write_text("previous build")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_successful_build_replaces_output(self):
        pages = build.render_site(build.load_content(), self.dist)
        self.assertEqual(pages, 20)
        self.assertFalse((self.dist / "marker.txt").exists())
        self.assertTrue((self.dist / "kk" / "contact.html").exists())
        self.assertTrue((self.dist / ".htaccess").exists())
        self.assertEqual(list(self.tmp.glob("*.tmp*")), [])

    def test_failed_render_keeps_previous_output(self):
        broken = copy.deepcopy(build.load_content())
        for lang in build.LANGS:  # same key removed everywhere: passes parity, fails in the template
            del broken[lang]["contact"]["subject"]
        with self.assertRaises(Exception):
            build.render_site(broken, self.dist)
        self.assertEqual((self.dist / "marker.txt").read_text(), "previous build")
        self.assertEqual(list(self.tmp.glob("*.tmp*")), [])


if __name__ == "__main__":
    unittest.main()
