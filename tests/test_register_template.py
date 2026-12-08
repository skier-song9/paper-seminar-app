import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".codex/skills/deck-template/scripts/register_template.py"
sys.path.insert(0, str(SCRIPT.parent))

import register_template as rt  # noqa: E402


class TestRegisterTemplate(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._orig = (rt.TEMPLATES, rt.REGISTRY)
        rt.TEMPLATES = self.tmp / "templates"
        rt.REGISTRY = self.tmp / "registry.json"
        self.fake = self.tmp / "my deck.pptx"
        try:  # a real deck when python-pptx is present, else any bytes (layouts.md becomes a stub)
            from pptx import Presentation
            Presentation().save(str(self.fake))
        except ImportError:
            self.fake.write_bytes(b"not a real pptx")

    def tearDown(self):
        rt.TEMPLATES, rt.REGISTRY = self._orig
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_register_copies_and_lists(self):
        rc = rt.main(["register", "demo", str(self.fake), "--notes", "test"])
        self.assertEqual(rc, 0)
        d = rt.TEMPLATES / "demo"
        self.assertTrue((d / "template.pptx").is_file())
        self.assertTrue((d / "layouts.md").is_file())
        self.assertTrue((d / "style.md").is_file())
        reg = json.loads(rt.REGISTRY.read_text())
        self.assertEqual(reg["templates"]["demo"]["file"], "templates/demo/template.pptx")
        self.assertEqual(reg["templates"]["demo"]["notes"], "test")
        self.assertEqual(rt.main(["list"]), 0)
        self.assertEqual(rt.main(["show", "demo"]), 0)

    def test_refuses_overwrite_without_force(self):
        self.assertEqual(rt.main(["register", "demo", str(self.fake)]), 0)
        self.assertEqual(rt.main(["register", "demo", str(self.fake)]), 1)
        self.assertEqual(rt.main(["register", "demo", str(self.fake), "--force"]), 0)

    def test_rejects_bad_name_and_file(self):
        self.assertEqual(rt.main(["register", "Bad Name", str(self.fake)]), 2)
        self.assertEqual(rt.main(["register", "demo", str(self.tmp / "missing.pptx")]), 2)

    def test_list_without_registry(self):
        self.assertFalse(rt.REGISTRY.exists())
        self.assertEqual(rt.main(["list"]), 0)
        self.assertEqual(rt.main(["show", "demo"]), 1)


if __name__ == "__main__":
    unittest.main()
