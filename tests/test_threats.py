"""Tests for threat assessment."""

from survivor.threats import ThreatAssessor, ThreatType


class TestThreatAssessor:
    """Test threat evaluation and ranking."""

    def test_evaluate_legendary_player(self) -> None:
        assessor = ThreatAssessor()
        profile = assessor.evaluate("Parvati")
        assert profile.strategic == 9.0
        assert profile.social == 9.5
        assert profile.overall_threat > 8.0

    def test_evaluate_unknown_player(self) -> None:
        assessor = ThreatAssessor()
        profile = assessor.evaluate("New Player", physical=6.0, strategic=4.0, social=5.0)
        assert profile.castaway == "New Player"
        assert profile.physical == 6.0

    def test_top_threat(self) -> None:
        assessor = ThreatAssessor()
        assessor.evaluate("Ozzy")      # High physical, low strategic
        assessor.evaluate("Cirie")     # Low physical, but highest strategic + social
        assessor.evaluate("Tony")      # Highest strategic, weaker social
        # Cirie: (3*0.25)+(9.5*0.40)+(10*0.35) = 0.75+3.8+3.5 = 8.05... wait
        # Actually Cirie's overall = 3*0.25 + 9.5*0.40 + 10*0.35 = 0.75+3.8+3.5 = 8.05
        # Tony's overall = 6*0.25 + 10*0.40 + 6.5*0.35 = 1.5+4.0+2.275 = 7.775
        # Cirie wins on social weight
        assert assessor.top_threat() == "Cirie"

    def test_rank_threats(self) -> None:
        assessor = ThreatAssessor()
        assessor.evaluate("Sandra")
        assessor.evaluate("Russell")
        assessor.evaluate("Boston Rob")
        ranking = assessor.rank_threats()
        names = [name for name, _ in ranking]
        # Boston Rob should rank highest (well-rounded high scores)
        assert names[0] == "Boston Rob"

    def test_find_triple_threats(self) -> None:
        assessor = ThreatAssessor()
        assessor.evaluate("Parvati")     # 7.0, 9.0, 9.5 — triple threat
        assessor.evaluate("Kim")          # 8.0, 9.0, 9.0 — triple threat
        assessor.evaluate("Russell")      # 5.0, 9.0, 2.0 — NOT triple threat
        assessor.evaluate("Ozzy")         # 10.0, 4.0, 6.5 — NOT triple threat
        triple = assessor.find_triple_threats()
        assert "Parvati" in triple
        assert "Kim" in triple
        assert "Russell" not in triple
        assert "Ozzy" not in triple

    def test_primary_threat_type(self) -> None:
        assessor = ThreatAssessor()
        ozzy = assessor.evaluate("Ozzy")
        assert ozzy.primary_threat_type == ThreatType.PHYSICAL
        cirie = assessor.evaluate("Cirie")
        assert cirie.primary_threat_type == ThreatType.SOCIAL
        tony = assessor.evaluate("Tony")
        assert tony.primary_threat_type == ThreatType.STRATEGIC
