from __future__ import annotations

import unittest

from backend.changelog import (
    APP_CHANGELOG,
    CHANGELOG_STRUCTURE,
    SUPPORTED_CHANGELOG_LANGUAGES,
    get_all_changelogs,
)
from backend.constants import APP_VERSION


class ChangelogTests(unittest.TestCase):
    def test_default_changelog_starts_with_current_release(self) -> None:
        releases = get_all_changelogs()
        self.assertEqual(releases[0]["version"], APP_VERSION)
        self.assertTrue(releases[0]["entries"])
        for release in releases:
            self.assertIn("version", release)
            self.assertIn("date", release)
            for entry in release["entries"]:
                self.assertTrue(entry["title"])
                for change in entry["changes"]:
                    self.assertIn(change["type"], {"feature", "improvement", "optimize", "fix"})
                    self.assertTrue(change["text"])

    def test_all_supported_languages_have_the_same_shape(self) -> None:
        expected_versions = [release["version"] for release in CHANGELOG_STRUCTURE]
        for language in SUPPORTED_CHANGELOG_LANGUAGES:
            with self.subTest(language=language):
                releases = get_all_changelogs(language)
                self.assertEqual([release["version"] for release in releases], expected_versions)
                for release in releases:
                    self.assertTrue(all(entry["title"] for entry in release["entries"]))

    def test_merged_138_release_lists_upstream_and_fork_changes(self) -> None:
        # Upstream and this fork each published their own 1.3.8. One catalog entry carries
        # upstream's change first and then the fork's, so neither set is lost.
        expected_keys = [
            "v138_audio_pool_expansion",
            "v138_folder_toggle",
            "v138_create_empty_folder",
            "v138_folder_context_menu",
            "v138_name_sorting",
            "v138_unsubscribe_preview",
            "v138_unsubscribe_safety",
            "v138_unsubscribe_result",
            "v138_release_members",
            "v138_drag_behavior",
            "v138_languages",
        ]
        release = next(release for release in CHANGELOG_STRUCTURE if release["version"] == "1.3.8")
        self.assertEqual(
            [key for _, changes in release["entries"] for _, key in changes], expected_keys
        )
        texts = set()
        for language in sorted(SUPPORTED_CHANGELOG_LANGUAGES):
            localized = next(item for item in get_all_changelogs(language) if item["version"] == "1.3.8")
            changes = [change for entry in localized["entries"] for change in entry["changes"]]
            self.assertEqual(len({change["text"] for change in changes}), len(expected_keys))
            texts.add(tuple(change["text"] for change in changes))
        self.assertEqual(len(texts), len(SUPPORTED_CHANGELOG_LANGUAGES))

    def test_unknown_language_falls_back_to_default(self) -> None:
        self.assertEqual(get_all_changelogs("xx-XX"), get_all_changelogs("zh-CN"))

    def test_app_changelog_is_the_default_catalog(self) -> None:
        self.assertEqual(APP_CHANGELOG, get_all_changelogs("zh-CN"))

    def test_returned_catalog_is_isolated(self) -> None:
        first = get_all_changelogs("en-US")
        first[0]["entries"][0]["title"] = "mutated"
        second = get_all_changelogs("en-US")
        self.assertNotEqual(second[0]["entries"][0]["title"], "mutated")


if __name__ == "__main__":
    unittest.main()
