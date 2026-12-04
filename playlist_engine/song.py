"""Song metadata model shared by every playlist variant."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union

SongId = Union[int, str]


@dataclass(frozen=True)
class Song:
    """A single song record.

    The record is immutable and validates itself on creation, so an invalid
    song (for example a zero or negative duration) can never reach a playlist.
    Duplicate titles are fine; duplicate IDs are checked by the playlist.
    """

    song_id: SongId
    title: str
    artist: str
    album: str
    duration: int  # seconds, must be a positive integer

    def __post_init__(self) -> None:
        if isinstance(self.song_id, bool) or not isinstance(self.song_id, (int, str)):
            raise ValueError("song_id must be an integer or a string")
        if isinstance(self.song_id, str) and not self.song_id.strip():
            raise ValueError("song_id must not be an empty string")

        for label, value in (("title", self.title),
                             ("artist", self.artist),
                             ("album", self.album)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{label} must be a non-empty string")

        if (isinstance(self.duration, bool)
                or not isinstance(self.duration, int)
                or self.duration <= 0):
            raise ValueError("duration must be a positive integer (seconds)")

    def formatted_duration(self) -> str:
        """Return the duration as m:ss, e.g. 180 -> '3:00'."""
        minutes, seconds = divmod(self.duration, 60)
        return f"{minutes}:{seconds:02d}"

    def __str__(self) -> str:
        return (f"[{self.song_id}] {self.title} - {self.artist} "
                f"({self.album}) {self.formatted_duration()}")
