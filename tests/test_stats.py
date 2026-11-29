import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "build"))

import stats  # noqa: E402

FIXTURE = json.loads(
    (Path(__file__).parent / "fixtures" / "graphql_sample.json").read_text(encoding="utf-8")
)


def days(spec: dict[str, int]) -> list[dict]:
    return [{"date": d, "count": c} for d, c in spec.items()]


class StreakTests(unittest.TestCase):
    def test_current_streak_today_zero_counts_from_yesterday(self):
        series = days({"2026-11-25": 0, "2026-11-26": 2, "2026-11-27": 3, "2026-11-28": 0})
        self.assertEqual(stats.current_streak(series, date(2026, 11, 28)), 2)

    def test_current_streak_includes_today(self):
        series = days({"2026-11-26": 1, "2026-11-27": 3, "2026-11-28": 5})
        self.assertEqual(stats.current_streak(series, date(2026, 11, 28)), 3)

    def test_current_streak_broken(self):
        series = days({"2026-11-26": 4, "2026-11-27": 0, "2026-11-28": 0})
        self.assertEqual(stats.current_streak(series, date(2026, 11, 28)), 0)

    def test_longest_streak(self):
        series = days({"a1": 1, "a2": 2, "a3": 0, "a4": 1, "a5": 1, "a6": 1, "a7": 0, "a8": 3})
        self.assertEqual(stats.longest_streak(series), 3)

    def test_longest_streak_empty(self):
        self.assertEqual(stats.longest_streak([]), 0)


class LanguageTests(unittest.TestCase):
    def test_language_shares_sum_100_and_top5_plus_other(self):
        repos = FIXTURE["data"]["user"]["repositories"]["nodes"]
        shares = stats.language_shares(repos, top=5)
        names = [s["name"] for s in shares]
        self.assertEqual(names, ["Python", "Rust", "HTML", "C", "Shell", "Other"])
        self.assertAlmostEqual(sum(s["pct"] for s in shares), 100.0, places=6)
        self.assertEqual(shares[0]["pct"], 60.0)

    def test_language_shares_no_other_when_few(self):
        repos = [{"languages": {"edges": [{"size": 10, "node": {"name": "Go", "color": "#00ADD8"}}]}}]
        self.assertEqual(stats.language_shares(repos, top=5), [{"name": "Go", "pct": 100.0}])

    def test_language_shares_excludes_repos(self):
        repos = [
            {"name": "upstream-fork", "languages": {"edges": [{"size": 900, "node": {"name": "C++"}}]}},
            {"name": "mine", "languages": {"edges": [{"size": 100, "node": {"name": "Rust"}}]}},
        ]
        shares = stats.language_shares(repos, top=5, exclude={"upstream-fork"})
        self.assertEqual(shares, [{"name": "Rust", "pct": 100.0}])

    def test_language_shares_empty(self):
        self.assertEqual(stats.language_shares([], top=5), [])


class SummarizeTests(unittest.TestCase):
    def test_summarize_from_fixture(self):
        s = stats.summarize(FIXTURE, date(2026, 11, 28))
        self.assertEqual(
            set(s),
            {"generated_at", "contributions_last_year", "public_repos", "stars",
             "current_streak", "longest_streak", "languages", "calendar"},
        )
        self.assertEqual(s["stars"], 5)
        self.assertEqual(s["public_repos"], 3)
        self.assertEqual(s["contributions_last_year"], 12)
        self.assertEqual(s["current_streak"], 4)
        self.assertEqual(s["longest_streak"], 4)
        self.assertEqual(len(s["calendar"]), 2)
        self.assertEqual(s["calendar"][1][1], {"date": "2026-11-27", "count": 3})


class CliTests(unittest.TestCase):
    def test_cli_does_not_overwrite_on_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "stats.json"
            out.write_text('{"keep": true}', encoding="utf-8")
            with mock.patch.object(stats, "fetch", side_effect=OSError("network down")), \
                 mock.patch.dict("os.environ", {"GH_TOKEN": "x"}):
                code = stats.main(["--login", "someone", "--out", str(out)])
            self.assertEqual(code, 0)
            self.assertEqual(out.read_text(encoding="utf-8"), '{"keep": true}')

    def test_cli_does_not_overwrite_on_graphql_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "stats.json"
            out.write_text('{"keep": true}', encoding="utf-8")
            bad = {"errors": [{"message": "Bad credentials"}]}
            with mock.patch.object(stats, "fetch", return_value=bad), \
                 mock.patch.dict("os.environ", {"GH_TOKEN": "x"}):
                stats.main(["--login", "someone", "--out", str(out)])
            self.assertEqual(out.read_text(encoding="utf-8"), '{"keep": true}')

    def test_cli_writes_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "stats.json"
            with mock.patch.object(stats, "fetch", return_value=FIXTURE), \
                 mock.patch.dict("os.environ", {"GH_TOKEN": "x"}):
                stats.main(["--login", "someone", "--out", str(out)])
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["stars"], 5)


if __name__ == "__main__":
    unittest.main()
