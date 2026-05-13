"""🏝️ Survivor Strategy Service — entry point."""

from survivor.alliances import AllianceTracker
from survivor.idols import IdolManager
from survivor.tribal import TribalCouncil
from survivor.threats import ThreatAssessor


def main() -> None:
    """Run a sample Survivor strategy analysis."""
    castaways = ["Parvati", "Boston Rob", "Sandra", "Tony", "Cirie", "Ozzy"]

    # Set up alliances
    tracker = AllianceTracker()
    tracker.form_alliance("Villains", ["Parvati", "Boston Rob", "Sandra"])
    tracker.form_alliance("Heroes", ["Cirie", "Ozzy"])
    tracker.add_to_alliance("Villains", "Tony")

    # Track idols
    idols = IdolManager()
    idols.find_idol("Tony", location="spy shack")
    idols.find_idol("Parvati", location="under the shelter")

    # Assess threats
    assessor = ThreatAssessor()
    for castaway in castaways:
        assessor.evaluate(castaway)

    # Simulate tribal council
    tribal = TribalCouncil(castaways, tracker, idols, assessor)
    recommendation = tribal.recommend_vote()

    print("🏝️  SURVIVOR STRATEGY ANALYSIS")
    print("=" * 40)
    print(f"\n📊 Active alliances: {tracker.list_alliances()}")
    print(f"🗿 Idols in play: {idols.active_idols()}")
    print(f"⚠️  Top threat: {assessor.top_threat()}")
    print(f"\n🔥 Vote recommendation: {recommendation}")
    print("\nThe tribe has spoken. 🔥")


if __name__ == "__main__":
    main()
