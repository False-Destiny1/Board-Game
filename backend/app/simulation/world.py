import random
from app.models.event import GameEvent, EventType

ENCOUNTERS = [
    {"type": EventType.WEATHER, "content": "天空乌云密布，暴风雨即将来临"},
    {"type": EventType.DISCOVERY, "content": "队伍发现了一座废弃的神殿"},
    {"type": EventType.COMBAT, "content": "一群哥布林从树丛中冲出！"},
    {"type": EventType.QUEST, "content": "一位受伤的旅人请求帮助"},
    {"type": EventType.DISCOVERY, "content": "地上有一串神秘的脚印"},
    {"type": EventType.COMBAT, "content": "一只巨狼挡住了去路"},
    {"type": EventType.DISCOVERY, "content": "发现一个装满金币的宝箱"},
    {"type": EventType.QUEST, "content": "远处传来求救声"},
    {"type": EventType.WEATHER, "content": "阳光明媚，适合赶路"},
    {"type": EventType.WEATHER, "content": "浓雾弥漫，视线受阻"},
]

LOCATIONS = ["森林小径", "山间隘口", "河边营地", "废弃村庄", "古老洞穴", "城镇广场", "酒馆", "市场", "神殿", "城墙"]


class WorldGenerator:
    def generate(self, turn: int, participants: list[str] | None = None) -> list[GameEvent]:
        events = []
        if random.random() < 0.4:
            enc = random.choice(ENCOUNTERS)
            events.append(GameEvent(type=enc["type"], turn=turn, participants=participants or [], content=enc["content"], location=random.choice(LOCATIONS)))
        if random.random() < 0.2:
            events.append(GameEvent(type=EventType.MOVEMENT, turn=turn, participants=participants or [], content=f"队伍移动到了{random.choice(LOCATIONS)}", location=random.choice(LOCATIONS)))
        if turn % 5 == 0:
            events.append(GameEvent(type=EventType.REST, turn=turn, participants=participants or [], content="队伍停下来休息", location=random.choice(LOCATIONS)))
        return events
