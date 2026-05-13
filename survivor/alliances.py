"""Alliance tracking and loyalty scoring for Survivor castaways.

Alliances are the backbone of Survivor strategy. This module tracks
which players are aligned, measures loyalty based on voting history,
and detects potential flippers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Alliance:
    """A named alliance between castaways."""

    name: str
    members: list[str] = field(default_factory=list)
    votes_together: int = 0
    votes_against: int = 0

    @property
    def loyalty_score(self) -> float:
        """Calculate loyalty as a ratio of votes together vs total tribal councils.

        Returns a float between 0.0 (no loyalty) and 1.0 (perfect loyalty).
        """
        total = self.votes_together + self.votes_against
        if total == 0:
            return 1.0  # New alliance, assume loyal until proven otherwise
        return self.votes_together / total

    @property
    def is_solid(self) -> bool:
        """An alliance is solid if loyalty is above 0.75."""
        return self.loyalty_score > 0.75


class AllianceTracker:
    """Track alliances and loyalty between Survivor castaways."""

    def __init__(self) -> None:
        self._alliances: dict[str, Alliance] = {}

    def form_alliance(self, name: str, members: list[str]) -> Alliance:
        """Form a new alliance with the given members."""
        alliance = Alliance(name=name, members=list(members))
        self._alliances[name] = alliance
        return alliance

    def add_to_alliance(self, alliance_name: str, castaway: str) -> None:
        """Bring a new member into an existing alliance."""
        if alliance_name not in self._alliances:
            raise ValueError(f"Alliance '{alliance_name}' does not exist")
        alliance = self._alliances[alliance_name]
        if castaway not in alliance.members:
            alliance.members.append(castaway)

    def record_vote(self, alliance_name: str, voted_together: bool) -> None:
        """Record whether an alliance voted together at tribal council."""
        if alliance_name not in self._alliances:
            raise ValueError(f"Alliance '{alliance_name}' does not exist")
        alliance = self._alliances[alliance_name]
        if voted_together:
            alliance.votes_together += 1
        else:
            alliance.votes_against += 1

    def get_allies(self, castaway: str) -> list[str]:
        """Get all players allied with the given castaway."""
        allies: set[str] = set()
        for alliance in self._alliances.values():
            if castaway in alliance.members:
                allies.update(m for m in alliance.members if m != castaway)
        return sorted(allies)

    def find_flippers(self) -> list[str]:
        """Identify castaways in alliances with low loyalty — potential flippers."""
        flippers: set[str] = set()
        for alliance in self._alliances.values():
            if not alliance.is_solid and alliance.votes_against > 0:
                flippers.update(alliance.members)
        return sorted(flippers)

    def list_alliances(self) -> list[str]:
        """Return names of all active alliances."""
        return list(self._alliances.keys())

    def get_alliance(self, name: str) -> Optional[Alliance]:
        """Get an alliance by name."""
        return self._alliances.get(name)

    def strongest_alliance(self) -> Optional[Alliance]:
        """Return the alliance with the highest loyalty score and most members."""
        if not self._alliances:
            return None
        return max(
            self._alliances.values(),
            key=lambda a: (a.loyalty_score, len(a.members)),
        )
