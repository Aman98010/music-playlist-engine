"""Doubly linked playlist.

Same idea as the singly linked version, but every node also knows the node
before it. That gives us ``previous_song`` and lets us delete a node without
carrying a "previous" variable around, at the cost of one extra reference per
node and a bit more pointer bookkeeping.

The invariants we keep after every change:
  * head.prev is None and tail.next is None
  * for every node, node.next.prev is node (and node.prev.next is node)
  * head, tail and current are all None when the playlist is empty

Operations that cannot be carried out leave the playlist untouched, report the
reason through ``output`` and signal failure through their return value.
"""

from __future__ import annotations

from typing import Callable, Optional

from .song import Song, SongId


class DoublyNode:
    """One link in the chain: a song plus references to both neighbours."""

    __slots__ = ("song", "next", "prev")

    def __init__(self, song: Song) -> None:
        self.song = song
        self.next: Optional[DoublyNode] = None
        self.prev: Optional[DoublyNode] = None


class DoublyLinkedPlaylist:
    """Playlist built from doubly linked nodes."""

    def __init__(self, output: Callable[[str], None] = print) -> None:
        self._head: Optional[DoublyNode] = None
        self._tail: Optional[DoublyNode] = None
        self._current: Optional[DoublyNode] = None
        self._size = 0
        self._output = output

    # ------------------------------------------------------------------
    # Small helpers
    # ------------------------------------------------------------------
    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._head is None

    def _say(self, message: str) -> None:
        self._output(message)

    def _find_node(self, song_id: SongId) -> Optional[DoublyNode]:
        """Walk from the head and return the node with this ID, or None."""
        node = self._head
        while node is not None:
            if node.song.song_id == song_id:
                return node
            node = node.next
        return None

    def _node_at(self, index: int) -> DoublyNode:
        """Return the node at a valid index, starting from whichever end is closer.

        Callers must make sure 0 <= index < size first.
        """
        if index <= self._size // 2:
            node = self._head
            for _ in range(index):
                node = node.next
        else:
            node = self._tail
            for _ in range(self._size - 1 - index):
                node = node.prev
        return node

    def _accepts(self, song: object) -> bool:
        """Check that a song may be added; report the reason if it may not."""
        if not isinstance(song, Song):
            self._say("Rejected: only Song objects can be added.")
            return False
        if self._find_node(song.song_id) is not None:
            self._say(f"Rejected: a song with ID {song.song_id!r} is already in the playlist.")
            return False
        return True

    # ------------------------------------------------------------------
    # Adding songs
    # ------------------------------------------------------------------
    def add_song(self, song: Song) -> bool:
        """Append a song to the end of the playlist.

        Time O(n) because of the duplicate-ID check (the append itself is O(1)
        thanks to the tail reference). Extra space O(1).
        """
        return self.insert_song(self._size, song)

    def insert_song(self, position: int, song: Song) -> bool:
        """Insert a song at a zero-based position from 0 up to the current size.

        The first song ever inserted becomes the selected song; later inserts
        never move the selection. Time O(n), extra space O(1).
        """
        if not self._accepts(song):
            return False

        if (isinstance(position, bool) or not isinstance(position, int)
                or position < 0 or position > self._size):
            self._say(f"Rejected: position {position!r} is out of range "
                      f"(valid range is 0 to {self._size}).")
            return False

        new_node = DoublyNode(song)

        if self._head is None:
            # First song in an empty playlist.
            self._head = new_node
            self._tail = new_node
        elif position == 0:
            new_node.next = self._head
            self._head.prev = new_node
            self._head = new_node
        elif position == self._size:
            new_node.prev = self._tail
            self._tail.next = new_node
            self._tail = new_node
        else:
            # The node currently sitting at `position` will end up after the new one.
            after = self._node_at(position)
            before = after.prev
            new_node.prev = before
            new_node.next = after
            before.next = new_node
            after.prev = new_node

        if self._current is None:
            self._current = new_node
        self._size += 1
        return True

    # ------------------------------------------------------------------
    # Removing songs
    # ------------------------------------------------------------------
    def remove_song(self, song_id: SongId) -> bool:
        """Remove the song with the given ID.

        If the removed song was selected, the selection moves to its successor,
        or to its predecessor when it was the tail. Removing the only song
        clears the selection. Time O(n), extra space O(1).
        """
        if self._head is None:
            self._say("Cannot remove a song: the playlist is empty.")
            return False

        node = self._find_node(song_id)
        if node is None:
            self._say(f"Cannot remove: no song with ID {song_id!r} was found.")
            return False

        # Keep the selection valid before we cut the node loose.
        if node is self._current:
            self._current = node.next if node.next is not None else node.prev

        # Stitch the neighbours together (or move head/tail if there is no neighbour).
        if node.prev is None:
            self._head = node.next
        else:
            node.prev.next = node.next

        if node.next is None:
            self._tail = node.prev
        else:
            node.next.prev = node.prev

        node.next = None
        node.prev = None
        self._size -= 1
        return True

    # ------------------------------------------------------------------
    # Searching and navigating
    # ------------------------------------------------------------------
    def search_song(self, title: str) -> list:
        """Return every song whose title matches, ignoring letter case.

        Time O(n * m) for n songs and titles of length m, extra space O(k)
        for k matches.
        """
        matches = []
        if self._head is None:
            self._say("Cannot search: the playlist is empty.")
            return matches

        wanted = str(title).casefold()
        node = self._head
        while node is not None:
            if node.song.title.casefold() == wanted:
                matches.append(node.song)
            node = node.next

        if not matches:
            self._say(f"No song titled {title!r} was found.")
        return matches

    def current_song(self) -> Optional[Song]:
        """Return the selected song, or None when the playlist is empty. O(1)."""
        return self._current.song if self._current is not None else None

    def next_song(self) -> Optional[Song]:
        """Move the selection forward one song and return the newly selected song.

        At the end of the playlist the selection stays put, the boundary is
        reported and None is returned. O(1).
        """
        if self._current is None:
            self._say("Cannot advance: the playlist is empty.")
            return None
        if self._current.next is None:
            self._say("End of playlist reached; the current song is unchanged.")
            return None
        self._current = self._current.next
        return self._current.song

    def previous_song(self) -> Optional[Song]:
        """Move the selection back one song and return the newly selected song.

        At the start of the playlist the selection stays put, the boundary is
        reported and None is returned. O(1).
        """
        if self._current is None:
            self._say("Cannot go back: the playlist is empty.")
            return None
        if self._current.prev is None:
            self._say("Start of playlist reached; the current song is unchanged.")
            return None
        self._current = self._current.prev
        return self._current.song

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------
    def display_playlist(self) -> None:
        """Report every song in order, marking the selected one with '>'.

        Time O(n), extra space O(1).
        """
        if self._head is None:
            self._say("The playlist is empty.")
            return

        position = 1
        node = self._head
        while node is not None:
            marker = ">" if node is self._current else " "
            self._say(f"{marker} {position}. {node.song}")
            position += 1
            node = node.next

    def total_duration(self) -> int:
        """Return the combined length of all songs in seconds. O(n) time, O(1) space."""
        total = 0
        node = self._head
        while node is not None:
            total += node.song.duration
            node = node.next
        return total

    # ------------------------------------------------------------------
    # Reversal
    # ------------------------------------------------------------------
    def reverse_playlist(self) -> None:
        """Reverse the playlist in place by swapping every node's next and prev.

        No songs are moved or copied and no extra array is used. The selected
        song stays selected. Time O(n), extra space O(1).
        """
        node = self._head
        while node is not None:
            node.next, node.prev = node.prev, node.next
            node = node.prev  # after the swap, prev holds the old next

        self._head, self._tail = self._tail, self._head
