"""Tests for alliance tracking."""

import pytest

from survivor.alliances import AllianceTracker


class TestAllianceTracker:
    """Test alliance formation and loyalty tracking."""

    def test_form_alliance(self) -> None:
        tracker = AllianceTracker()
        alliance = tracker.form_alliance("Black Widow Brigade", ["Parvati", "Cirie", "Amanda"])
        assert alliance.name == "Black Widow Brigade"
        assert "Parvati" in alliance.members
        assert "Cirie" in alliance.members
        assert "Amanda" in alliance.members

    def test_add_to_alliance(self) -> None:
        tracker = AllianceTracker()
        tracker.form_alliance("Villains", ["Parvati", "Russell"])
        tracker.add_to_alliance("Villains", "Sandra")
        alliance = tracker.get_alliance("Villains")
        assert alliance is not None
        assert "Sandra" in alliance.members

    def test_loyalty_score_new_alliance(self) -> None:
        tracker = AllianceTracker()
        alliance = tracker.form_alliance("Stealth R Us", ["Boston Rob", "Phillip", "Natalie"])
        # New alliance assumes loyalty
        assert alliance.loyalty_score == 1.0
        assert alliance.is_solid is True

    def test_loyalty_score_after_votes(self) -> None:
        tracker = AllianceTracker()
        tracker.form_alliance("Cops R Us", ["Tony", "Sarah"])
        # Vote together 3 times, against once
        tracker.record_vote("Cops R Us", voted_together=True)
        tracker.record_vote("Cops R Us", voted_together=True)
        tracker.record_vote("Cops R Us", voted_together=True)
        tracker.record_vote("Cops R Us", voted_together=False)
        alliance = tracker.get_alliance("Cops R Us")
        assert alliance is not None
        assert alliance.loyalty_score == 0.75
        assert alliance.is_solid is False  # 0.75 is not > 0.75

    def test_get_allies(self) -> None:
        tracker = AllianceTracker()
        tracker.form_alliance("Villains", ["Parvati", "Russell", "Sandra"])
        tracker.form_alliance("Black Widow Brigade", ["Parvati", "Cirie", "Amanda"])
        allies = tracker.get_allies("Parvati")
        assert "Russell" in allies
        assert "Sandra" in allies
        assert "Cirie" in allies
        assert "Amanda" in allies
        assert "Parvati" not in allies

    def test_find_flippers(self) -> None:
        tracker = AllianceTracker()
        tracker.form_alliance("Aitu Four", ["Yul", "Ozzy", "Becky", "Sundra"])
        tracker.record_vote("Aitu Four", voted_together=True)
        tracker.record_vote("Aitu Four", voted_together=True)
        tracker.record_vote("Aitu Four", voted_together=False)
        tracker.record_vote("Aitu Four", voted_together=False)
        # Loyalty is 0.5 — they're all potential flippers
        flippers = tracker.find_flippers()
        assert "Ozzy" in flippers

    def test_add_to_nonexistent_alliance_raises(self) -> None:
        tracker = AllianceTracker()
        with pytest.raises(ValueError, match="does not exist"):
            tracker.add_to_alliance("Ghost Island", "Wendell")

    def test_strongest_alliance(self) -> None:
        tracker = AllianceTracker()
        tracker.form_alliance("Rob's Army", ["Boston Rob", "Amber", "Rob C"])
        tracker.form_alliance("Solo", ["Russell"])
        tracker.record_vote("Rob's Army", voted_together=True)
        tracker.record_vote("Rob's Army", voted_together=True)
        strongest = tracker.strongest_alliance()
        assert strongest is not None
        assert strongest.name == "Rob's Army"
