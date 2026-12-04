"""Tests for the singly linked playlist.

Run from the project root with:  python -m unittest discover -v
"""

import unittest

from playlist_engine import SinglyLinkedPlaylist, Song


def make_song(song_id, title=None, duration=100):
    """Build a song with sensible defaults so tests stay short."""
    return Song(song_id, title or f"Song {song_id}", f"Artist {song_id}",
                f"Album {song_id}", duration)


class PlaylistTestCase(unittest.TestCase):
    """Base class: a quiet playlist plus helpers that inspect the raw links."""

    def setUp(self):
        self.messages = []
        self.playlist = SinglyLinkedPlaylist(output=self.messages.append)

    def fill(self, *song_ids):
        for song_id in song_ids:
            self.assertTrue(self.playlist.add_song(make_song(song_id)))

    def ids(self):
        """Song IDs in order, read by walking the real next references."""
        result = []
        node = self.playlist._head
        while node is not None:
            result.append(node.song.song_id)
            node = node.next
        return result

    def current_id(self):
        song = self.playlist.current_song()
        return song.song_id if song else None

    def assert_links_valid(self):
        """Check head, tail, size and the null terminator all agree."""
        pl = self.playlist
        if pl._head is None:
            self.assertIsNone(pl._tail)
            self.assertIsNone(pl._current)
            self.assertEqual(len(pl), 0)
            return

        count = 0
        node = pl._head
        last = None
        current_seen = False
        while node is not None:
            count += 1
            current_seen = current_seen or node is pl._current
            last = node
            node = node.next
        self.assertIs(last, pl._tail)
        self.assertIsNone(pl._tail.next)
        self.assertEqual(count, len(pl))
        self.assertTrue(current_seen, "current must point at a node in the list")


class TestSongModel(unittest.TestCase):
    def test_valid_song(self):
        song = Song("abc", "Title", "Artist", "Album", 215)
        self.assertEqual(song.formatted_duration(), "3:35")

    def test_invalid_durations_are_rejected(self):
        for bad in (0, -5, 3.5, "180", None, True):
            with self.assertRaises(ValueError):
                Song(1, "T", "A", "B", bad)

    def test_invalid_ids_are_rejected(self):
        for bad in (None, 1.5, "", "   ", True):
            with self.assertRaises(ValueError):
                Song(bad, "T", "A", "B", 100)

    def test_missing_metadata_is_rejected(self):
        with self.assertRaises(ValueError):
            Song(1, "", "A", "B", 100)


class TestAddAndInsert(PlaylistTestCase):
    def test_empty_playlist_has_null_references(self):
        self.assertIsNone(self.playlist._head)
        self.assertIsNone(self.playlist._tail)
        self.assertIsNone(self.playlist.current_song())
        self.assert_links_valid()

    def test_first_insertion_selects_the_song(self):
        self.fill(1)
        self.assertEqual(self.current_id(), 1)
        self.assertIs(self.playlist._head, self.playlist._tail)
        self.assert_links_valid()

    def test_add_appends_in_order_and_keeps_selection(self):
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
        self.assert_links_valid()

    def test_insert_at_tail_position(self):
        self.fill(1, 2)
        self.assertTrue(self.playlist.insert_song(2, make_song(9)))
        self.assertEqual(self.ids(), [1, 2, 9])
        self.assertEqual(self.playlist._tail.song.song_id, 9)
        self.assert_links_valid()

    def test_insert_into_empty_playlist_at_zero(self):
        self.assertTrue(self.playlist.insert_song(0, make_song(1)))
        self.assertEqual(self.current_id(), 1)
        self.assert_links_valid()

    def test_out_of_range_positions_are_rejected(self):
        self.fill(1, 2)
        for bad in (-1, 3, 100, 1.5, "1", None):
            self.assertFalse(self.playlist.insert_song(bad, make_song(9)))
        self.assertEqual(self.ids(), [1, 2])
        self.assert_links_valid()

    def test_duplicate_id_is_rejected_but_duplicate_title_is_allowed(self):
        self.playlist.add_song(make_song(1, title="Same"))
        self.assertFalse(self.playlist.add_song(make_song(1, title="Other")))
        self.assertTrue(self.playlist.add_song(make_song(2, title="Same")))
        self.assertEqual(self.ids(), [1, 2])
        self.assert_links_valid()

    def test_non_song_is_rejected(self):
        self.assertFalse(self.playlist.add_song("not a song"))
        self.assertEqual(len(self.playlist), 0)

    def test_string_and_integer_ids_can_coexist(self):
        self.fill(1, "one")
        self.assertEqual(self.ids(), [1, "one"])


