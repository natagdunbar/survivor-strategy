"""Tests for Tribal Council vote simulation."""

from survivor.alliances import AllianceTracker
from survivor.idols import IdolManager
from survivor.threats import ThreatAssessor
from survivor.tribal import TribalCouncil


class TestTribalCouncil:
    """Test vote recommendations and tribal simulation."""

    def setup_method(self) -> None:
        """Set up a Heroes vs Villains-style tribal council."""
        self.castaways = ["Parvati", "Sandra", "Boston Rob", "Tony", "Cirie", "Ozzy"]

        self.alliances = AllianceTracker()
        self.alliances.form_alliance("Villains", ["Parvati", "Sandra", "Tony"])
        self.alliances.form_alliance("Heroes", ["Boston Rob", "Cirie", "Ozzy"])

        self.idols = IdolManager()
        self.idols.find_idol("Tony", location="spy shack")

        self.threats = ThreatAssessor()
        for castaway in self.castaways:
            self.threats.evaluate(castaway)

    def test_eligible_targets_excludes_immune(self) -> None:
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=self.idols,
            threats=self.threats,
            immune_players=["Ozzy"],
        )
        eligible = tribal.eligible_targets()
        assert "Ozzy" not in eligible
        assert "Parvati" in eligible

    def test_recommend_vote_avoids_idol_holders(self) -> None:
        """Strategy should avoid voting Tony since he has an idol."""
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=self.idols,
            threats=self.threats,
        )
        recommendation = tribal.recommend_vote()
        # Tony has the highest threat score but holds an idol
        assert recommendation != "Tony"

    def test_recommend_vote_targets_triple_threats(self) -> None:
        """Triple threats without idols should be priority targets."""
        # Parvati is a triple threat in LEGENDARY_PROFILES
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=IdolManager(),  # No idols in play
            threats=self.threats,
        )
        recommendation = tribal.recommend_vote()
        # Should target one of the triple threats
        triple_threats = self.threats.find_triple_threats()
        if triple_threats:
            assert recommendation in triple_threats

    def test_recommend_vote_for_specific_voter(self) -> None:
        """Voter should not target themselves."""
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=self.idols,
            threats=self.threats,
        )
        # Boston Rob is allied with Cirie and Ozzy (Heroes)
        recommendation = tribal.recommend_vote(voter="Boston Rob")
        assert recommendation != "Boston Rob"
        # Should not target own allies
        assert recommendation not in ["Cirie", "Ozzy"]

    def test_simulate_vote_basic(self) -> None:
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=IdolManager(),  # No idols
            threats=self.threats,
        )
        votes = {
            "Parvati": "Ozzy",
            "Sandra": "Ozzy",
            "Tony": "Ozzy",
            "Boston Rob": "Parvati",
            "Cirie": "Parvati",
            "Ozzy": "Parvati",
        }
        result = tribal.simulate_vote(votes)
        assert result.eliminated == "Ozzy"
        assert result.vote_count["Ozzy"] == 3
        assert result.idol_played is False

    def test_simulate_vote_with_idol_play(self) -> None:
        """Tony should play his idol if he has the most votes."""
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=self.idols,
            threats=self.threats,
        )
        votes = {
            "Parvati": "Boston Rob",
            "Sandra": "Tony",
            "Boston Rob": "Tony",
            "Cirie": "Tony",
            "Ozzy": "Tony",
            "Tony": "Boston Rob",
        }
        result = tribal.simulate_vote(votes)
        assert result.idol_played is True
        assert result.idol_negated_votes == 4
        # Tony's votes negated, so Boston Rob goes home
        assert result.eliminated == "Boston Rob"

    def test_split_vote_strategy(self) -> None:
        tribal = TribalCouncil(
            castaways=self.castaways,
            alliances=self.alliances,
            idols=self.idols,
            threats=self.threats,
        )
        split = tribal.split_vote_strategy(
            primary_target="Tony",
            backup_target="Sandra",
            alliance_size=4,
        )
        assert split["Tony"] == 3   # majority
        assert split["Sandra"] == 1  # minority
        assert split["Tony"] + split["Sandra"] == 4
