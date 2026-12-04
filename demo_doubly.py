"""Demonstration of the doubly linked playlist (specification section 7)."""

from playlist_engine import DoublyLinkedPlaylist, Song


def heading(text: str) -> None:
    print(f"\n=== {text} ===")


def main() -> None:
    song_a = Song(1, "Song A", "Artist A", "Album A", 180)
    song_b = Song(2, "Song B", "Artist B", "Album B", 240)
    song_c = Song(3, "Song C", "Artist C", "Album C", 200)

    playlist = DoublyLinkedPlaylist()

    heading("Append A, B, C")
    for song in (song_a, song_b, song_c):
        playlist.add_song(song)
    playlist.display_playlist()
    print("Total duration:", playlist.total_duration(), "seconds")  # 620

    heading("Rejected operations leave the playlist unchanged")
    playlist.add_song(Song(1, "Another Song", "Someone", "Somewhere", 100))  # duplicate ID
    playlist.insert_song(10, Song(4, "Song D", "Artist D", "Album D", 150))  # bad position
    playlist.remove_song(99)                                                 # missing ID
    try:
        Song(5, "Broken", "Nobody", "Nowhere", 0)                            # bad duration
    except ValueError as error:
        print("Rejected:", error)

    heading("Boundary at the start")
    print("Previous:", playlist.previous_song())  # reports the start, A stays selected

    heading("Move forward to C, then back to B")
    print("Next:    ", playlist.next_song())
    print("Next:    ", playlist.next_song())
    print("Next:    ", playlist.next_song())       # reports the end, C stays selected
    print("Previous:", playlist.previous_song())  # B again
    print("Current: ", playlist.current_song())

    heading("With B selected, delete B")
    playlist.remove_song(song_b.song_id)
    playlist.display_playlist()                   # A, C with C selected
    print("Total duration:", playlist.total_duration(), "seconds")  # 380

    heading("Reverse the remaining playlist")
    playlist.reverse_playlist()
    playlist.display_playlist()                   # C, A with C still selected
    print("Previous from C:", playlist.previous_song())  # C is the head now: boundary
    print("Next from C:    ", playlist.next_song())      # A


if __name__ == "__main__":
    main()
