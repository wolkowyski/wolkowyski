import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "build"))

import svgkit  # noqa: E402

LONG_TEXT = (
    "Live RAM and CPU per NUMA node for Windows and Linux, including the "
    "memory-only nodes Task Manager hides, with history charts and topology."
)


class EscapeTests(unittest.TestCase):
    def test_esc_special_chars(self):
        self.assertEqual(svgkit.esc('A & <b> "c"'), "A &amp; &lt;b&gt; &quot;c&quot;")


class MeasureTests(unittest.TestCase):
    def test_wrap_respects_width(self):
        lines = svgkit.wrap(LONG_TEXT, "mono-400", 13, 300)
        self.assertGreater(len(lines), 1)
        for line in lines:
            self.assertLessEqual(svgkit.text_width(line, "mono-400", 13), 300)
        self.assertEqual(" ".join(lines), LONG_TEXT)

    def test_wrap_breaks_word_longer_than_line(self):
        word = "demo-idempotencia-concurrencia-and-more"
        lines = svgkit.wrap(f"short {word} tail", "grotesk-800", 20, 150)
        self.assertEqual(lines[0], "short")
        self.assertEqual(lines[-1], "tail")
        self.assertEqual("".join(lines[1:-1]), word)
        for line in lines:
            self.assertLessEqual(svgkit.text_width(line, "grotesk-800", 20), 150)

    def test_width_unknown_glyph_fallback(self):
        self.assertEqual(
            svgkit.text_width("漢", "mono-400", 10), svgkit.text_width("n", "mono-400", 10)
        )

    def test_width_accents(self):
        self.assertGreater(svgkit.text_width("Semántica", "grotesk-400", 16), 0)


class TextTests(unittest.TestCase):
    def test_text_escapes_and_sets_font(self):
        el = svgkit.text(10, 20, "A & B", "mono-600", 12, "#111", anchor="end", spacing=2, cls="rise d1")
        node = ET.fromstring(el)
        self.assertEqual(node.text, "A & B")
        self.assertEqual(node.get("font-weight"), "600")
        self.assertIn("BW Mono", node.get("font-family"))
        self.assertEqual(node.get("text-anchor"), "end")
        self.assertEqual(node.get("letter-spacing"), "2")
        self.assertEqual(node.get("class"), "rise d1")


class ImageTests(unittest.TestCase):
    def test_image_uri_missing_returns_none(self):
        self.assertIsNone(svgkit.image_uri(Path("does/not/exist.png"), 100, 100))
        self.assertIsNone(svgkit.image_uri(None, 100, 100))


class ImageFileTests(unittest.TestCase):
    def test_image_uri_non_image_returns_none(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "cert.pdf"
            pdf.write_bytes(b"%PDF-1.4 not an image")
            self.assertIsNone(svgkit.image_uri(pdf, 100, 100))


class DocumentTests(unittest.TestCase):
    def test_document_is_valid_xml_and_has_reduced_motion(self):
        doc = svgkit.document(
            1000, 200, '<text x="0" y="20">Hi &amp; bye</text>', svgkit.font_css("mono-400"), "Label & co"
        )
        root = ET.fromstring(doc)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn("prefers-reduced-motion", doc)
        self.assertIn('aria-label="Label &amp; co"', doc)

    def test_font_css_embeds_data_uri(self):
        doc = svgkit.document(100, 20, svgkit.text(0, 10, "Hi", "grotesk-800", 12, "#000"),
                              svgkit.font_css("grotesk-800"), "x")
        self.assertIn("@font-face", doc)
        self.assertIn("data:font/ttf;base64,", doc)
        self.assertIn('"BW Grotesk"', doc)

    def test_output_is_deterministic_across_runs(self):
        import time

        def render():
            svgkit._subset_b64.cache_clear()
            return svgkit.document(100, 20, svgkit.text(0, 10, "Same", "mono-400", 12, "#000"),
                                   svgkit.font_css("mono-400"), "x")
        first = render()
        time.sleep(1.1)  # fontTools stamps head.modified with the current second
        self.assertEqual(first, render())

    def test_output_independent_of_zlib_build(self):
        """CI (Ubuntu zlib) and Windows (zlib-ng) must produce identical bytes."""
        import zlib
        from unittest import mock

        def render():
            svgkit._subset_b64.cache_clear()
            return svgkit.document(100, 20, svgkit.text(0, 10, "Same", "mono-400", 12, "#000"),
                                   svgkit.font_css("mono-400"), "x")
        first = render()
        real = zlib.compress
        with mock.patch("zlib.compress", lambda data, level=-1, **kw: real(data, 1)):
            second = render()
        svgkit._subset_b64.cache_clear()
        self.assertEqual(first, second)

    def test_fonts_are_subset_to_the_text_used(self):
        full = len((svgkit.CACHE / "grotesk-800.woff.b64").read_text(encoding="ascii"))
        doc = svgkit.document(100, 20, svgkit.text(0, 10, "Braian", "grotesk-800", 12, "#000"),
                              svgkit.font_css("grotesk-800"), "x")
        embedded = doc.split("base64,")[1].split(")")[0]
        self.assertLess(len(embedded), full / 3)


if __name__ == "__main__":
    unittest.main()
