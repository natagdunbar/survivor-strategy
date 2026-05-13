"""Hidden Immunity Idol management.

In Survivor, Hidden Immunity Idols can negate all votes cast against a player
at tribal council. They must be played BEFORE the votes are read. An idol is
single-use and expires at final 5 (or final 4 in some seasons).

This module tracks idol possession, plays, and expiration.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class IdolStatus(Enum):
    """Status of a hidden immunity idol."""

    HIDDEN = "hidden"       # Still in the jungle, not yet found
    HELD = "held"           # Found and in a castaway's possession
    PLAYED = "played"       # Used at tribal council (successful or not)
    EXPIRED = "expired"     # Past the deadline to play (usually final 5)


@dataclass
class Idol:
    """A Hidden Immunity Idol."""

    holder: Optional[str]
    location: str
    status: IdolStatus = IdolStatus.HELD
    played_at_final: Optional[int] = None
    votes_negated: int = 0

    @property
    def is_playable(self) -> bool:
        """An idol can be played if it's held and hasn't expired."""
        return self.status == IdolStatus.HELD


class IdolManager:
    """Track all hidden immunity idols in the game."""

    def __init__(self, expire_at_final: int = 5) -> None:
        self._idols: list[Idol] = []
        self._expire_at_final = expire_at_final

    def find_idol(self, castaway: str, location: str = "unknown") -> Idol:
        """Record that a castaway found a hidden immunity idol."""
        idol = Idol(holder=castaway, location=location, status=IdolStatus.HELD)
        self._idols.append(idol)
        return idol

    def play_idol(self, castaway: str, played_for: Optional[str] = None, votes_negated: int = 0) -> Optional[Idol]:
        """Play an idol at tribal council.

        A castaway can play their idol for themselves or for another player.
        Returns the idol that was played, or None if they don't have one.
        """
        for idol in self._idols:
            if idol.holder == castaway and idol.is_playable:
                idol.status = IdolStatus.PLAYED
                idol.votes_negated = votes_negated
                return idol
        return None

    def check_expiration(self, players_remaining: int) -> list[Idol]:
        """Expire any idols if we've reached the expiration threshold."""
        expired = []
        if players_remaining <= self._expire_at_final:
            for idol in self._idols:
                if idol.status == IdolStatus.HELD:
                    idol.status = IdolStatus.EXPIRED
                    expired.append(idol)
        return expired

    def active_idols(self) -> list[tuple[str, str]]:
        """Return list of (holder, location) for all idols still in play."""
        return [
            (idol.holder or "unknown", idol.location)
            for idol in self._idols
            if idol.is_playable
        ]

    def holder_has_idol(self, castaway: str) -> bool:
        """Check if a castaway currently holds a playable idol."""
        return any(
            idol.holder == castaway and idol.is_playable
            for idol in self._idols
        )

    def total_idols_played(self) -> int:
        """Return total number of idols played this season."""
        return sum(1 for idol in self._idols if idol.status == IdolStatus.PLAYED)
