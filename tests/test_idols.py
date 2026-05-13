"""Tests for Hidden Immunity Idol management."""

from survivor.idols import IdolManager, IdolStatus


class TestIdolManager:
    """Test idol finding, playing, and expiration."""

    def test_find_idol(self) -> None:
        manager = IdolManager()
        idol = manager.find_idol("Tony", location="spy shack")
        assert idol.holder == "Tony"
        assert idol.status == IdolStatus.HELD
        assert idol.is_playable is True

    def test_play_idol(self) -> None:
        manager = IdolManager()
        manager.find_idol("Parvati", location="under the shelter")
        played = manager.play_idol("Parvati", votes_negated=5)
        assert played is not None
        assert played.status == IdolStatus.PLAYED
        assert played.votes_negated == 5
        assert played.is_playable is False

    def test_play_idol_without_having_one(self) -> None:
        manager = IdolManager()
        result = manager.play_idol("Sandra")
        assert result is None

    def test_active_idols(self) -> None:
        manager = IdolManager()
        manager.find_idol("Tony", location="spy shack")
        manager.find_idol("Kim", location="tree mail")
        manager.play_idol("Tony")
        active = manager.active_idols()
        assert len(active) == 1
        assert active[0] == ("Kim", "tree mail")

    def test_idol_expiration_at_final_5(self) -> None:
        manager = IdolManager(expire_at_final=5)
        manager.find_idol("Russell", location="camp")
        # Still 6 players — idol is valid
        expired = manager.check_expiration(players_remaining=6)
        assert len(expired) == 0
        # Down to 5 — idol expires
        expired = manager.check_expiration(players_remaining=5)
        assert len(expired) == 1
        assert expired[0].holder == "Russell"
        assert expired[0].status == IdolStatus.EXPIRED

    def test_holder_has_idol(self) -> None:
        manager = IdolManager()
        manager.find_idol("Cirie", location="beach")
        assert manager.holder_has_idol("Cirie") is True
        assert manager.holder_has_idol("Sandra") is False

    def test_total_idols_played(self) -> None:
        manager = IdolManager()
        manager.find_idol("Tony", location="well")
        manager.find_idol("Parvati", location="cliff")
        manager.play_idol("Tony")
        assert manager.total_idols_played() == 1
        manager.play_idol("Parvati")
        assert manager.total_idols_played() == 2
