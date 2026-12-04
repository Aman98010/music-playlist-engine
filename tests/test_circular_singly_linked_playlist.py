"""Tests for the circular singly linked playlist.

Run from the project root with:  python -m unittest discover -v
"""

import unittest

from playlist_engine import CircularSinglyLinkedPlaylist, Song


def make_song(song_id, title=None, duration=100):
    """Create a valid song without repeating its metadata in every test."""
    return Song(
        song_id,
        title or f"Song {song_id}",
        f"Artist {song_id}",
        f"Album {song_id}",
        duration,
    )


class CircularPlaylistTestCase(unittest.TestCase):
    """Shared setup and helpers for checking the actual node references."""

    def setUp(self):
        self.messages = []
        self.playlist = CircularSinglyLinkedPlaylist(output=self.messages.append)

    def fill(self, *song_ids):
        for song_id in song_ids:
            self.assertTrue(self.playlist.add_song(make_song(song_id)))

    def ids(self):
        """Read exactly size nodes, then confirm the next link returns to head."""
        result = []
        node = self.playlist._head
        for _ in range(len(self.playlist)):
            result.append(node.song.song_id)
            node = node.next
        if self.playlist.is_empty():
            self.assertIsNone(node)
        else:
            self.assertIs(node, self.playlist._head)
        return result

    def current_id(self):
        song = self.playlist.current_song()
        return song.song_id if song is not None else None

    def assert_links_valid(self):
        """Check that the list forms one complete circle with no early repeat."""
        playlist = self.playlist
        if playlist.is_empty():
            self.assertIsNone(playlist._head)
            self.assertIsNone(playlist._tail)
            self.assertIsNone(playlist._current)
            self.assertEqual(len(playlist), 0)
            return

        self.assertIsNotNone(playlist._head)
        self.assertIsNotNone(playlist._tail)
        self.assertIsNotNone(playlist._current)
        self.assertIs(playlist._tail.next, playlist._head)

        visited = []
        node = playlist._head
        current_seen = False

        for _ in range(len(playlist)):
            self.assertIsNotNone(node)
            self.assertNotIn(node, visited, "A node was visited more than once too early")
            visited.append(node)
            current_seen = current_seen or node is playlist._current
            node = node.next

        self.assertIs(node, playlist._head, "Traversal must return to the head")
        self.assertIs(visited[-1], playlist._tail)
        self.assertTrue(current_seen, "current must point to a node in the playlist")
        self.assertEqual(len(visited), len(playlist))


class TestAddAndInsert(CircularPlaylistTestCase):
    def test_empty_playlist_has_null_references(self):
        self.assertTrue(self.playlist.is_empty())
        self.assertEqual(len(self.playlist), 0)
        self.assert_links_valid()

    def test_first_song_points_to_itself_and_becomes_current(self):
        self.fill(1)
        self.assertIs(self.playlist._head, self.playlist._tail)
        self.assertIs(self.playlist._head.next, self.playlist._head)
        self.assertEqual(self.current_id(), 1)
        self.assert_links_valid()

    def test_add_appends_songs_and_preserves_current_song(self):
        self.fill(1, 2, 3)
        self.assertEqual(self.ids(), [1, 2, 3])
        self.assertEqual(self.current_id(), 1)
        self.assert_links_valid()

    def test_insert_at_head(self):
        self.fill(1, 2)
        self.assertTrue(self.playlist.insert_song(0, make_song(9)))
        self.assertEqual(self.ids(), [9, 1, 2])
        self.assertEqual(self.current_id(), 1)
        self.assert_links_valid()

    def test_insert_in_middle(self):
        self.fill(1, 2, 3)
        self.assertTrue(self.playlist.insert_song(1, make_song(9)))
        self.assertEqual(self.ids(), [1, 9, 2, 3])
        self.assertEqual(self.current_id(), 1)
        self.assert_links_valid()

    def test_insert_at_tail_position(self):
        self.fill(1, 2)
        self.assertTrue(self.playlist.insert_song(2, make_song(9)))
        self.assertEqual(self.ids(), [1, 2, 9])
        self.assertEqual(self.playlist._tail.song.song_id, 9)
        self.assert_links_valid()

    def test_insert_into_empty_playlist(self):
        self.assertTrue(self.playlist.insert_song(0, make_song(7)))
        self.assertEqual(self.ids(), [7])
        self.assertEqual(self.current_id(), 7)
        self.assert_links_valid()

    def test_invalid_positions_and_duplicate_ids_are_rejected(self):
        self.fill(1, 2)
        for bad_position in (-1, 3, 20, 1.5, "1", None, True):
            self.assertFalse(self.playlist.insert_song(bad_position, make_song(9)))

        self.assertFalse(self.playlist.add_song(make_song(1, title="Duplicate")))
        self.assertEqual(self.ids(), [1, 2])
        self.assert_links_valid()

    def test_non_song_value_is_rejected(self):
        self.assertFalse(self.playlist.add_song("not a Song"))
        self.assertTrue(self.playlist.is_empty())
        self.assert_links_valid()


