from igbot.session_state import SessionState


def test_already_done_tracks_marked_keys(tmp_path):
    state = SessionState(path=tmp_path / "history.json")
    assert state.already_done("liked_posts", "abc") is False
    state.mark("liked_posts", "abc")
    assert state.already_done("liked_posts", "abc") is True


def test_pending_unfollows_respects_delay(tmp_path):
    state = SessionState(path=tmp_path / "history.json")
    state.mark("followed_users", "alice")

    assert state.pending_unfollows(after_seconds=999999) == []
    assert state.pending_unfollows(after_seconds=0) == ["alice"]

    state.mark("unfollowed_users", "alice")
    assert state.pending_unfollows(after_seconds=0) == []
