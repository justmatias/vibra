import asyncio
from collections.abc import Callable

import pytest
from streamlit.testing.v1 import AppTest

from vibra.infrastructure import VectorDBRepository


def test_library_is_hidden_when_another_account_completes_oauth(
    signed_in_owner: AppTest,
) -> None:
    signed_in_owner.query_params["code"] = "other-account"
    signed_in_owner.run()

    assert not signed_in_owner.exception
    assert any(
        "configured Spotify account" in error.value for error in signed_in_owner.error
    )
    assert not signed_in_owner.dataframe
    assert not signed_in_owner.text_input
    assert signed_in_owner.session_state["user"] is None
    assert "code" not in signed_in_owner.query_params

    signed_in_owner.run()
    assert not signed_in_owner.exception
    assert signed_in_owner.session_state["user"].id == "owner-account"


@pytest.mark.usefixtures("_index_tracks")
def test_library_and_search_show_only_owned_tracks_when_owner_restores_login(
    *,
    signed_in_owner: AppTest,
    owner_library: VectorDBRepository,
    create_account_session: Callable[[], AppTest],
) -> None:
    (track,) = asyncio.run(owner_library.list_all())
    restored = create_account_session().run()

    assert not restored.exception
    assert restored.session_state["user"].id == signed_in_owner.session_state["user"].id
    assert restored.metric[0].value == "1"
    assert restored.dataframe[0].value["Artist"].tolist() == [track.artist_names]

    restored.text_input(key="vibe_query").set_value("Introspective indie")
    next(
        button for button in restored.button if "Find My Vibe" in button.label
    ).click().run()
    assert not restored.exception
    assert "Found **1**" in restored.success[0].value
    assert any(track.track_name in markdown.value for markdown in restored.markdown)


@pytest.mark.usefixtures("_index_tracks")
def test_clear_preserves_other_records_when_owner_clears_their_library(
    *,
    signed_in_owner: AppTest,
    owner_library: VectorDBRepository,
    other_library: VectorDBRepository,
    legacy_library: VectorDBRepository,
) -> None:
    assert asyncio.run(owner_library.count()) == 1
    other_tracks = asyncio.run(other_library.list_all())
    legacy_tracks = asyncio.run(legacy_library.list_all())
    assert len(other_tracks) == len(legacy_tracks) == 1

    signed_in_owner.button(key="clear_library").click().run()
    signed_in_owner.button(key="confirm_clear_yes").click().run()

    assert not signed_in_owner.exception
    assert asyncio.run(owner_library.count()) == 0
    assert asyncio.run(other_library.list_all()) == other_tracks
    assert asyncio.run(legacy_library.list_all()) == legacy_tracks


def test_session_state_is_cleared_when_owner_disconnects(
    signed_in_owner: AppTest,
    create_account_session: Callable[[], AppTest],
) -> None:
    signed_in_owner.session_state["last_sync_tracks"] = []
    signed_in_owner.session_state["confirm_clear"] = True
    signed_in_owner.text_input(key="vibe_query").set_value("Introspective indie").run()

    next(
        button for button in signed_in_owner.button if "Disconnect" in button.label
    ).click().run()

    assert not signed_in_owner.exception
    assert signed_in_owner.session_state["user"] is None
    assert signed_in_owner.session_state["access_token"] is None
    for key in ("last_sync_tracks", "confirm_clear", "vibe_query"):
        assert key not in signed_in_owner.session_state
    restored = create_account_session().run()
    assert restored.session_state["user"] is None