class TestRemove(CircularPlaylistTestCase):
    def test_remove_head_middle_and_tail(self):
        self.fill(1, 2, 3, 4)

        self.assertTrue(self.playlist.remove_song(1))
        self.assertEqual(self.ids(), [2, 3, 4])
        self.assert_links_valid()

        self.assertTrue(self.playlist.remove_song(3))
        self.assertEqual(self.ids(), [2, 4])
        self.assert_links_valid()

        self.assertTrue(self.playlist.remove_song(4))
        self.assertEqual(self.ids(), [2])
        self.assertIs(self.playlist._head, self.playlist._tail)
        self.assertIs(self.playlist._tail.next, self.playlist._head)
        self.assert_links_valid()

    def test_removing_current_song_selects_its_successor(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()  # Select song 2.

        self.assertTrue(self.playlist.remove_song(2))
        self.assertEqual(self.ids(), [1, 3])
        self.assertEqual(self.current_id(), 3)
        self.assert_links_valid()

    def test_removing_current_tail_selects_head(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()
        self.playlist.next_song()  # Select the tail, song 3.

        self.assertTrue(self.playlist.remove_song(3))
        self.assertEqual(self.current_id(), 1)
        self.assertEqual(self.ids(), [1, 2])
        self.assert_links_valid()

    def test_removing_only_song_clears_all_references(self):
        self.fill(1)
        self.assertTrue(self.playlist.remove_song(1))
        self.assertTrue(self.playlist.is_empty())
        self.assertIsNone(self.playlist.current_song())
        self.assert_links_valid()

    def test_missing_id_and_empty_removal_do_not_change_playlist(self):
        self.assertFalse(self.playlist.remove_song(99))
        self.fill(1, 2)
        self.assertFalse(self.playlist.remove_song(99))
        self.assertEqual(self.ids(), [1, 2])
        self.assert_links_valid()


class TestSearchAndNavigation(CircularPlaylistTestCase):
    def test_next_song_wraps_from_tail_to_head(self):
        self.fill(1, 2, 3)
        self.assertEqual(self.playlist.next_song().song_id, 2)
        self.assertEqual(self.playlist.next_song().song_id, 3)
        self.assertEqual(self.playlist.next_song().song_id, 1)
        self.assertEqual(self.current_id(), 1)
        self.assert_links_valid()

    def test_next_song_on_empty_playlist_returns_none(self):
        self.assertIsNone(self.playlist.next_song())
        self.assertTrue(self.messages)
        self.assert_links_valid()

    def test_search_is_case_insensitive_and_returns_all_matches(self):
        self.playlist.add_song(make_song(1, title="Sunrise"))
        self.playlist.add_song(make_song(2, title="Midnight"))
        self.playlist.add_song(make_song(3, title="SUNRISE"))

        matches = self.playlist.search_song("sunrise")
        self.assertEqual([song.song_id for song in matches], [1, 3])
        self.assert_links_valid()

    def test_search_missing_title_returns_empty_list(self):
        self.fill(1, 2)
        self.assertEqual(self.playlist.search_song("Unknown"), [])
        self.assert_links_valid()

    def test_display_visits_each_song_once(self):
        self.fill(1, 2, 3)
        self.playlist.display_playlist()
        self.assertEqual(len(self.messages), 3)
        self.assertIn("1.", self.messages[0])
        self.assertIn("2.", self.messages[1])
        self.assertIn("3.", self.messages[2])
        self.assert_links_valid()

    def test_total_duration_counts_each_song_once(self):
        self.playlist.add_song(make_song(1, duration=180))
        self.playlist.add_song(make_song(2, duration=240))
        self.playlist.add_song(make_song(3, duration=200))
        self.assertEqual(self.playlist.total_duration(), 620)
        self.assert_links_valid()

    def test_empty_playlist_display_and_duration(self):
        self.playlist.display_playlist()
        self.assertEqual(self.playlist.total_duration(), 0)
        self.assertEqual(self.messages, ["The playlist is empty."])
        self.assert_links_valid()


class TestReverse(CircularPlaylistTestCase):
    def test_reverse_rearranges_links_and_keeps_current_song(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()  # Keep song 2 selected.
        selected_node = self.playlist._current

        self.playlist.reverse_playlist()

        self.assertEqual(self.ids(), [3, 2, 1])
        self.assertIs(self.playlist._current, selected_node)
        self.assertEqual(self.current_id(), 2)
        self.assert_links_valid()

    def test_reversing_twice_restores_original_order(self):
        self.fill(1, 2, 3)
        self.playlist.reverse_playlist()
        self.playlist.reverse_playlist()
        self.assertEqual(self.ids(), [1, 2, 3])
        self.assert_links_valid()

    def test_reverse_handles_empty_and_single_song_playlists(self):
        self.playlist.reverse_playlist()
        self.assert_links_valid()

        self.fill(1)
        self.playlist.reverse_playlist()
        self.assertEqual(self.ids(), [1])
        self.assert_links_valid()


if __name__ == "__main__":
    unittest.main()
