"""Demonstration of the circular singly linked playlist (specification section 7)."""

from playlist_engine import CircularSinglyLinkedPlaylist, Song


def heading(text: str) -> None:
    print(f"\n=== {text} ===")


def main() -> None:
    song_a = Song(1, "Song A", "Artist A", "Album A", 180)
    song_b = Song(2, "Song B", "Artist B", "Album B", 240)
    song_c = Song(3, "Song C", "Artist C", "Album C", 200)

    playlist = CircularSinglyLinkedPlaylist()

    heading("Add A, B and C")
    for song in (song_a, song_b, song_c):
        playlist.add_song(song)
    playlist.display_playlist()
    print("Total duration:", playlist.total_duration(), "seconds")  # 620

    heading("Moving forward wraps around")
    print("Next:", playlist.next_song())  # B
    print("Next:", playlist.next_song())  # C
    print("Next:", playlist.next_song())  # A: wraps from C back to A
    print("Current:", playlist.current_song())

    heading("Select B and remove it")
    playlist.next_song()  # Select B again.
    print("Selected before deletion:", playlist.current_song())
    playlist.remove_song(song_b.song_id)
    playlist.display_playlist()  # A, C, with C selected
    print("Current after deletion:", playlist.current_song())
    print("Total duration:", playlist.total_duration(), "seconds")  # 380

    heading("Reverse the remaining playlist")
    playlist.reverse_playlist()
    playlist.display_playlist()  # C, A, with C still selected
    print("Current after reversal:", playlist.current_song())
    print("Next after reversal:", playlist.next_song())  # A


if __name__ == "__main__":
    main()
