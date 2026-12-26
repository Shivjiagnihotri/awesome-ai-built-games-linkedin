import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import update_games  # noqa: E402


class TestUpdateGames(unittest.TestCase):
    def test_normalize_url(self):
        self.assertEqual(
            update_games.normalize_url("https://www.Example.com/game/?utm_source=linkedin&b=2&a=1#play"),
            "https://example.com/game?a=1&b=2",
        )
        self.assertEqual(
            update_games.normalize_url("https://grand-theft-nacho.vercel.app/"),
            "https://grand-theft-nacho.vercel.app",
        )

    def test_is_blocked_domain_and_paths(self):
        self.assertTrue(update_games.is_blocked_domain("https://www.youtube.com/watch?v=123"))
        self.assertTrue(update_games.is_blocked_domain("https://github.com/user/repo"))
        self.assertTrue(update_games.is_blocked_domain("https://example.com/image.png"))
        self.assertTrue(update_games.is_blocked_domain("https://example.dev/blog/my-post"))
        self.assertTrue(update_games.is_blocked_domain("https://example.com/ai-gaming-workshop/"))
        self.assertFalse(update_games.is_blocked_domain("https://ianmolagarwal.github.io/thwip/"))
        self.assertFalse(update_games.is_blocked_domain("https://my-game.onrender.com"))
        self.assertFalse(update_games.is_blocked_domain("https://my-game.pages.dev"))
        self.assertFalse(update_games.is_blocked_domain("https://grand-theft-nacho.vercel.app"))

    def test_is_preferred_game_host(self):
        self.assertTrue(update_games.is_preferred_game_host("https://cool-game.onrender.com"))
        self.assertTrue(update_games.is_preferred_game_host("https://trick-or-clawd.claudepages.dev/"))
        self.assertTrue(update_games.is_preferred_game_host("https://my-game.pages.dev"))
        self.assertFalse(update_games.is_preferred_game_host("https://random-company.com"))

    def test_extract_creator_name(self):
        self.assertEqual(
            update_games.extract_creator_name(
                "Jeremiah Daws on LinkedIn: Built a game with AI!",
                "https://www.linkedin.com/posts/jeremiahdaws_ai-game-123",
            ),
            "Jeremiah Daws",
        )
        self.assertEqual(
            update_games.extract_creator_name(
                "",
                "https://www.linkedin.com/posts/jane-doe_vibe-coded-game-activity-123456",
            ),
            "Jane Doe",
        )

    def test_resolve_lnkd_in_interstitial(self):
        session = MagicMock()
        resp = MagicMock()
        resp.url = "https://lnkd.in/abc123"
        resp.text = (
            '<html><body><a data-tracking-control-name="external_url_click" '
            'href="https://my-ai-game.onrender.com">Continue</a></body></html>'
        )
        session.get.return_value = resp

        resolved = update_games.resolve_lnkd_in("https://lnkd.in/abc123", session)
        self.assertEqual(resolved, "https://my-ai-game.onrender.com")

    def test_idempotent_readme_render(self):
        games = update_games.load_games()
        self.assertGreaterEqual(len(games), 31)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_readme = Path(tmpdir) / "README.md"
            tmp_readme.write_text(update_games.README_PATH.read_text(encoding="utf-8"), encoding="utf-8")

            changed_first = update_games.update_readme(games, tmp_readme)
            self.assertFalse(changed_first)
            changed_second = update_games.update_readme(games, tmp_readme)
            self.assertFalse(changed_second)

    def test_discover_and_add_games_keyless_with_rss_fallback(self):
        games = [
            {
                "id": 1,
                "creator": "Jeremiah Daws",
                "game": "Grand Theft Nacho",
                "url": "https://grand-theft-nacho.vercel.app",
                "source_post_url": "",
                "date_added": "2026-12-26",
            }
        ]
        ddgs_results = [
            {
                "url": "https://www.linkedin.com/posts/jeremiah-daws_game-1",
                "title": "Jeremiah Daws on LinkedIn: Play my game!",
                "snippet": "Try it at https://grand-theft-nacho.vercel.app/?utm_source=linkedin",
            },
            {
                "url": "https://www.linkedin.com/posts/alex-smith_game-2",
                "title": "Alex Smith on LinkedIn: Vibe coded a new puzzle!",
                "snippet": "Play it live: https://cosmic-puzzle-ai.onrender.com",
            },
        ]

        session = MagicMock()
        with (
            patch.object(update_games, "DEFAULT_QUERIES", ["q1", "q2"]),
            patch.object(update_games, "search_ddgs", side_effect=[ddgs_results, []]),
            patch.object(update_games, "search_google_news_rss", return_value=[]),
            patch.object(
                update_games,
                "check_url_health",
                return_value=(True, "https://cosmic-puzzle-ai.onrender.com"),
            ),
            patch.object(update_games, "fetch_page_title", return_value="Cosmic Puzzle AI"),
        ):
            updated, added = update_games.discover_and_add_games(
                games,
                session=session,
                dry_run=False,
                fetch_post_html=False,
                delay_seconds=0,
            )

        self.assertEqual(added, 1)
        self.assertEqual(len(updated), 2)
        self.assertEqual(updated[1]["id"], 2)
        self.assertEqual(updated[1]["creator"], "Alex Smith")
        self.assertEqual(updated[1]["game"], "Cosmic Puzzle AI")
        self.assertEqual(updated[1]["url"], "https://cosmic-puzzle-ai.onrender.com")


if __name__ == "__main__":
    unittest.main()
