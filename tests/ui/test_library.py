from streamlit.testing.v1 import AppTest

from vibra.domain import EnrichedTrack


def test_clear_empties_library_when_user_confirms(
    library_session: AppTest,
    indexed_tracks: list[EnrichedTrack],
) -> None:
    assert library_session.metric[0].value == str(len(indexed_tracks))

    library_session.button(key="clear_library").click().run()
    library_session.button(key="confirm_clear_yes").click().run()

    assert not library_session.exception
    assert library_session.metric[0].value == "0"
    assert not library_session.dataframe
    assert library_session.toast[0].value == (
        f"✅ Deleted {len(indexed_tracks)} tracks from database!"
    )


def test_clear_keeps_library_when_user_cancels(
    library_session: AppTest,
    indexed_tracks: list[EnrichedTrack],
) -> None:
    library_session.button(key="clear_library").click().run()
    assert library_session.warning

    library_session.button(key="confirm_clear_no").click().run()

    assert not library_session.exception
    assert not library_session.warning
    assert library_session.metric[0].value == str(len(indexed_tracks))
    assert len(library_session.dataframe[0].value) == len(indexed_tracks)