class TestRemove(PlaylistTestCase):
    def test_remove_from_empty_playlist(self):
        self.assertFalse(self.playlist.remove_song(1))
        self.assertTrue(self.messages)
        self.assert_links_valid()

    def test_remove_missing_id(self):
        self.fill(1, 2)
        self.assertFalse(self.playlist.remove_song(99))
        self.assertEqual(self.ids(), [1, 2])

    def test_remove_only_song_clears_everything(self):
        self.fill(1)
        self.assertTrue(self.playlist.remove_song(1))
        self.assertIsNone(self.playlist._head)
        self.assertIsNone(self.playlist._tail)
        self.assertIsNone(self.playlist.current_song())
        self.assert_links_valid()

    def test_remove_head(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()  # select 2 so the head is not current
        self.assertTrue(self.playlist.remove_song(1))
        self.assertEqual(self.ids(), [2, 3])
        self.assertEqual(self.current_id(), 2)
        self.assert_links_valid()

    def test_remove_middle(self):
        self.fill(1, 2, 3)
        self.assertTrue(self.playlist.remove_song(2))
        self.assertEqual(self.ids(), [1, 3])
        self.assert_links_valid()

    def test_remove_tail_updates_tail_reference(self):
        self.fill(1, 2, 3)
        self.assertTrue(self.playlist.remove_song(3))
        self.assertEqual(self.ids(), [1, 2])
        self.assertEqual(self.playlist._tail.song.song_id, 2)
        self.assert_links_valid()

    def test_removing_current_selects_successor(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()  # current = 2
        self.playlist.remove_song(2)
        self.assertEqual(self.current_id(), 3)
        self.assert_links_valid()

    def test_removing_current_head_selects_new_head(self):
        self.fill(1, 2, 3)
        self.playlist.remove_song(1)
        self.assertEqual(self.current_id(), 2)
        self.assert_links_valid()

    def test_removing_current_tail_selects_predecessor(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()
        self.playlist.next_song()  # current = 3 (tail)
        self.playlist.remove_song(3)
        self.assertEqual(self.current_id(), 2)
        self.assert_links_valid()

    def test_removing_other_song_keeps_selection(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()  # current = 2
        self.playlist.remove_song(3)
        self.assertEqual(self.current_id(), 2)


class TestSearch(PlaylistTestCase):
    def test_search_ignores_case_and_finds_all_matches(self):
        self.playlist.add_song(make_song(1, title="Hello"))
        self.playlist.add_song(make_song(2, title="Other"))
        self.playlist.add_song(make_song(3, title="HELLO"))
        found = self.playlist.search_song("hello")
        self.assertEqual([s.song_id for s in found], [1, 3])

    def test_search_without_match(self):
        self.fill(1)
        self.assertEqual(self.playlist.search_song("nothing"), [])
        self.assertTrue(self.messages)

    def test_search_in_empty_playlist(self):
        self.assertEqual(self.playlist.search_song("anything"), [])
        self.assertTrue(self.messages)


class TestNavigation(PlaylistTestCase):
    def test_current_song_on_empty_playlist(self):
        self.assertIsNone(self.playlist.current_song())

    def test_next_on_empty_playlist(self):
        self.assertIsNone(self.playlist.next_song())
        self.assertTrue(self.messages)

    def test_next_moves_forward(self):
        self.fill(1, 2, 3)
        self.assertEqual(self.playlist.next_song().song_id, 2)
        self.assertEqual(self.playlist.next_song().song_id, 3)

    def test_next_at_end_reports_boundary_and_keeps_current(self):
        self.fill(1, 2)
        self.playlist.next_song()
        self.messages.clear()
        self.assertIsNone(self.playlist.next_song())
        self.assertEqual(self.current_id(), 2)
        self.assertEqual(len(self.messages), 1)
        self.assertIn("End of playlist", self.messages[0])

    def test_single_song_cannot_advance(self):
        self.fill(1)
        self.assertIsNone(self.playlist.next_song())
        self.assertEqual(self.current_id(), 1)


class TestDisplayAndDuration(PlaylistTestCase):
    def test_display_lists_songs_in_order_and_marks_current(self):
        self.fill(1, 2)
        self.playlist.next_song()
        self.messages.clear()
        self.playlist.display_playlist()
        self.assertEqual(len(self.messages), 2)
        self.assertTrue(self.messages[0].startswith("  1."))
        self.assertTrue(self.messages[1].startswith("> 2."))

    def test_display_empty_playlist(self):
        self.playlist.display_playlist()
        self.assertEqual(self.messages, ["The playlist is empty."])

    def test_total_duration(self):
        self.assertEqual(self.playlist.total_duration(), 0)
        self.playlist.add_song(make_song(1, duration=180))
        self.playlist.add_song(make_song(2, duration=240))
        self.playlist.add_song(make_song(3, duration=200))
        self.assertEqual(self.playlist.total_duration(), 620)


class TestReverse(PlaylistTestCase):
    def test_reverse_empty_playlist(self):
        self.playlist.reverse_playlist()
        self.assert_links_valid()

    def test_reverse_single_song(self):
        self.fill(1)
        self.playlist.reverse_playlist()
        self.assertEqual(self.ids(), [1])
        self.assert_links_valid()

    def test_reverse_many_songs_swaps_head_and_tail(self):
        self.fill(1, 2, 3, 4)
        old_head, old_tail = self.playlist._head, self.playlist._tail
        self.playlist.reverse_playlist()
        self.assertEqual(self.ids(), [4, 3, 2, 1])
        self.assertIs(self.playlist._head, old_tail)
        self.assertIs(self.playlist._tail, old_head)
        self.assert_links_valid()

    def test_reverse_moves_nodes_instead_of_copying_songs(self):
        self.fill(1, 2, 3)
        nodes_before = {id(n) for n in self._nodes()}
        self.playlist.reverse_playlist()
        self.assertEqual({id(n) for n in self._nodes()}, nodes_before)

    def test_reverse_preserves_selection(self):
        self.fill(1, 2, 3)
        self.playlist.next_song()  # current = 2
        self.playlist.reverse_playlist()
        self.assertEqual(self.current_id(), 2)

    def test_reverse_twice_restores_order(self):
        self.fill(1, 2, 3)
        self.playlist.reverse_playlist()
        self.playlist.reverse_playlist()
        self.assertEqual(self.ids(), [1, 2, 3])
        self.assert_links_valid()

    def test_navigation_works_after_reverse(self):
        self.fill(1, 2, 3)
        self.playlist.reverse_playlist()  # 3 -> 2 -> 1, current still 1 (the tail)
        self.assertIsNone(self.playlist.next_song())
        self.playlist.add_song(make_song(4))
        self.assertEqual(self.playlist.next_song().song_id, 4)

    def _nodes(self):
        node = self.playlist._head
        while node is not None:
            yield node
            node = node.next


class TestSpecificationExample(PlaylistTestCase):
    """The walkthrough from section 7 of the specification."""

    def test_singly_linked_example(self):
        self.playlist.add_song(make_song("A", duration=180))
        self.playlist.add_song(make_song("B", duration=240))
        self.playlist.add_song(make_song("C", duration=200))
        self.assertEqual(self.ids(), ["A", "B", "C"])
        self.assertEqual(self.playlist.total_duration(), 620)

        # Advance to C, then try to go past the end.
        self.playlist.next_song()
        self.playlist.next_song()
        self.assertIsNone(self.playlist.next_song())
        self.assertEqual(self.current_id(), "C")

        # With B selected, delete B: C becomes the selected song.
        self.playlist._current = self.playlist._head.next  # select B directly
        self.playlist.remove_song("B")
        self.assertEqual(self.ids(), ["A", "C"])
        self.assertEqual(self.current_id(), "C")
        self.assertEqual(self.playlist.total_duration(), 380)

        # Reverse: C, A, with C still selected.
        self.playlist.reverse_playlist()
        self.assertEqual(self.ids(), ["C", "A"])
        self.assertEqual(self.current_id(), "C")
        self.assert_links_valid()


if __name__ == "__main__":
    unittest.main()
