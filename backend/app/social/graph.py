from app.social.relationship import RelationshipService


class SocialGraph:
    def __init__(self, relationship_service: RelationshipService):
        self.rs = relationship_service

    def get_full_graph(self, agent_ids: list[str]) -> dict:
        nodes = []
        edges = []
        for agent_id in agent_ids:
            nodes.append({"id": agent_id, "label": agent_id})
            relationships = self.rs.get_all_for_agent(agent_id)
            for target, score in relationships.items():
                color = "#4caf50" if score > 0 else "#f44336" if score < 0 else "#9e9e9e"
                edges.append({
                    "from": agent_id,
                    "to": target,
                    "value": abs(score),
                    "color": {"color": color},
                    "title": f"{agent_id} -> {target}: {score:.1f}",
                })
        return {"nodes": nodes, "edges": edges}

    def get_relationship_summary(self, agent_id: str) -> dict:
        relationships = self.rs.get_all_for_agent(agent_id)
        allies = {k: v for k, v in relationships.items() if v > 50}
        friends = {k: v for k, v in relationships.items() if 20 < v <= 50}
        neutral = {k: v for k, v in relationships.items() if -20 <= v <= 20}
        suspicious = {k: v for k, v in relationships.items() if -50 < v < -20}
        enemies = {k: v for k, v in relationships.items() if v <= -50}
        return {
            "allies": allies,
            "friends": friends,
            "neutral": neutral,
            "suspicious": suspicious,
            "enemies": enemies,
        }
