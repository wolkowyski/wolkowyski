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

VARIANTS = ["a", "b"]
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

    def test_variant_readme_uses_relative_assets(self):
        self.run_build("--main", "a")
        other = (self.tmp / "variants" / "README-B.md").read_text(encoding="utf-8")
        for svg in (self.tmp / "assets" / "b" / "light").glob("*.svg"):
            self.assertIn(f'srcset="../assets/b/dark/{svg.name}"', other)

    def test_switch_main_variant(self):
        self.run_build("--main", "b")
        main = (self.tmp / "README.md").read_text(encoding="utf-8")
        self.assertIn('src="assets/b/light/header.svg"', main)
        self.assertNotIn("assets/a/", main)
        self.assertIn('src="../assets/a/light/header.svg"',
                      (self.tmp / "variants" / "README-A.md").read_text(encoding="utf-8"))
        self.assertFalse((self.tmp / "variants" / "README-B.md").exists())
        self.assertEqual(self.profile()["main_variant"], "b")

    def test_build_without_stats_file(self):
        (self.tmp / "data" / "stats.json").unlink()
        self.run_build("--only", "a")
        self.assertTrue((self.tmp / "README.md").exists())


import svgkit  # noqa: E402
import theme_a  # noqa: E402
import theme_b  # noqa: E402

SVG_NS = "{http://www.w3.org/2000/svg}"


def overflows(svg: str) -> list[str]:
    """Texts whose measured extent leaves the viewBox."""
    root = ET.fromstring(svg)
    vb_w = float(root.get("viewBox").split()[2])
    bad = []
    for node in root.iter(f"{SVG_NS}text"):
        width = svgkit.text_width(node.text or "", font_key(node), float(node.get("font-size")),
                                  float(node.get("letter-spacing") or 0))
        x = float(node.get("x"))
        anchor = node.get("text-anchor") or "start"
        left, right = {"start": (x, x + width), "end": (x - width, x),
                       "middle": (x - width / 2, x + width / 2)}[anchor]
        if left < -0.5 or right > vb_w + 0.5:
            bad.append(f"{node.text!r} [{left:.0f}, {right:.0f}] / {vb_w:.0f}")
    return bad


def text_nodes(svg: str, size: str) -> list:
    return [n for n in ET.fromstring(svg).iter(f"{SVG_NS}text") if n.get("font-size") == size]

SHORT = {"title": "Tiny", "area": "backend", "description": "Short text.", "stack": "Go",
         "url": "https://example.com/a", "image": None, "extra_links": []}
LONG = dict(SHORT, description="word " * 80)


def font_key(node) -> str:
    family = "grotesk" if "Grotesk" in node.get("font-family") else "mono"
    return f"{family}-{node.get('font-weight')}"


