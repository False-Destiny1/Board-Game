from app.social.relationship import RelationshipService
from app.social.graph import SocialGraph


def test_full_graph_structure():
    rs = RelationshipService()
    rs.update("aera", "kane", 60.0, "test")
    rs.update("kane", "aera", 55.0, "test")
    rs.update("aera", "tom", -30.0, "test")

    graph = SocialGraph(rs)
    result = graph.get_full_graph(["aera", "kane", "tom"])
    assert len(result["nodes"]) == 3
    assert len(result["edges"]) == 3


def test_relationship_summary():
    rs = RelationshipService()
    rs.update("aera", "kane", 70.0, "ally")
    rs.update("aera", "sera", 30.0, "friend")
    rs.update("aera", "tom", -10.0, "neutral")
    rs.update("aera", "darl", -60.0, "enemy")

    graph = SocialGraph(rs)
    summary = graph.get_relationship_summary("aera")
    assert "kane" in summary["allies"]
    assert "sera" in summary["friends"]
    assert "tom" in summary["neutral"]
    assert "darl" in summary["enemies"]
