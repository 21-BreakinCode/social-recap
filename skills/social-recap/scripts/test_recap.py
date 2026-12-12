"""Unit tests for the date filter, the parser and the counts. Run: python3 -m unittest discover -s <scripts> -p 'test_*.py' -v"""
import datetime
import unittest

import analyze
import build_notebook
import links
import parse

START, END = datetime.date(2026, 11, 1), datetime.date(2026, 11, 30)


def post(date, source="ig", text=""):
    return {"source": source, "id": date, "date": date, "text": text, "media": []}


class DateRangeTest(unittest.TestCase):
    def test_post_on_start_date_is_kept(self):
        self.assertTrue(parse.in_range(post("2026-11-01T00:00"), START, END))

    def test_post_on_end_date_is_kept(self):
        self.assertTrue(parse.in_range(post("2026-11-30T23:59"), START, END))

    def test_post_one_day_before_start_is_dropped(self):
        self.assertFalse(parse.in_range(post("2026-10-31T23:59"), START, END))

    def test_post_one_day_after_end_is_dropped(self):
        self.assertFalse(parse.in_range(post("2026-12-01T00:00"), START, END))


class ParserTest(unittest.TestCase):
    def test_story_frame_takes_the_reel_user_and_other_accounts_are_skipped(self):
        document = {"data": [
            {"reel_type": "highlight_reel", "user": {"username": "nasa"}, "items": [{"pk": "1", "taken_at": 1796000000, "user": {"pk": "9"}}]},
            {"code": "X", "taken_at": 1796000001, "user": {"username": "someone_else"}},
        ]}
        users = [item["user"]["username"] for item in parse.iter_media_dicts(document)]
        self.assertEqual(users, ["nasa", "someone_else"])

    def test_post_has_the_five_schema_keys(self):
        item = {"code": "ABC", "taken_at": 1796000000, "user": {"username": "nasa"}, "caption": {"text": " hi "}}
        self.assertEqual(tuple(parse.to_post(item, "ig")), parse.POST_KEYS)
        self.assertEqual(parse.to_post(item, "ig")["text"], "hi")


class CountTest(unittest.TestCase):
    def test_counts_by_source(self):
        posts = [post("2026-11-02T10:00", "ig"), post("2026-11-02T11:00", "threads"), post("2026-11-03T11:00", "threads")]
        self.assertEqual(analyze.count_by_source(posts), {"ig": 1, "highlight": 0, "threads": 2})

    def test_counts_by_hour(self):
        hours = analyze.count_by_hour([post("2026-11-02T00:10"), post("2026-11-02T00:50"), post("2026-11-02T23:00")])
        self.assertEqual((len(hours), hours[0], hours[23], sum(hours)), (24, 2, 1, 3))

    def test_longest_streak_counts_calendar_days(self):
        days = [datetime.date(2026, 11, d) for d in (1, 2, 3, 3, 5, 6)]
        self.assertEqual(analyze.longest_streak(days), 3)
        self.assertEqual(analyze.longest_streak([]), 0)

    def test_top_words_merge_possessives_and_skip_filler(self):
        rows = analyze.top_words([["NASA's", "the", "galaxy"], ["NASA’s", "謝謝", "的"]], ["ig", "threads"], {"the"})
        counts = {row["word"]: (row["n"], row["ig"], row["threads"]) for row in rows}
        self.assertEqual(counts["nasa"], (2, 1, 1))
        self.assertIn("謝謝", counts)
        self.assertNotIn("the", counts)
        self.assertNotIn("的", counts)


class LedeTest(unittest.TestCase):
    def test_lede_skips_sources_with_no_posts(self):
        stats = {"total": 5, "start": "2026-11-01", "end": "2026-11-30", "by_source": {"ig": 3, "highlight": 0, "threads": 2}}
        lede = build_notebook.lede_text(build_notebook.LABELS["en"], stats)
        self.assertEqual(lede, "5 posts between 2026-11-01 and 2026-11-30: 3 Instagram posts and 2 Threads posts.")

    def test_lede_lists_three_sources(self):
        stats = {"total": 6, "start": "a", "end": "b", "by_source": {"ig": 1, "highlight": 2, "threads": 3}}
        self.assertIn("1 Instagram posts, 2 story highlight frames and 3 Threads posts", build_notebook.lede_text(build_notebook.LABELS["en"], stats))


class LinksTest(unittest.TestCase):
    def test_profile_links_of_both_sites(self):
        self.assertEqual(links.resolve(["https://www.instagram.com/nasa/?hl=en", "https://www.threads.net/@nasa.gov"]), {"ig": "nasa", "threads": "nasa.gov"})

    def test_link_without_scheme_and_bare_handle(self):
        self.assertEqual(links.resolve(["threads.com/@nasa"]), {"ig": None, "threads": "nasa"})
        self.assertEqual(links.resolve(["@nasa"]), {"ig": "nasa", "threads": None})

    def test_story_link_gives_its_profile(self):
        self.assertEqual(links.site_and_handle("https://www.instagram.com/stories/nasa/3512345678/"), ("ig", "nasa"))

    def test_post_and_highlight_links_are_refused(self):
        for link in ("https://www.instagram.com/p/C1abc/", "https://www.instagram.com/stories/highlights/1789/", "https://www.threads.com/search"):
            with self.assertRaises(ValueError):
                links.site_and_handle(link)

    def test_other_sites_and_two_profiles_are_refused(self):
        with self.assertRaises(ValueError):
            links.site_and_handle("https://x.com/nasa")
        with self.assertRaises(ValueError):
            links.resolve(["instagram.com/nasa", "instagram.com/esa"])


if __name__ == "__main__":
    unittest.main()
