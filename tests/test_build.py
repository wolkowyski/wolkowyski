import json
import re
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "build"))

import build  # noqa: E402

VARIANTS = ["a"]
EXTERNAL = re.compile(r'(?:href|src)="(https?:[^"]*)"|url\((https?:[^)]*)\)')


class BuildCase(unittest.TestCase):
    """Runs the real builder in a temp copy of the repo content."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copy(REPO / "profile.json", self.tmp / "profile.json")
        (self.tmp / "data").mkdir()
        shutil.copy(REPO / "data" / "stats.json", self.tmp / "data" / "stats.json")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def profile(self) -> dict:
        return json.loads((self.tmp / "profile.json").read_text(encoding="utf-8"))

    def save_profile(self, data: dict) -> None:
        (self.tmp / "profile.json").write_text(json.dumps(data), encoding="utf-8")

    def run_build(self, *args: str) -> None:
        build.main(list(args), root=self.tmp)

    def svgs(self, variant: str) -> list[Path]:
        files = sorted((self.tmp / "assets" / variant).rglob("*.svg"))
        self.assertTrue(files, f"no SVGs generated for {variant}")
        return files


class GeneratedSvgTests(BuildCase):
    def test_every_svg_is_valid_xml_light_and_dark(self):
        for variant in VARIANTS:
            self.run_build("--only", variant)
            light = {p.name for p in (self.tmp / "assets" / variant / "light").glob("*.svg")}
            dark = {p.name for p in (self.tmp / "assets" / variant / "dark").glob("*.svg")}
            self.assertEqual(light, dark)
            for svg in self.svgs(variant):
                ET.fromstring(svg.read_text(encoding="utf-8"))

    def test_no_external_urls_in_svgs(self):
        for variant in VARIANTS:
            self.run_build("--only", variant)
            for svg in self.svgs(variant):
                self.assertIsNone(EXTERNAL.search(svg.read_text(encoding="utf-8")), svg.name)

    def test_svg_size_budget(self):
        for variant in VARIANTS:
            self.run_build("--only", variant)
            for svg in self.svgs(variant):
                self.assertLess(svg.stat().st_size, 250_000, svg.name)


class ReadmeTests(BuildCase):
    def test_readme_has_picture_for_each_asset(self):
        self.run_build("--main", "a")
        readme = (self.tmp / "README.md").read_text(encoding="utf-8")
        for svg in (self.tmp / "assets" / "a" / "light").glob("*.svg"):
            self.assertIn(f'srcset="assets/a/dark/{svg.name}"', readme)
            self.assertIn(f'src="assets/a/light/{svg.name}"', readme)

    def test_build_without_stats_file(self):
        (self.tmp / "data" / "stats.json").unlink()
        self.run_build("--only", "a")
        self.assertTrue((self.tmp / "README.md").exists())


if __name__ == "__main__":
    unittest.main()
