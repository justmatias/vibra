from vibra.domain import SpotifyTrack


def test_spotify_track_exposes_artist_names_and_spotify_url_when_available(
    track_with_artists: SpotifyTrack,
    track_without_spotify_url: SpotifyTrack,
) -> None:
    assert track_with_artists.artist_names == "Artist One, Artist Two"
    assert track_with_artists.spotify_url == "http://spotify.com/track/123"
    assert track_without_spotify_url.spotify_url == ""


def test_all_genre_names_combines_genres_when_track_has_multiple_artists(
    track_with_multiple_artist_genres: SpotifyTrack,
) -> None:
    genre_names = track_with_multiple_artist_genres.all_genre_names

    assert "rock" in genre_names
    assert "pop" in genre_names
    assert "indie" in genre_names
    assert "alternative" in genre_names


def test_all_genre_names_deduplicates_when_artists_share_genres(
    track_with_duplicate_genres: SpotifyTrack,
) -> None:
    genre_names = track_with_duplicate_genres.all_genre_names

    assert genre_names.count("rock") == 1
    assert genre_names.count("indie") == 1


def test_all_genre_names_is_empty_when_artists_have_no_genres(
    track_with_no_genres: SpotifyTrack,
) -> None:
    assert track_with_no_genres.all_genre_names == ""
