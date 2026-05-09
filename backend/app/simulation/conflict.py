from app.models.action import Action, ActionType
from app.social.relationship import RelationshipService

CONFLICT_PAIRS = {(ActionType.ATTACK, ActionType.DEFEND), (ActionType.TRADE, ActionType.ATTACK)}


class ConflictResolver:
    def __init__(self, rs: RelationshipService):
        self.rs = rs

    def has_conflict(self, a: Action, b: Action) -> bool:
        if a.target == b.agent_id or b.target == a.agent_id:
            return True
        pair = (a.action_type, b.action_type)
        return pair in CONFLICT_PAIRS or pair[::-1] in CONFLICT_PAIRS

    def resolve(self, actions: list[Action]) -> list[Action]:
        if len(actions) <= 1:
            return actions
        resolved, used = [], set()
        for i, a in enumerate(actions):
            if i in used:
                continue
            conflict = False
            for j, b in enumerate(actions[i+1:], i+1):
                if j in used:
                    continue
                if self.has_conflict(a, b):
                    resolved.append(self._pick_winner(a, b))
                    used.update([i, j])
                    conflict = True
                    break
            if not conflict:
                resolved.append(a)
                used.add(i)
        return resolved

    def _pick_winner(self, a: Action, b: Action) -> Action:
        sa = self.rs.get_score(a.agent_id, b.agent_id)
        sb = self.rs.get_score(b.agent_id, a.agent_id)
        return a if (sa + (100 - sb)) / 2 >= 0 else b
