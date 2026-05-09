from app.simulation.conflict import ConflictResolver
from app.social.relationship import RelationshipService
from app.models.action import Action, ActionType


def test_no_conflict():
    rs = RelationshipService()
    r = ConflictResolver(rs)
    a1 = Action(agent_id="aera", action_type=ActionType.MOVE, content="走")
    a2 = Action(agent_id="kane", action_type=ActionType.OBSERVE, content="看")
    assert r.has_conflict(a1, a2) is False


def test_conflict_targeting():
    rs = RelationshipService()
    r = ConflictResolver(rs)
    a1 = Action(agent_id="aera", action_type=ActionType.ATTACK, content="攻", target="kane")
    a2 = Action(agent_id="kane", action_type=ActionType.ATTACK, content="反", target="aera")
    assert r.has_conflict(a1, a2) is True


def test_resolve_winner():
    rs = RelationshipService()
    rs.update("aera", "kane", 80.0, "ally")
    r = ConflictResolver(rs)
    actions = [
        Action(agent_id="aera", action_type=ActionType.ATTACK, content="攻", target="kane"),
        Action(agent_id="kane", action_type=ActionType.ATTACK, content="反", target="aera"),
    ]
    result = r.resolve(actions)
    assert len(result) == 1 and result[0].agent_id == "aera"
