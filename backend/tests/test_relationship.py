from app.social.relationship import RelationshipService


def test_default_relationship():
    svc = RelationshipService()
    rel = svc.get("aera", "kane")
    assert rel.score == 0.0


def test_update_relationship():
    svc = RelationshipService()
    svc.update("aera", "kane", 10.0, "一起战斗", turn=1)
    assert svc.get_score("aera", "kane") == 10.0


def test_relationship_clamp():
    svc = RelationshipService()
    svc.update("aera", "kane", 150.0, "超大好感")
    assert svc.get_score("aera", "kane") == 100.0

    svc.update("aera", "kane", -250.0, "超级仇恨")
    assert svc.get_score("aera", "kane") == -100.0


def test_get_allies_and_enemies():
    svc = RelationshipService()
    svc.update("aera", "kane", 60.0, "好战友")
    svc.update("aera", "tom", -40.0, "不信任")
    svc.update("aera", "sera", 30.0, "朋友")

    allies = svc.get_allies("aera", threshold=50.0)
    enemies = svc.get_enemies("aera", threshold=-30.0)
    assert "kane" in allies
    assert "tom" in enemies
    assert "sera" not in allies


def test_get_all_for_agent():
    svc = RelationshipService()
    svc.update("aera", "kane", 10.0, "test")
    svc.update("aera", "tom", -5.0, "test")
    all_rels = svc.get_all_for_agent("aera")
    assert len(all_rels) == 2
    assert all_rels["kane"] == 10.0