class CardTests(unittest.TestCase):
    def height(self, svg: str) -> float:
        return float(ET.fromstring(svg).get("height"))

    def test_long_description_grows_card(self):
        short = theme_a.project_card(SHORT, "light", "BE-01")
        long = theme_a.project_card(LONG, "light", "BE-01")
        self.assertGreater(self.height(long), self.height(short))
        root = ET.fromstring(long)
        for node in root.iter("{http://www.w3.org/2000/svg}text"):
            if node.get("text-anchor") in (None, "start"):
                right = float(node.get("x")) + svgkit.text_width(
                    node.text or "", font_key(node), float(node.get("font-size")),
                    float(node.get("letter-spacing") or 0))
                self.assertLessEqual(right, theme_a.CARD_W, node.text)

    def test_cards_share_height_when_given(self):
        svg = theme_a.project_card(SHORT, "dark", "BE-01", height=640)
        self.assertEqual(self.height(svg), 640)

    def test_missing_image_renders_placeholder(self):
        card = theme_a.project_card(dict(SHORT, image="assets/media/nope.png"), "light", "BE-01")
        ET.fromstring(card)
        self.assertIn("FIG.", card)
        self.assertNotIn("<image", card)

    def test_special_chars_in_titles(self):
        card = theme_a.project_card(dict(SHORT, title="Idempotency & Concurrency — Semántica"), "dark", "BE-01")
        ET.fromstring(card)
        self.assertIn("&amp;", card)

    def test_telemetry_without_stats_says_pending(self):
        svg = theme_a.telemetry(None, "light")
        ET.fromstring(svg)
        self.assertIn("STATS PENDING", svg)
        texts = [n.text or "" for n in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")]
        self.assertFalse(any(t.strip().isdigit() for t in texts), texts)

    def test_telemetry_with_stats_shows_real_numbers(self):
        stats = json.loads((REPO / "data" / "stats.json").read_text(encoding="utf-8"))
        svg = theme_a.telemetry(stats, "dark")
        self.assertIn(str(stats["contributions_last_year"]), svg)
        self.assertIn(stats["languages"][0]["name"], svg)


class ContentReadmeTests(BuildCase):
    def test_details_only_when_non_featured(self):
        # independent of the real profile: start with every certificate featured
        data = self.profile()
        for cert in data["certificates"]:
            cert["featured"] = True
        self.save_profile(data)
        self.run_build("--main", "a")
        self.assertNotIn("<details>", (self.tmp / "README.md").read_text(encoding="utf-8"))
        data["certificates"][-1]["featured"] = False
        self.save_profile(data)
        self.run_build("--main", "a")
        self.assertIn("<details>", (self.tmp / "README.md").read_text(encoding="utf-8"))

    def test_extra_links_render_as_pills(self):
        self.run_build("--main", "a")
        readme = (self.tmp / "README.md").read_text(encoding="utf-8")
        for item in self.profile()["projects"] + self.profile()["coursework"]:
            for link in item["extra_links"]:
                self.assertIn(f'href="{link["url"]}"', readme)

    def test_every_project_course_and_cert_is_linked_or_shown(self):
        self.run_build("--main", "a")
        readme = (self.tmp / "README.md").read_text(encoding="utf-8")
        for item in self.profile()["projects"] + self.profile()["coursework"]:
            self.assertIn(f'href="{item["url"]}"', readme)
        light = {p.stem for p in (self.tmp / "assets" / "a" / "light").glob("cert-*.svg")}
        self.assertEqual(len(light), len(self.profile()["certificates"]))

    def test_card_alt_text_carries_title_stack_and_description(self):
        # a screen reader or a broken image still gets the whole card, not just its title
        profile = self.profile()
        for variant in VARIANTS:
            self.run_build("--main", variant)
            alts = re.findall(r'alt="([^"]*)"', (self.tmp / "README.md").read_text(encoding="utf-8"))
            for item in profile["projects"]:
                parts = [item["title"], item["stack"], item["description"]]
                self.assertTrue(any(all(build.readme.esc(p) in alt for p in parts) for alt in alts),
                                f"{variant}: no full alt for {item['title']}")
            for item in profile["coursework"]:
                parts = [item["title"], item["course"], item["highlight"]]
                self.assertTrue(any(all(build.readme.esc(p) in alt for p in parts) for alt in alts),
                                f"{variant}: no full alt for {item['title']}")


LONG_TITLE = "Distributed rate limiter and idempotent payment gateway with exactly-once semantics"


class OverflowTests(BuildCase):
    def adversarial_profile(self) -> dict:
        data = self.profile()
        data["person"]["role"] = "Backend Developer & Platform Engineer · Information Systems Engineering student @ UTN FRRe"
        data["focus"] = ["designing very low-latency, horizontally scalable APIs for payments and bookings"] + data["focus"]
        for item in data["projects"]:
            item["title"] = LONG_TITLE
            item["stack"] = " · ".join(["PostgreSQL", "Kubernetes", "Terraform"] * 5)
        data["projects"][0]["title"] = "demo-idempotencia-concurrencia-postgres"
        for item in data["coursework"]:
            item["title"] = LONG_TITLE
        for cert in data["certificates"]:
            cert["title"] = "Introducción-a-la-Programación-Avanzada"
            cert["year"] = 2025
        return data

    def test_nothing_overflows_with_adversarial_content(self):
        self.save_profile(self.adversarial_profile())
        self.run_build()
        for variant in VARIANTS:
            for svg in self.svgs(variant):
                self.assertEqual(overflows(svg.read_text(encoding="utf-8")), [], svg.name)

    def test_b_index_title_stays_left_of_stack_column(self):
        item = dict(SHORT, title=LONG_TITLE, stack=" · ".join(["PostgreSQL"] * 12))
        svg = theme_b.index_row(item, 1, "dark")
        for node in text_nodes(svg, "17"):
            self.assertLessEqual(float(node.get("x")) + svgkit.text_width(node.text, "mono-600", 17),
                                 theme_b.W - theme_b.STACK_COL_W - 10)
        stack_bottom = max(float(n.get("y")) for n in text_nodes(svg, "10.5"))
        self.assertLess(stack_bottom, float(ET.fromstring(svg).get("height")) - 8)

    def test_b_course_title_does_not_hit_course_label(self):
        item = {"year": "2025", "course": "Sintaxis y Semántica de los Lenguajes", "title": LONG_TITLE,
                "highlight": "x", "url": "https://example.com", "extra_links": []}
        svg = theme_b.course_row(item, 1, "light")
        label = next(n for n in ET.fromstring(svg).iter(f"{SVG_NS}text") if n.get("text-anchor") == "end")
        label_left = float(label.get("x")) - svgkit.text_width(label.text, "mono-400", 10, 1)
        for node in text_nodes(svg, "15.5"):
            self.assertLess(float(node.get("x")) + svgkit.text_width(node.text, "mono-600", 15.5), label_left - 10)

    def test_a_header_role_wraps_left_of_pinout_chip(self):
        data = self.adversarial_profile()
        svg = theme_a.header(data, "light")
        for node in text_nodes(svg, "18"):
            self.assertLessEqual(float(node.get("x")) + svgkit.text_width(node.text, "grotesk-400", 18),
                                 theme_a.HEADER_TEXT_MAX)

    def test_build_without_stats_says_pending_in_every_variant(self):
        (self.tmp / "data" / "stats.json").unlink()
        self.run_build()
        for variant in VARIANTS:
            self.assertIn("STATS PENDING",
                          (self.tmp / "assets" / variant / "light" / "telemetry.svg").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
