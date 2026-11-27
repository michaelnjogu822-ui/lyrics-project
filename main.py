import os
import re
import time
from pathlib import Path

import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth

load_dotenv()

spotify = spotipy.Spotify(
    auth_manager=SpotifyOAuth(scope="user-read-playback-state")
)

lyrics_folder = Path("lyrics")


def safe_filename(title):
    return re.sub(r'[<>:"/\\|?*]', "_", title)


def load_lyrics(title):
    path = lyrics_folder / f"{safe_filename(title)}.lrc"
    if not path.exists():
        return []

    lines = []
    pattern = r"\[(\d+):(\d+(?:\.\d+)?)\](.*)"

    for line in path.read_text(encoding="utf-8-sig").splitlines():
        match = re.match(pattern, line)
        if match:
            minutes, seconds, lyric = match.groups()
            lines.append((int(minutes) * 60 + float(seconds), lyric.strip()))

    return sorted(lines)


current_track = None
lyrics = []

print("Start playing a song in Spotify. Press Ctrl+C to stop.")

try:
    while True:
        playback = spotify.current_playback()

        if not playback or not playback.get("item"):
            print("No active track.")
            time.sleep(3)
            continue

        track = playback["item"]
        if track["id"] != current_track:
            current_track = track["id"]
            lyrics = load_lyrics(track["name"])
            print(f"\nNow playing: {track['name']} — "
                  f"{track['artists'][0]['name']}")
            if not lyrics:
                print(f"No lyrics file found for {track['name']}.")

        if lyrics:
            position = playback.get("progress_ms", 0) / 1000
            current_line = ""
            for timestamp, lyric in lyrics:
                if timestamp <= position:
                    current_line = lyric
                else:
                    break

            if current_line:
                print(f"\r{current_line:<80}", end="", flush=True)

        time.sleep(2)

except KeyboardInterrupt:
    print("\nStopped.")
except spotipy.SpotifyException as error:
    print(f"\nSpotify error: {error}")