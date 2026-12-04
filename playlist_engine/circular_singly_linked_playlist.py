"""Circular singly linked playlist implementation.

The final node always points back to the head. We use the size counter when
traversing so display, search and duration calculations visit each song once.
"""

from __future__ import annotations

from typing import Callable, Optional

from .song import Song, SongId


class CircularNode:
    """A song node with one reference to the next node."""

    __slots__ = ("song", "next")

    def __init__(self, song: Song) -> None:
        self.song = song
        self.next: Optional[CircularNode] = None


class CircularSinglyLinkedPlaylist:
    """A playlist whose tail links back to its head."""

    def __init__(self, output: Callable[[str], None] = print) -> None:
        self._head: Optional[CircularNode] = None
        self._tail: Optional[CircularNode] = None
        self._current: Optional[CircularNode] = None
        self._size = 0
        self._output = output

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._head is None

    def _say(self, message: str) -> None:
        self._output(message)

    def _find_node(self, song_id: SongId) -> Optional[CircularNode]:
        """Find a song by ID, checking no more than one full loop."""
        node = self._head
        for _ in range(self._size):
            if node is None:
                return None
            if node.song.song_id == song_id:
                return node
            node = node.next
        return None

    def _accepts(self, song: object) -> bool:
        """Reject non-Song values and duplicate IDs before changing links."""
        if not isinstance(song, Song):
            self._say("Rejected: only Song objects can be added.")
            return False
        if self._find_node(song.song_id) is not None:
            self._say(
                f"Rejected: a song with ID {song.song_id!r} is already in the playlist."
            )
            return False
        return True

    def _valid_position(self, position: int) -> bool:
        if (
            isinstance(position, bool)
            or not isinstance(position, int)
            or position < 0
            or position > self._size
        ):
            self._say(
                f"Rejected: position {position!r} is out of range "
                f"(valid range is 0 to {self._size})."
            )
            return False
        return True

    def add_song(self, song: Song) -> bool:
        """Append a song to the end of the playlist."""
        return self.insert_song(self._size, song)

    def insert_song(self, position: int, song: Song) -> bool:
        """Insert at a zero-based position, from 0 through the current size."""
        if not self._accepts(song) or not self._valid_position(position):
            return False

        new_node = CircularNode(song)

        if self._head is None:
            # The first node points to itself because it is both head and tail.
            self._head = new_node
            self._tail = new_node
            new_node.next = new_node
        elif position == 0:
            new_node.next = self._head
            self._head = new_node
            self._tail.next = self._head
        elif position == self._size:
            new_node.next = self._head
            self._tail.next = new_node
            self._tail = new_node
        else:
            # Stop just before the position where the new node belongs.
            before = self._head
            for _ in range(position - 1):
                before = before.next
            new_node.next = before.next
            before.next = new_node

        if self._current is None:
            self._current = new_node

        self._size += 1
        return True

    def remove_song(self, song_id: SongId) -> bool:
        """Remove a song; if selected, select its circular successor."""
        if self._head is None:
            self._say("Cannot remove a song: the playlist is empty.")
            return False

        # The tail is the node immediately before the head in a circular list.
        previous = self._tail
        node = self._head

        for _ in range(self._size):
            if node.song.song_id == song_id:
                break
            previous = node
            node = node.next
        else:
            self._say(f"Cannot remove: no song with ID {song_id!r} was found.")
            return False

        if self._size == 1:
            self._head = None
            self._tail = None
            self._current = None
            node.next = None
            self._size = 0
            return True

        if node is self._current:
            self._current = node.next

        if node is self._head:
            self._head = node.next

        if node is self._tail:
            self._tail = previous

        previous.next = node.next
        self._tail.next = self._head
        node.next = None
        self._size -= 1
        return True

    def search_song(self, title: str) -> list[Song]:
        """Return all songs whose titles match, ignoring letter case."""
        matches: list[Song] = []
        if self._head is None:
            self._say("Cannot search: the playlist is empty.")
            return matches

        wanted = str(title).casefold()
        node = self._head
        for _ in range(self._size):
            if node.song.title.casefold() == wanted:
                matches.append(node.song)
            node = node.next

        if not matches:
            self._say(f"No song titled {title!r} was found.")
        return matches

    def current_song(self) -> Optional[Song]:
        """Return the selected song, or None when the playlist is empty."""
        return self._current.song if self._current is not None else None

    def next_song(self) -> Optional[Song]:
        """Advance one song; moving from the tail wraps around to the head."""
        if self._current is None:
            self._say("Cannot advance: the playlist is empty.")
            return None

        self._current = self._current.next
        return self._current.song

    def display_playlist(self) -> None:
        """Display every song once, even though the links form a circle."""
        if self._head is None:
            self._say("The playlist is empty.")
            return

        node = self._head
        for position in range(1, self._size + 1):
            marker = ">" if node is self._current else " "
            self._say(f"{marker} {position}. {node.song}")
            node = node.next

    def total_duration(self) -> int:
        """Return the total duration in seconds, visiting each node once."""
        total = 0
        node = self._head
        for _ in range(self._size):
            total += node.song.duration
            node = node.next
        return total

    def reverse_playlist(self) -> None:
        """Reverse the links in place without moving song records or using an array."""
        if self._size <= 1:
            return

        old_head = self._head
        old_tail = self._tail
        previous = old_tail
        node = old_head

        # Starting previous at the old tail closes the reversed circle correctly.
        for _ in range(self._size):
            following = node.next
            node.next = previous
            previous = node
            node = following

        self._head = old_tail
        self._tail = old_head
        self._tail.next = self._head
