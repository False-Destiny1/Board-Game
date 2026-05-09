from datetime import datetime, timedelta
from app.models.relationship import Relationship, InteractionRecord


class RelationshipService:
    def __init__(self):
        self._relationships: dict[str, Relationship] = {}

    def _key(self, agent_from: str, agent_to: str) -> str:
        return f"{agent_from}->{agent_to}"

    def get(self, agent_from: str, agent_to: str) -> Relationship:
        key = self._key(agent_from, agent_to)
        if key not in self._relationships:
            self._relationships[key] = Relationship(
                agent_from=agent_from, agent_to=agent_to, score=0.0
            )
        return self._relationships[key]

    def get_score(self, agent_from: str, agent_to: str) -> float:
        return self.get(agent_from, agent_to).score

    def get_all_for_agent(self, agent_id: str) -> dict[str, float]:
        result = {}
        for key, rel in self._relationships.items():
            if rel.agent_from == agent_id:
                result[rel.agent_to] = rel.score
        return result

    def get_allies(self, agent_id: str, threshold: float = 50.0) -> list[str]:
        return [other for other, score in self.get_all_for_agent(agent_id).items()
                if score >= threshold]

    def get_enemies(self, agent_id: str, threshold: float = -30.0) -> list[str]:
        return [other for other, score in self.get_all_for_agent(agent_id).items()
                if score <= threshold]

    def update(self, agent_from: str, agent_to: str, delta: float,
               reason: str, turn: int = 0):
        rel = self.get(agent_from, agent_to)
        rel.score = max(-100.0, min(100.0, rel.score + delta))
        rel.interactions.append(InteractionRecord(
            turn=turn, description=reason, score_change=delta
        ))
        # Keep only last 20 interactions
        if len(rel.interactions) > 20:
            rel.interactions = rel.interactions[-20:]
        rel.last_updated = datetime.now()

    def apply_decay(self, decay_rate: float = 1.0):
        """Apply relationship decay for agents that haven't interacted recently."""
        cutoff = datetime.now() - timedelta(days=1)
        for rel in self._relationships.values():
            if rel.last_updated < cutoff and abs(rel.score) > 0:
                if rel.score > 0:
                    rel.score = max(0, rel.score - decay_rate)
                else:
                    rel.score = min(0, rel.score + decay_rate)

    def get_social_clusters(self, threshold: float = 40.0) -> list[list[str]]:
        """Detect friend groups based on mutual high relationships."""
        agents = set()
        for rel in self._relationships.values():
            agents.add(rel.agent_from)
            agents.add(rel.agent_to)

        visited = set()
        clusters = []
        for agent in agents:
            if agent in visited:
                continue
            cluster = self._bfs_cluster(agent, threshold, agents)
            if len(cluster) > 1:
                clusters.append(cluster)
                visited.update(cluster)
        return clusters

    def _bfs_cluster(self, start: str, threshold: float, all_agents: set) -> list[str]:
        from collections import deque
        queue = deque([start])
        cluster = {start}
        while queue:
            current = queue.popleft()
            for other in all_agents:
                if other in cluster:
                    continue
                score = self.get_score(current, other)
                if score >= threshold:
                    cluster.add(other)
                    queue.append(other)
        return list(cluster)
