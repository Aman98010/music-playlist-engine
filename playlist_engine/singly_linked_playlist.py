from __future__ import annotations

from typing import Callable, Optional

from .song import Song, SongId


class SongNode:
    __slots__ = ("song", "next")

    def __init__(self, song: Song) -> None:
        self.song = song
        self.next: Optional[SongNode] = None


class SinglyLinkedPlaylist:
    """Singly linked playlist with O(1) tail appends and current-song tracking."""

    def __init__(self, output: Callable[[str], None] = print) -> None:
        self._head: Optional[SongNode] = None
        self._tail: Optional[SongNode] = None
        self._current: Optional[SongNode] = None
        self._size = 0
        self._output = output

    def __len__(self) -> int:
        return self._size

    def is_empty(self) -> bool:
        return self._head is None

    def _say(self, message: str) -> None:
        self._output(message)

    def _find_node(self, song_id: SongId) -> Optional[SongNode]:
        node = self._head
        while node is not None:
            if node.song.song_id == song_id:
                return node
            node = node.next
        return None

    def _accepts(self, song: object) -> bool:
        if not isinstance(song, Song):
            self._say("Rejected: only Song objects can be added.")
            return False
        if self._find_node(song.song_id) is not None:
            self._say(f"Rejected: a song with ID {song.song_id!r} is already in the playlist.")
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
        return self.insert_song(self._size, song)

    def insert_song(self, position: int, song: Song) -> bool:
        if not self._accepts(song) or not self._valid_position(position):
            return False

        new_node = SongNode(song)

        if position == 0:
            new_node.next = self._head
            self._head = new_node
            if self._tail is None:
                self._tail = new_node
        elif position == self._size:
            assert self._tail is not None
            self._tail.next = new_node
            self._tail = new_node
        else:
            before = self._head
            assert before is not None
            for _ in range(position - 1):
                assert before.next is not None
                before = before.next
            new_node.next = before.next
            before.next = new_node

        if self._current is None:
            self._current = new_node
        self._size += 1
        return True

    def remove_song(self, song_id: SongId) -> bool:
        if self._head is None:
            self._say("Cannot remove a song: the playlist is empty.")
            return False

        previous: Optional[SongNode] = None
        node = self._head
        while node is not None and node.song.song_id != song_id:
            previous = node
            node = node.next

        if node is None:
            self._say(f"Cannot remove: no song with ID {song_id!r} was found.")
            return False

        if previous is None:
            self._head = node.next
        else:
            previous.next = node.next

        if node is self._tail:
            self._tail = previous

        if node is self._current:
            self._current = node.next if node.next is not None else previous

        node.next = None
        self._size -= 1
        return True

    def search_song(self, title: str) -> list[Song]:
        matches: list[Song] = []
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
        return self._current.song if self._current is not None else None

    def next_song(self) -> Optional[Song]:
        if self._current is None:
            self._say("Cannot advance: the playlist is empty.")
            return None
        if self._current.next is None:
            self._say("End of playlist reached; the current song is unchanged.")
            return None
        self._current = self._current.next
        return self._current.song

    def display_playlist(self) -> None:
        if self._head is None:
            self._say("The playlist is empty.")
            return

        node = self._head
        for position in range(1, self._size + 1):
            assert node is not None
            marker = ">" if node is self._current else " "
            self._say(f"{marker} {position}. {node.song}")
            node = node.next

    def total_duration(self) -> int:
        total = 0
        node = self._head
        while node is not None:
            total += node.song.duration
            node = node.next
        return total

    def reverse_playlist(self) -> None:
        previous: Optional[SongNode] = None
        node = self._head
        self._tail = self._head

        while node is not None:
            following = node.next
            node.next = previous
            previous = node
            node = following

        self._head = previous
