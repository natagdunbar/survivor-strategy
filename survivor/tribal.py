"""Tribal Council vote simulation.

At Tribal Council, the majority vote determines who is eliminated.
Key Survivor voting rules:
- Simple majority wins (plurality if vote is split)
- Hidden Immunity Idols negate votes BEFORE they're counted
- If a player is idoled out, the person with the next most votes leaves
- Ties go to a revote (only the tied players are voted on)
- If revote is still tied, it goes to rocks (random elimination)
- Players with individual immunity cannot be voted out
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from survivor.alliances import AllianceTracker
from survivor.idols import IdolManager
from survivor.threats import ThreatAssessor


@dataclass
class VoteResult:
    """The outcome of a tribal council vote."""

    eliminated: str
    vote_count: dict[str, int]
    idol_played: bool = False
    idol_negated_votes: int = 0
    went_to_rocks: bool = False


@dataclass
class TribalCouncil:
    """Simulate and recommend votes for Tribal Council."""

    castaways: list[str]
    alliances: AllianceTracker
    idols: IdolManager
    threats: ThreatAssessor
    immune_players: list[str] = field(default_factory=list)

    def eligible_targets(self) -> list[str]:
        """Return castaways who can be voted out (not immune)."""
        return [c for c in self.castaways if c not in self.immune_players]

    def recommend_vote(self, voter: Optional[str] = None) -> str:
        """Recommend who to vote for based on game state.

        Strategy priority:
        1. Target triple threats (unless they have an idol — then blindside later)
        2. Target players outside your alliance with high threat scores
        3. If no clear target, go for the biggest strategic threat
        4. Avoid targeting idol holders unless you can split votes
        """
        eligible = self.eligible_targets()
        if not eligible:
            return "No valid targets"

        # Priority 1: Triple threats without idols
        triple_threats = self.threats.find_triple_threats()
        for target in triple_threats:
            if target in eligible and not self.idols.holder_has_idol(target):
                return target

        # Priority 2: Highest threat who isn't in voter's alliance
        voter_allies = set()
        if voter:
            voter_allies = set(self.alliances.get_allies(voter))

        threat_ranking = self.threats.rank_threats()
        for name, _score in threat_ranking:
            if name in eligible and name not in voter_allies and name != voter:
                if not self.idols.holder_has_idol(name):
                    return name

        # Priority 3: Just pick the highest threat who's eligible
        for name, _score in threat_ranking:
            if name in eligible and name != voter:
                return name

        # Fallback
        return eligible[0] if eligible else "No valid targets"

    def simulate_vote(self, votes: dict[str, str]) -> VoteResult:
        """Simulate a tribal council vote with idol plays.

        Args:
            votes: mapping of voter -> who they voted for

        Returns:
            VoteResult with the eliminated castaway and details
        """
        # Count raw votes
        vote_counts: dict[str, int] = {}
        for target in votes.values():
            vote_counts[target] = vote_counts.get(target, 0) + 1

        # Check for idol plays (simple sim: player with most votes plays idol if they have one)
        idol_played = False
        idol_negated = 0
        top_target = max(vote_counts, key=vote_counts.get)  # type: ignore[arg-type]

        if self.idols.holder_has_idol(top_target):
            idol = self.idols.play_idol(top_target, votes_negated=vote_counts[top_target])
            if idol:
                idol_played = True
                idol_negated = vote_counts[top_target]
                del vote_counts[top_target]

        if not vote_counts:
            # Everyone's votes were negated — no elimination (rare edge case)
            return VoteResult(
                eliminated="nobody",
                vote_count={},
                idol_played=idol_played,
                idol_negated_votes=idol_negated,
            )

        eliminated = max(vote_counts, key=vote_counts.get)  # type: ignore[arg-type]

        return VoteResult(
            eliminated=eliminated,
            vote_count=vote_counts,
            idol_played=idol_played,
            idol_negated_votes=idol_negated,
        )

    def split_vote_strategy(self, primary_target: str, backup_target: str, alliance_size: int) -> dict[str, int]:
        """Calculate a vote split to flush an idol.

        In modern Survivor, alliances split votes to neutralize idols:
        - Majority on primary target
        - Minority on backup target
        - If primary plays idol, backup goes home on revote
        """
        majority = (alliance_size // 2) + 1
        minority = alliance_size - majority
        return {
            primary_target: majority,
            backup_target: minority,
        }
