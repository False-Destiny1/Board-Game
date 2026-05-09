from app.simulation.world import WorldGenerator, ENCOUNTERS, LOCATIONS
from app.models.event import EventType

def test_world_generator_returns_list():
    events = WorldGenerator().generate(turn=1, participants=["aera"])
    assert isinstance(events, list)

def test_rest_every_5_turns():
    gen = WorldGenerator()
    for turn in [5, 10, 15]:
        events = gen.generate(turn=turn, participants=["aera"])
        assert any(e.type == EventType.REST for e in events)

def test_encounters_exist():
    assert len(ENCOUNTERS) > 0 and len(LOCATIONS) > 0
