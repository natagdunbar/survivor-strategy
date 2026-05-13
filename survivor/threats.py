"""Threat level assessment for Survivor castaways.

In Survivor, threats are typically categorized as:
- Physical: challenge beasts who win immunities (e.g., Ozzy, Joe)
- Strategic: master schemers who control votes (e.g., Boston Rob, Tony)
- Social: beloved players who win jury votes (e.g., Sandra, Cirie)

The biggest targets are usually "triple threats" who excel in all three.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ThreatType(Enum):
    """Categories of Survivor threats."""

    PHYSICAL = "physical"
    STRATEGIC = "strategic"
    SOCIAL = "social"


@dataclass
class ThreatProfile:
    """A castaway's threat assessment across all dimensions."""

    castaway: str
    physical: float = 5.0   # 1-10 scale
    strategic: float = 5.0
    social: float = 5.0
    challenge_wins: int = 0
    times_on_wrong_side: int = 0
    jury_votes_likely: int = 0

    @property
    def overall_threat(self) -> float:
        """Calculate overall threat level (weighted average).

        Strategic and social threats are weighted higher because
        they're harder to neutralize than physical threats (you can't
        just win immunity against a good social game).
        """
        return (self.physical * 0.25) + (self.strategic * 0.40) + (self.social * 0.35)

    @property
    def is_triple_threat(self) -> bool:
        """A triple threat scores 7+ in all three categories."""
        return self.physical >= 7.0 and self.strategic >= 7.0 and self.social >= 7.0

    @property
    def primary_threat_type(self) -> ThreatType:
        """Return the castaway's highest threat dimension."""
        scores = {
            ThreatType.PHYSICAL: self.physical,
            ThreatType.STRATEGIC: self.strategic,
            ThreatType.SOCIAL: self.social,
        }
        return max(scores, key=scores.get)  # type: ignore[arg-type]


# Pre-loaded profiles for legendary players
LEGENDARY_PROFILES: dict[str, ThreatProfile] = {
    "Parvati": ThreatProfile("Parvati", physical=7.0, strategic=9.0, social=9.5, challenge_wins=4),
    "Sandra": ThreatProfile("Sandra", physical=3.0, strategic=8.5, social=9.0, jury_votes_likely=7),
    "Boston Rob": ThreatProfile("Boston Rob", physical=7.5, strategic=9.5, social=7.0, challenge_wins=9),
    "Tony": ThreatProfile("Tony", physical=6.0, strategic=10.0, social=6.5, challenge_wins=4),
    "Cirie": ThreatProfile("Cirie", physical=3.0, strategic=9.5, social=10.0, jury_votes_likely=8),
    "Ozzy": ThreatProfile("Ozzy", physical=10.0, strategic=4.0, social=6.5, challenge_wins=14),
    "Kim": ThreatProfile("Kim", physical=8.0, strategic=9.0, social=9.0, challenge_wins=5),
    "Russell": ThreatProfile("Russell", physical=5.0, strategic=9.0, social=2.0, times_on_wrong_side=0),
    "Amanda": ThreatProfile("Amanda", physical=6.5, strategic=6.0, social=7.5, jury_votes_likely=4),
    "Tyson": ThreatProfile("Tyson", physical=8.0, strategic=7.5, social=6.0, challenge_wins=6),
}


class ThreatAssessor:
    """Assess and rank castaways by threat level."""

    def __init__(self) -> None:
        self._profiles: dict[str, ThreatProfile] = {}

    def evaluate(self, castaway: str, **overrides: float) -> ThreatProfile:
        """Evaluate a castaway's threat level.

        Uses legendary profiles as baseline if available, with optional overrides.
        """
        if castaway in LEGENDARY_PROFILES:
            profile = LEGENDARY_PROFILES[castaway]
            # Apply any overrides
            for attr, value in overrides.items():
                if hasattr(profile, attr):
                    setattr(profile, attr, value)
            self._profiles[castaway] = profile
        else:
            profile = ThreatProfile(castaway=castaway, **overrides)
            self._profiles[castaway] = profile
        return profile

    def top_threat(self) -> Optional[str]:
        """Return the name of the highest overall threat."""
        if not self._profiles:
            return None
        return max(self._profiles.values(), key=lambda p: p.overall_threat).castaway

    def rank_threats(self) -> list[tuple[str, float]]:
        """Rank all evaluated castaways by overall threat level."""
        ranked = sorted(
            self._profiles.values(),
            key=lambda p: p.overall_threat,
            reverse=True,
        )
        return [(p.castaway, round(p.overall_threat, 2)) for p in ranked]

    def find_triple_threats(self) -> list[str]:
        """Identify any triple threats — immediate targets for most alliances."""
        return [p.castaway for p in self._profiles.values() if p.is_triple_threat]

    def get_profile(self, castaway: str) -> Optional[ThreatProfile]:
        """Get a specific castaway's threat profile."""
        return self._profiles.get(castaway)
