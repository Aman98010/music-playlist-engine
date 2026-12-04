# Music Playlist Engine

DSA project where I build a music playlist manager out of linked lists, all written by hand in Python. No audio, no GUI, no database. "Playing" a song just means moving a `current` pointer along the list.

I'm doing it in three versions: singly linked, doubly linked and circular singly linked. All three playlists are finished.

## What's done

- [x] Singly linked playlist
- [x] Doubly linked playlist
- [x] Circular singly linked playlist
- [x] Report (diagrams, complexity table, comparison of the three)

## Folder layout

```
music-playlist-engine/
├── playlist_engine/
│   ├── song.py                              # the Song class
│   ├── singly_linked_playlist.py            # node + singly linked playlist
│   ├── doubly_linked_playlist.py            # node + doubly linked playlist
│   └── circular_singly_linked_playlist.py   # node + circular singly linked playlist
├── tests/
│   ├── test_singly_linked_playlist.py
│   ├── test_doubly_linked_playlist.py
│   └── test_circular_singly_linked_playlist.py
├── demo_singly.py
├── demo_doubly.py
├── demo_circular.py
├── Music_Playlist_Engine_Report.pdf 
└── README.md 
```

## How to run

You only need Python 3.8 or newer, no installs.

```bash
python demo_singly.py            # runs the A, B, C example from the spec
python demo_doubly.py            # same example, with going backwards too
python -m unittest discover -v   # runs the tests
```

## A few things about how it works

- The playlist keeps a `head`, a `tail`, a `current` pointer and a size counter. When the playlist is empty, head, tail and current are all `None`.
- A `Song` checks itself when it's created, so something like a 0 second duration gets rejected right there and never makes it into a playlist.
- If an operation can't happen (duplicate ID, position out of range, empty playlist, ID not found, already at the end), the playlist stays exactly as it was. It prints a message and returns `False` or `None`.
- Messages go through an `output` function that defaults to `print`. I did it this way so the tests can catch the messages instead of spamming the console.
- No built-in list, dict, set or deque is used for the playlist itself. The only normal list is the one `search_song` returns with the matches, which the spec allows.
