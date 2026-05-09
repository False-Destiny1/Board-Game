# 桌游小镇社会模拟 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a tabletop RPG social simulation with 8 agents, memory system, social graph, and player interaction.

**Architecture:** FastAPI backend with LangGraph agent decision graphs, Milvus vector memory storage, event-driven simulation engine, Vue3 monitoring dashboard. Player controls one character while 7 LLM agents react autonomously.

**Tech Stack:** FastAPI, LangChain, LangGraph, Milvus, Vue3, Vite, TypeScript, Element Plus, D3.js, SQLite, Qwen/DeepSeek (OpenAI-compatible)

---

## Phase 1: Project Setup & Foundation

### Task 1: Backend Project Scaffolding

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/test_main.py`

- [ ] **Step 1: Create backend directory structure**

```bash
mkdir -p backend/app/models backend/app/simulation backend/app/agents/characters
mkdir -p backend/app/memory backend/app/social backend/app/player
mkdir -p backend/app/api backend/app/llm backend/tests
```

- [ ] **Step 2: Write requirements.txt**

```txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
langchain==0.3.0
langchain-openai==0.2.0
langgraph==0.2.0
pymilvus==2.4.0
pydantic==2.9.0
python-dotenv==1.0.0
websockets==12.0
aiosqlite==0.20.0
httpx==0.27.0
pytest==8.3.0
pytest-asyncio==0.24.0
```

- [ ] **Step 3: Write config.py**

```python
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Board Game Town"
    debug: bool = True

    # LLM
    llm_api_key: str = ""
    llm_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_model: str = "qwen-plus"

    # Embedding
    embedding_model: str = "text-embedding-v3"
    embedding_dim: int = 1024

    # Milvus
    milvus_host: str = "localhost"
    milvus_port: int = 19530

    # Database
    database_url: str = "sqlite+aiosqlite:///./board_game_town.db"

    # Simulation
    memory_reflection_threshold: int = 50
    retrieval_top_k: int = 10
    recency_weight: float = 0.3
    importance_weight: float = 0.4
    relevance_weight: float = 0.3

    model_config = {"env_file": ".env"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

- [ ] **Step 4: Write main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name, debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 5: Write test_main.py**

```python
from fastapi.testclient import TestClient
from app.main import app


def test_health():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 6: Run test to verify**

Run: `cd backend && python -m pytest tests/test_main.py -v`
Expected: PASS

- [ ] **Step 7: Commit**

```bash
git add backend/
git commit -m "feat: backend project scaffolding with FastAPI"
```

---

### Task 2: Data Models

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/character.py`
- Create: `backend/app/models/memory.py`
- Create: `backend/app/models/relationship.py`
- Create: `backend/app/models/event.py`
- Create: `backend/app/models/action.py`
- Create: `backend/tests/test_models.py`

- [ ] **Step 1: Write character.py**

```python
from pydantic import BaseModel


class CharacterStats(BaseModel):
    hp: int = 100
    max_hp: int = 100
    mp: int = 50
    max_mp: int = 50
    strength: int = 10
    agility: int = 10
    intelligence: int = 10
    charisma: int = 10


class Character(BaseModel):
    id: str
    name: str
    name_en: str
    character_class: str
    personality: str
    backstory: str
    traits: list[str]
    social_role: str
    stats: CharacterStats = CharacterStats()
    current_mood: str = "neutral"
    goals: list[str] = []
    system_prompt: str = ""
```

- [ ] **Step 2: Write memory.py**

```python
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class MemoryType(str, Enum):
    EVENT = "event"
    REFLECTION = "reflection"
    CONVERSATION = "conversation"


class Memory(BaseModel):
    id: str = ""
    agent_id: str
    content: str
    memory_type: MemoryType = MemoryType.EVENT
    timestamp: datetime = Field(default_factory=datetime.now)
    importance: float = 5.0  # 1-10
    embedding: list[float] = []
    related_agents: list[str] = []
    event_type: str = ""
    accessed_count: int = 0
    last_accessed: datetime | None = None
```

- [ ] **Step 3: Write relationship.py**

```python
from datetime import datetime
from pydantic import BaseModel, Field


class InteractionRecord(BaseModel):
    turn: int
    description: str
    score_change: float
    timestamp: datetime = Field(default_factory=datetime.now)


class Relationship(BaseModel):
    agent_from: str
    agent_to: str
    score: float = 0.0  # -100 to 100
    interactions: list[InteractionRecord] = []
    last_updated: datetime = Field(default_factory=datetime.now)
```

- [ ] **Step 4: Write event.py**

```python
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class EventType(str, Enum):
    DIALOGUE = "dialogue"
    COMBAT = "combat"
    MOVEMENT = "movement"
    TRADE = "trade"
    DISCOVERY = "discovery"
    WEATHER = "weather"
    CONFLICT = "conflict"
    QUEST = "quest"
    REST = "rest"
    DEATH = "death"


class GameEvent(BaseModel):
    id: str = ""
    type: EventType
    turn: int
    participants: list[str] = []
    content: str
    location: str = ""
    consequences: dict = {}
    timestamp: datetime = Field(default_factory=datetime.now)
```

- [ ] **Step 5: Write action.py**

```python
from enum import Enum
from pydantic import BaseModel


class ActionType(str, Enum):
    DIALOGUE = "dialogue"
    MOVE = "move"
    ATTACK = "attack"
    DEFEND = "defend"
    USE_ITEM = "use_item"
    TRADE = "trade"
    REST = "rest"
    EXPLORE = "explore"
    OBSERVE = "observe"


class Action(BaseModel):
    agent_id: str
    action_type: ActionType
    content: str
    target: str | None = None
    parameters: dict = {}
```

- [ ] **Step 6: Write test_models.py**

```python
from app.models.character import Character, CharacterStats
from app.models.memory import Memory, MemoryType
from app.models.relationship import Relationship
from app.models.event import GameEvent, EventType
from app.models.action import Action, ActionType


def test_character_creation():
    c = Character(
        id="aera",
        name="艾拉",
        name_en="Aera",
        character_class="游侠",
        personality="冷静、有责任感",
        backstory="曾是王国卫队长",
        traits=["leader", "calm"],
        social_role="领导者",
    )
    assert c.id == "aera"
    assert c.stats.hp == 100


def test_memory_creation():
    m = Memory(agent_id="aera", content="凯恩在战斗中救了我")
    assert m.memory_type == MemoryType.EVENT
    assert m.importance == 5.0


def test_relationship_score_range():
    r = Relationship(agent_from="aera", agent_to="kane", score=75.0)
    assert -100 <= r.score <= 100


def test_game_event():
    e = GameEvent(type=EventType.DIALOGUE, turn=1, content="艾拉说：我们出发吧")
    assert e.type == EventType.DIALOGUE


def test_action():
    a = Action(agent_id="kane", action_type=ActionType.ATTACK, content="挥剑攻击")
    assert a.action_type == ActionType.ATTACK
```

- [ ] **Step 7: Run tests**

Run: `cd backend && python -m pytest tests/test_models.py -v`
Expected: 5 PASS

- [ ] **Step 8: Commit**

```bash
git add backend/app/models/ backend/tests/test_models.py
git commit -m "feat: add pydantic data models for character, memory, relationship, event, action"
```

---

### Task 3: LLM Client

**Files:**
- Create: `backend/app/llm/__init__.py`
- Create: `backend/app/llm/client.py`
- Create: `backend/app/llm/embeddings.py`
- Create: `backend/tests/test_llm.py`

- [ ] **Step 1: Write client.py**

```python
from langchain_openai import ChatOpenAI
from app.config import get_settings


def get_llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.llm_model,
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        temperature=0.7,
    )


async def generate_text(prompt: str) -> str:
    llm = get_llm()
    response = await llm.ainvoke(prompt)
    return response.content


async def generate_json(prompt: str) -> dict:
    import json
    llm = get_llm()
    response = await llm.ainvoke(prompt + "\n\n请只返回JSON，不要其他文字。")
    return json.loads(response.content)
```

- [ ] **Step 2: Write embeddings.py**

```python
from langchain_openai import OpenAIEmbeddings
from app.config import get_settings


def get_embeddings() -> OpenAIEmbeddings:
    settings = get_settings()
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.llm_api_key,
        openai_api_base=settings.llm_base_url,
    )


async def embed_text(text: str) -> list[float]:
    embeddings = get_embeddings()
    return await embeddings.aembed_query(text)


async def embed_texts(texts: list[str]) -> list[list[float]]:
    embeddings = get_embeddings()
    return await embeddings.aembed_documents(texts)
```

- [ ] **Step 3: Write test_llm.py**

```python
from app.llm.client import get_llm
from app.llm.embeddings import get_embeddings


def test_llm_initialization():
    llm = get_llm()
    assert llm is not None


def test_embeddings_initialization():
    emb = get_embeddings()
    assert emb is not None
```

- [ ] **Step 4: Run tests**

Run: `cd backend && python -m pytest tests/test_llm.py -v`
Expected: 2 PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/llm/ backend/tests/test_llm.py
git commit -m "feat: add LLM client and embedding service"
```

---

### Task 4: SQLite Database Setup

**Files:**
- Create: `backend/app/database.py`
- Create: `backend/app/models/db_models.py`
- Create: `backend/tests/test_database.py`

- [ ] **Step 1: Write database.py**

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings

settings = get_settings()
engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    async with async_session() as session:
        yield session
```

- [ ] **Step 2: Write db_models.py**

```python
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Integer, JSON
from app.database import Base


class RelationshipDB(Base):
    __tablename__ = "relationships"
    id = Column(Integer, primary_key=True, autoincrement=True)
    agent_from = Column(String, nullable=False, index=True)
    agent_to = Column(String, nullable=False, index=True)
    score = Column(Float, default=0.0)
    interactions = Column(JSON, default=list)
    last_updated = Column(DateTime, default=datetime.now)


class AgentStateDB(Base):
    __tablename__ = "agent_states"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    character_class = Column(String)
    current_mood = Column(String, default="neutral")
    hp = Column(Integer, default=100)
    mp = Column(Integer, default=50)
    location = Column(String, default="town_square")
    goals = Column(JSON, default=list)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SimulationStateDB(Base):
    __tablename__ = "simulation_state"
    id = Column(Integer, primary_key=True, default=1)
    current_turn = Column(Integer, default=0)
    status = Column(String, default="stopped")
    player_agent_id = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
```

- [ ] **Step 3: Write test_database.py**

```python
import pytest
from app.database import Base, engine
from app.models.db_models import RelationshipDB, AgentStateDB


@pytest.mark.asyncio
async def test_db_tables_exist():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    assert "relationships" in Base.metadata.tables
    assert "agent_states" in Base.metadata.tables
```

- [ ] **Step 4: Run tests**

Run: `cd backend && python -m pytest tests/test_database.py -v`
Expected: 1 PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/database.py backend/app/models/db_models.py backend/tests/test_database.py
git commit -m "feat: add SQLite database setup with SQLAlchemy async"
```

---

### Task 5: Event Bus

**Files:**
- Create: `backend/app/simulation/__init__.py`
- Create: `backend/app/simulation/event_bus.py`
- Create: `backend/tests/test_event_bus.py`

- [ ] **Step 1: Write event_bus.py**

```python
import asyncio
from collections import defaultdict
from typing import Callable, Any
from app.models.event import GameEvent, EventType


class EventBus:
    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self._history: list[GameEvent] = []

    def subscribe(self, event_type: EventType | str, handler: Callable):
        key = event_type.value if isinstance(event_type, EventType) else event_type
        self._handlers[key].append(handler)

    def subscribe_all(self, handler: Callable):
        self._handlers["*"].append(handler)

    async def emit(self, event: GameEvent):
        self._history.append(event)
        key = event.type.value
        handlers = self._handlers.get(key, []) + self._handlers.get("*", [])
        if handlers:
            await asyncio.gather(*[h(event) for h in handlers])

    def get_history(self, event_type: EventType | None = None, limit: int = 100) -> list[GameEvent]:
        if event_type:
            filtered = [e for e in self._history if e.type == event_type]
        else:
            filtered = self._history
        return filtered[-limit:]

    def clear_history(self):
        self._history.clear()
```

- [ ] **Step 2: Write test_event_bus.py**

```python
import pytest
import asyncio
from app.simulation.event_bus import EventBus
from app.models.event import GameEvent, EventType


@pytest.mark.asyncio
async def test_event_bus_subscribe_and_emit():
    bus = EventBus()
    received = []

    async def handler(event: GameEvent):
        received.append(event)

    bus.subscribe(EventType.DIALOGUE, handler)
    event = GameEvent(type=EventType.DIALOGUE, turn=1, content="Hello")
    await bus.emit(event)
    assert len(received) == 1
    assert received[0].content == "Hello"


@pytest.mark.asyncio
async def test_event_bus_subscribe_all():
    bus = EventBus()
    received = []

    async def handler(event: GameEvent):
        received.append(event)

    bus.subscribe_all(handler)
    await bus.emit(GameEvent(type=EventType.DIALOGUE, turn=1, content="A"))
    await bus.emit(GameEvent(type=EventType.COMBAT, turn=1, content="B"))
    assert len(received) == 2


def test_event_history():
    bus = EventBus()
    assert bus.get_history() == []
```

- [ ] **Step 3: Run tests**

Run: `cd backend && python -m pytest tests/test_event_bus.py -v`
Expected: 3 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/simulation/ backend/tests/test_event_bus.py
git commit -m "feat: add event bus with subscribe/emit/history"
```

---

## Phase 2: Memory System

### Task 6: Milvus Memory Store

**Files:**
- Create: `backend/app/memory/__init__.py`
- Create: `backend/app/memory/store.py`
- Create: `backend/tests/test_memory_store.py`

- [ ] **Step 1: Write store.py**

```python
import uuid
from datetime import datetime
from pymilvus import Collection, FieldSchema, CollectionSchema, DataType, connections
from app.config import get_settings
from app.models.memory import Memory, MemoryType


class MemoryStore:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.collection_name = f"memory_{agent_id}"
        self.settings = get_settings()
        self._ensure_connection()
        self._ensure_collection()

    def _ensure_connection(self):
        try:
            connections.connect(
                alias="default",
                host=self.settings.milvus_host,
                port=self.settings.milvus_port,
            )
        except Exception:
            pass  # Already connected

    def _ensure_collection(self):
        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, is_primary=True, max_length=64),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=4096),
            FieldSchema(name="memory_type", dtype=DataType.VARCHAR, max_length=32),
            FieldSchema(name="timestamp", dtype=DataType.INT64),
            FieldSchema(name="importance", dtype=DataType.FLOAT),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.settings.embedding_dim),
            FieldSchema(name="related_agents", dtype=DataType.VARCHAR, max_length=512),
            FieldSchema(name="event_type", dtype=DataType.VARCHAR, max_length=32),
            FieldSchema(name="accessed_count", dtype=DataType.INT64),
        ]
        schema = CollectionSchema(fields, description=f"Memory for agent {self.agent_id}")
        try:
            self.collection = Collection(self.collection_name, schema)
            self.collection.create_index(
                field_name="embedding",
                index_params={"metric_type": "COSINE", "index_type": "IVF_FLAT", "params": {"nlist": 128}},
            )
        except Exception:
            self.collection = Collection(self.collection_name)

    async def add(self, memory: Memory) -> str:
        if not memory.id:
            memory.id = str(uuid.uuid4())
        data = [
            [memory.id],
            [memory.content],
            [memory.memory_type.value],
            [int(memory.timestamp.timestamp())],
            [memory.importance],
            [memory.embedding],
            [",".join(memory.related_agents)],
            [memory.event_type],
            [memory.accessed_count],
        ]
        self.collection.insert(data)
        self.collection.flush()
        return memory.id

    async def search(self, query_embedding: list[float], top_k: int = 10,
                     expr: str | None = None) -> list[dict]:
        self.collection.load()
        search_params = {"metric_type": "COSINE", "params": {"nprobe": 16}}
        results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=expr,
            output_fields=["content", "memory_type", "timestamp", "importance",
                           "related_agents", "event_type", "accessed_count"],
        )
        memories = []
        for hit in results[0]:
            memories.append({
                "id": hit.id,
                "content": hit.entity.get("content"),
                "memory_type": hit.entity.get("memory_type"),
                "timestamp": hit.entity.get("timestamp"),
                "importance": hit.entity.get("importance"),
                "score": hit.score,
                "related_agents": hit.entity.get("related_agents", "").split(","),
                "event_type": hit.entity.get("event_type"),
                "accessed_count": hit.entity.get("accessed_count"),
            })
        return memories

    def count(self) -> int:
        return self.collection.num_entities

    def drop(self):
        from pymilvus import utility
        utility.drop_collection(self.collection_name)
```

- [ ] **Step 2: Write test_memory_store.py (unit test, mock Milvus)**

```python
from unittest.mock import patch, MagicMock
from app.models.memory import Memory, MemoryType


def test_memory_model_defaults():
    m = Memory(agent_id="aera", content="test memory")
    assert m.memory_type == MemoryType.EVENT
    assert m.importance == 5.0
    assert m.accessed_count == 0
    assert m.embedding == []


def test_memory_with_all_fields():
    m = Memory(
        id="test-123",
        agent_id="kane",
        content="凯恩在战斗中救了艾拉",
        memory_type=MemoryType.EVENT,
        importance=8.0,
        embedding=[0.1] * 1024,
        related_agents=["aera", "kane"],
        event_type="combat",
    )
    assert m.id == "test-123"
    assert len(m.embedding) == 1024
    assert "aera" in m.related_agents
```

- [ ] **Step 3: Run tests**

Run: `cd backend && python -m pytest tests/test_memory_store.py -v`
Expected: 2 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/memory/ backend/tests/test_memory_store.py
git commit -m "feat: add Milvus memory store with vector search"
```

---

### Task 7: Memory Retrieval Algorithm

**Files:**
- Create: `backend/app/memory/retrieval.py`
- Create: `backend/tests/test_retrieval.py`

- [ ] **Step 1: Write retrieval.py**

```python
import math
from datetime import datetime
from app.models.memory import Memory
from app.memory.store import MemoryStore
from app.llm.embeddings import embed_text
from app.config import get_settings


class MemoryRetriever:
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.store = MemoryStore(agent_id)
        self.settings = get_settings()

    def _compute_recency(self, timestamp: float, current_time: float) -> float:
        hours_ago = (current_time - timestamp) / 3600.0
        return math.exp(-hours_ago / 24.0)  # Decay over ~24 hours

    def _compute_score(self, memory: dict, current_time: float) -> float:
        recency = self._compute_recency(memory["timestamp"], current_time)
        importance = memory["importance"] / 10.0
        relevance = (memory["score"] + 1) / 2  # Normalize COSINE from [-1,1] to [0,1]

        return (
            self.settings.recency_weight * recency
            + self.settings.importance_weight * importance
            + self.settings.relevance_weight * relevance
        )

    async def retrieve(self, query: str, top_k: int | None = None,
                       current_time: datetime | None = None) -> list[dict]:
        if top_k is None:
            top_k = self.settings.retrieval_top_k
        if current_time is None:
            current_time = datetime.now()

        query_embedding = await embed_text(query)
        candidates = await self.store.search(query_embedding, top_k=top_k * 3)

        current_ts = current_time.timestamp()
        for mem in candidates:
            mem["final_score"] = self._compute_score(mem, current_ts)

        candidates.sort(key=lambda m: m["final_score"], reverse=True)
        return candidates[:top_k]

    async def retrieve_for_context(self, event_content: str,
                                    related_agents: list[str]) -> list[dict]:
        """Retrieve memories relevant to current event context."""
        memories = await self.retrieve(event_content, top_k=5)
        # Also retrieve memories about related agents
        for agent in related_agents:
            agent_memories = await self.retrieve(
                f"关于{agent}的事情", top_k=3
            )
            for m in agent_memories:
                if m["id"] not in [mem["id"] for mem in memories]:
                    memories.append(m)
        # Re-sort by final_score
        memories.sort(key=lambda m: m["final_score"], reverse=True)
        return memories[:self.settings.retrieval_top_k]
```

- [ ] **Step 2: Write test_retrieval.py**

```python
import math
from datetime import datetime, timedelta
from app.memory.retrieval import MemoryRetriever


def test_recency_decay():
    r = MemoryRetriever("test")
    now = datetime.now().timestamp()
    # Recent memory (1 hour ago) should have higher recency
    recent = r._compute_recency(now - 3600, now)
    old = r._compute_recency(now - 86400, now)
    assert recent > old
    assert recent > 0.9
    assert old < 0.5


def test_score_computation():
    r = MemoryRetriever("test")
    now = datetime.now().timestamp()
    memory = {
        "timestamp": now - 3600,
        "importance": 8.0,
        "score": 0.9,
    }
    score = r._compute_score(memory, now)
    assert 0 <= score <= 1
```

- [ ] **Step 3: Run tests**

Run: `cd backend && python -m pytest tests/test_retrieval.py -v`
Expected: 2 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/memory/retrieval.py backend/tests/test_retrieval.py
git commit -m "feat: add three-factor memory retrieval algorithm (recency, importance, relevance)"
```

---

### Task 8: Reflection Mechanism

**Files:**
- Create: `backend/app/memory/reflection.py`
- Create: `backend/tests/test_reflection.py`

- [ ] **Step 1: Write reflection.py**

```python
from datetime import datetime
from app.models.memory import Memory, MemoryType
from app.memory.store import MemoryStore
from app.llm.client import generate_text, generate_json
from app.llm.embeddings import embed_text
from app.config import get_settings


class ReflectionEngine:
    def __init__(self, agent_id: str, character_name: str, personality: str):
        self.agent_id = agent_id
        self.character_name = character_name
        self.personality = personality
        self.store = MemoryStore(agent_id)
        self.settings = get_settings()

    async def should_reflect(self) -> bool:
        return self.store.count() >= self.settings.memory_reflection_threshold

    async def generate_questions(self, recent_memories: list[dict]) -> list[str]:
        memory_text = "\n".join([f"- {m['content']}" for m in recent_memories[:20]])
        prompt = f"""你是{self.character_name}，性格：{self.personality}

最近发生了以下事情：
{memory_text}

基于这些经历，提出3个能帮助你深入理解这些事件意义的问题。
用JSON数组格式返回，例如：["问题1", "问题2", "问题3"]"""
        return await generate_json(prompt)

    async def reflect_on_question(self, question: str, memories: list[dict]) -> str:
        memory_text = "\n".join([f"- {m['content']}" for m in memories[:20]])
        prompt = f"""你是{self.character_name}，性格：{self.personality}

你的经历：
{memory_text}

问题：{question}

请用第一人称回答这个问题，给出深刻的洞察（2-3句话）。"""
        return await generate_text(prompt)

    async def reflect(self) -> list[str]:
        if not await self.should_reflect():
            return []

        # Get recent unreflected memories
        recent = await self.store.search([0.0] * self.settings.embedding_dim, top_k=20)
        if not recent:
            return []

        questions = await self.generate_questions(recent)
        reflection_ids = []

        for question in questions:
            answer = await self.reflect_on_question(question, recent)
            embedding = await embed_text(answer)
            memory = Memory(
                agent_id=self.agent_id,
                content=f"[反思] {answer}",
                memory_type=MemoryType.REFLECTION,
                importance=8.0,
                embedding=embedding,
                related_agents=[],
                event_type="reflection",
            )
            mem_id = await self.store.add(memory)
            reflection_ids.append(mem_id)

        return reflection_ids
```

- [ ] **Step 2: Write test_reflection.py**

```python
from unittest.mock import patch, AsyncMock
from app.memory.reflection import ReflectionEngine


def test_reflection_engine_init():
    engine = ReflectionEngine("aera", "艾拉", "冷静、有责任感")
    assert engine.agent_id == "aera"
    assert engine.character_name == "艾拉"


@patch("app.memory.reflection.get_settings")
def test_should_reflect_threshold(mock_settings):
    mock_settings.return_value.memory_reflection_threshold = 50
    engine = ReflectionEngine("test", "Test", "test")
    # Without a real Milvus connection, we test the logic
    assert engine.settings.memory_reflection_threshold == 50
```

- [ ] **Step 3: Run tests**

Run: `cd backend && python -m pytest tests/test_reflection.py -v`
Expected: 2 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/memory/reflection.py backend/tests/test_reflection.py
git commit -m "feat: add memory reflection mechanism"
```

---

## Phase 3: Social Network

### Task 9: Relationship Service

**Files:**
- Create: `backend/app/social/__init__.py`
- Create: `backend/app/social/relationship.py`
- Create: `backend/tests/test_relationship.py`

- [ ] **Step 1: Write relationship.py**

```python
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
```

- [ ] **Step 2: Write test_relationship.py**

```python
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
```

- [ ] **Step 3: Run tests**

Run: `cd backend && python -m pytest tests/test_relationship.py -v`
Expected: 5 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/social/ backend/tests/test_relationship.py
git commit -m "feat: add relationship service with allies/enemies detection and social clusters"
```

---

### Task 10: Social Graph API

**Files:**
- Create: `backend/app/social/graph.py`
- Create: `backend/tests/test_social_graph.py`

- [ ] **Step 1: Write graph.py**

```python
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
                edge_id = f"{agent_id}->{target}"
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
```

- [ ] **Step 2: Write test_social_graph.py**

```python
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
```

- [ ] **Step 3: Run tests**

Run: `cd backend && python -m pytest tests/test_social_graph.py -v`
Expected: 2 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/social/graph.py backend/tests/test_social_graph.py
git commit -m "feat: add social graph visualization data provider"
```

---

## Phase 4: Agent System

### Task 11: Agent Base Class & Characters

**Files:**
- Create: `backend/app/agents/__init__.py`
- Create: `backend/app/agents/base_agent.py`
- Create: `backend/app/agents/characters/__init__.py`
- Create: `backend/app/agents/characters/aera.py`
- Create: `backend/app/agents/characters/kane.py`
- Create: `backend/app/agents/characters/lina.py`
- Create: `backend/app/agents/characters/tom.py`
- Create: `backend/app/agents/characters/sera.py`
- Create: `backend/app/agents/characters/gron.py`
- Create: `backend/app/agents/characters/vela.py`
- Create: `backend/app/agents/characters/darl.py`
- Create: `backend/tests/test_agents.py`

- [ ] **Step 1: Write base_agent.py**

```python
from app.models.character import Character
from app.models.memory import Memory, MemoryType
from app.models.event import GameEvent
from app.models.action import Action, ActionType
from app.memory.store import MemoryStore
from app.memory.retrieval import MemoryRetriever
from app.memory.reflection import ReflectionEngine
from app.social.relationship import RelationshipService
from app.llm.client import generate_text, generate_json
from app.llm.embeddings import embed_text


class BaseAgent:
    def __init__(self, character: Character, relationship_service: RelationshipService):
        self.character = character
        self.rs = relationship_service
        self.memory_store = MemoryStore(character.id)
        self.retriever = MemoryRetriever(character.id)
        self.reflection = ReflectionEngine(character.id, character.name, character.personality)

    async def perceive(self, event: GameEvent) -> str:
        context = f"[回合{event.turn}] [{event.type.value}] {event.content}"
        if event.participants:
            context += f" (涉及: {', '.join(event.participants)})"
        return context

    async def retrieve_memories(self, context: str, related_agents: list[str]) -> list[dict]:
        return await self.retriever.retrieve_for_context(context, related_agents)

    async def think(self, context: str, memories: list[dict]) -> str:
        memory_text = "\n".join([f"- {m['content']}" for m in memories[:8]])
        relationships = self.rs.get_all_for_agent(self.character.id)
        rel_text = "\n".join([f"- {other}: {score:.0f}" for other, score in relationships.items()]) or "- 暂无关系记录"
        prompt = f"""你是{self.character.name}，一个{self.character.character_class}。
性格：{self.character.personality}
背景：{self.character.backstory}
当前心情：{self.character.current_mood}

当前情境：{context}
你的记忆：
{memory_text or '暂无相关记忆'}
你对他人的关系：
{rel_text}

请用第一人称简短描述你此刻内心的想法（2-3句话）。"""
        return await generate_text(prompt)

    async def decide(self, context: str, related_agents: list[str]) -> Action:
        memories = await self.retrieve_memories(context, related_agents)
        thought = await self.think(context, memories)
        prompt = f"""你是{self.character.name}，{self.character.character_class}。
性格：{self.character.personality}
情境：{context}
你的想法：{thought}

请决定你的行动。返回JSON格式：
{{"action_type": "dialogue/move/attack/defend/trade/rest/explore/observe", "content": "你的行动描述", "target": "目标角色id或null"}}"""
        result = await generate_json(prompt)
        return Action(agent_id=self.character.id, action_type=ActionType(result.get("action_type", "observe")), content=result.get("content", "静静观察"), target=result.get("target"))

    async def remember_event(self, event: GameEvent):
        importance = await self._assess_importance(event)
        embedding = await embed_text(event.content)
        memory = Memory(agent_id=self.character.id, content=event.content, memory_type=MemoryType.EVENT, importance=importance, embedding=embedding, related_agents=event.participants, event_type=event.type.value)
        await self.memory_store.add(memory)

    async def _assess_importance(self, event: GameEvent) -> float:
        try:
            result = await generate_text(f"Rate importance 1-10 for {self.character.name}: {event.content}. Return only number.")
            return max(1.0, min(10.0, float(result.strip())))
        except (ValueError, TypeError):
            return 5.0

    async def maybe_reflect(self) -> list[str]:
        return await self.reflection.reflect()
```

- [ ] **Step 2: Write all 8 character files**

aera.py:
```python
from app.models.character import Character, CharacterStats
AERA = Character(id="aera", name="艾拉", name_en="Aera", character_class="游侠/队长", personality="冷静、有责任感、偶尔独断。习惯做决策，但有时过于自信。", backstory="曾是王国卫队的队长，因一次任务失败而离开军队。", traits=["leader", "calm", "responsible"], social_role="领导者", stats=CharacterStats(hp=100, strength=14, agility=16, charisma=15), goals=["带领小队完成冒险"], system_prompt="你是艾拉，冒险小队的队长。冷静负责。")
```

kane.py:
```python
from app.models.character import Character, CharacterStats
KANE = Character(id="kane", name="凯恩", name_en="Kane", character_class="战士", personality="暴躁、忠诚、直来直去。说话直接不拐弯。", backstory="出身贫民窟，靠拳头打拼出来。", traits=["hot_tempered", "loyal"], social_role="副手/挑战者", stats=CharacterStats(hp=120, strength=18, agility=12), goals=["证明自己的实力"], system_prompt="你是凯恩，暴躁但忠诚的战士。")
```

lina.py:
```python
from app.models.character import Character, CharacterStats
LINA = Character(id="lina", name="莉娜", name_en="Lina", character_class="法师", personality="聪明、傲慢、有秘密。", backstory="出身魔法世家，隐藏着黑暗秘密。", traits=["intelligent", "arrogant"], social_role="知识权威", stats=CharacterStats(hp=70, mp=120, intelligence=20), goals=["研究魔法奥秘"], system_prompt="你是莉娜，聪明傲慢的法师。")
```

tom.py:
```python
from app.models.character import Character, CharacterStats
TOM = Character(id="tom", name="汤姆", name_en="Tom", character_class="盗贼", personality="幽默、机灵、不可完全信任。", backstory="街头长大，靠偷窃和骗术生存。", traits=["humorous", "cunning"], social_role="气氛调节者", stats=CharacterStats(hp=80, agility=18, charisma=16), goals=["找到传说宝物"], system_prompt="你是汤姆，幽默机灵的盗贼。")
```

sera.py:
```python
from app.models.character import Character, CharacterStats
SERA = Character(id="sera", name="塞拉", name_en="Sera", character_class="牧师/治疗者", personality="善良、优柔寡断、讨好型人格。", backstory="从小在教堂长大，被教导要善待所有人。", traits=["kind", "indecisive"], social_role="调解者", stats=CharacterStats(hp=85, mp=100, charisma=18), goals=["维护团队和谐"], system_prompt="你是塞拉，善良但优柔寡断的牧师。")
```

gron.py:
```python
from app.models.character import Character, CharacterStats
GRON = Character(id="gron", name="格隆", name_en="Gron", character_class="野蛮人", personality="单纯、暴躁、重视荣誉。", backstory="来自北方部落，为了证明勇武而冒险。", traits=["simple", "hot_tempered"], social_role="武力担当", stats=CharacterStats(hp=140, strength=20, intelligence=6), goals=["证明自己的勇武"], system_prompt="你是格隆，单纯暴躁的野蛮人。")
```

vela.py:
```python
from app.models.character import Character, CharacterStats
VELA = Character(id="vela", name="薇拉", name_en="Vela", character_class="吟游诗人", personality="浪漫、八卦、观察力强。", backstory="流浪诗人，加入小队收集冒险素材。", traits=["romantic", "gossip"], social_role="信息掮客", stats=CharacterStats(hp=75, mp=80, charisma=20), goals=["收集精彩故事"], system_prompt="你是薇拉，浪漫八卦的吟游诗人。")
```

darl.py:
```python
from app.models.character import Character, CharacterStats
DARL = Character(id="darl", name="达尔", name_en="Darl", character_class="圣骑士", personality="正直、固执、道德洁癖。", backstory="圣殿骑士团成员，因道德抉择离开骑士团。", traits=["righteous", "stubborn"], social_role="道德标杆", stats=CharacterStats(hp=110, strength=16, charisma=14), goals=["维护正义"], system_prompt="你是达尔，正直固执的圣骑士。")
```

- [ ] **Step 3: Write test_agents.py**

```python
from app.agents.characters.aera import AERA
from app.agents.characters.kane import KANE
from app.agents.characters.lina import LINA
from app.agents.characters.tom import TOM
from app.agents.characters.sera import SERA
from app.agents.characters.gron import GRON
from app.agents.characters.vela import VELA
from app.agents.characters.darl import DARL
from app.agents.base_agent import BaseAgent
from app.social.relationship import RelationshipService

ALL_CHARACTERS = [AERA, KANE, LINA, TOM, SERA, GRON, VELA, DARL]

def test_all_characters_created():
    assert len(ALL_CHARACTERS) == 8
    assert len(set(c.id for c in ALL_CHARACTERS)) == 8

def test_character_fields():
    for char in ALL_CHARACTERS:
        assert char.id and char.name and char.character_class and char.personality

def test_agent_initialization():
    rs = RelationshipService()
    agent = BaseAgent(AERA, rs)
    assert agent.character.id == "aera"
```

- [ ] **Step 4: Run tests**: `cd backend && python -m pytest tests/test_agents.py -v` → 3 PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/agents/ backend/tests/test_agents.py
git commit -m "feat: add 8 character definitions and base agent class"
```

---

### Task 12: LangGraph Decision Graph

**Files:**
- Create: `backend/app/agents/graph.py`
- Create: `backend/tests/test_graph.py`

- [ ] **Step 1: Write graph.py**

```python
from typing import TypedDict
from langgraph.graph import StateGraph, END
from app.models.action import Action
from app.models.event import GameEvent
from app.agents.base_agent import BaseAgent


class AgentState(TypedDict):
    agent: BaseAgent
    event: GameEvent
    context: str
    memories: list[dict]
    thought: str
    action: Action
    reflection_ids: list[str]


async def perceive_node(state: AgentState) -> dict:
    return {"context": await state["agent"].perceive(state["event"])}

async def retrieve_node(state: AgentState) -> dict:
    return {"memories": await state["agent"].retrieve_memories(state["context"], state["event"].participants)}

async def think_node(state: AgentState) -> dict:
    return {"thought": await state["agent"].think(state["context"], state["memories"])}

async def decide_node(state: AgentState) -> dict:
    return {"action": await state["agent"].decide(state["context"], state["event"].participants)}

async def reflect_node(state: AgentState) -> dict:
    return {"reflection_ids": await state["agent"].maybe_reflect()}


def build_agent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("perceive", perceive_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("think", think_node)
    graph.add_node("decide", decide_node)
    graph.add_node("reflect", reflect_node)
    graph.set_entry_point("perceive")
    graph.add_edge("perceive", "retrieve")
    graph.add_edge("retrieve", "think")
    graph.add_edge("think", "decide")
    graph.add_edge("decide", "reflect")
    graph.add_edge("reflect", END)
    return graph.compile()


agent_graph = build_agent_graph()


async def run_agent_decision(agent: BaseAgent, event: GameEvent) -> Action:
    state = {"agent": agent, "event": event, "context": "", "memories": [], "thought": "", "action": None, "reflection_ids": []}
    result = await agent_graph.ainvoke(state)
    return result["action"]
```

- [ ] **Step 2: Write test_graph.py**

```python
from app.agents.graph import build_agent_graph
from app.agents.characters.aera import AERA
from app.agents.base_agent import BaseAgent
from app.social.relationship import RelationshipService

def test_graph_structure():
    graph = build_agent_graph()
    assert graph is not None

def test_agent_initialization():
    rs = RelationshipService()
    agent = BaseAgent(AERA, rs)
    assert agent.character.id == "aera"
```

- [ ] **Step 3: Run tests**: `cd backend && python -m pytest tests/test_graph.py -v` → 2 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/agents/graph.py backend/tests/test_graph.py
git commit -m "feat: add LangGraph decision graph for agent reasoning"
```

---

## Phase 5: Player System

### Task 13: Player Controller

**Files:**
- Create: `backend/app/player/__init__.py`
- Create: `backend/app/player/controller.py`
- Create: `backend/app/player/prompts.py`
- Create: `backend/tests/test_player.py`

- [ ] **Step 1: Write controller.py**

```python
import asyncio
from app.models.action import Action
from app.agents.base_agent import BaseAgent


class PlayerController:
    def __init__(self):
        self._pending_action = None
        self._player_agent = None

    def set_player_agent(self, agent: BaseAgent):
        self._player_agent = agent

    @property
    def player_agent(self):
        return self._player_agent

    async def request_input(self) -> Action:
        self._pending_action = asyncio.get_event_loop().create_future()
        return await self._pending_action

    def submit_action(self, action: Action):
        if self._pending_action and not self._pending_action.done():
            self._pending_action.set_result(action)

    def is_waiting(self) -> bool:
        return self._pending_action is not None and not self._pending_action.done()
```

- [ ] **Step 2: Write prompts.py**

```python
from app.agents.base_agent import BaseAgent
from app.llm.client import generate_text, generate_json


async def generate_inner_monologue(agent: BaseAgent, context: str, memories: list[dict], relationships: dict) -> str:
    memory_text = "\n".join([f"- {m['content']}" for m in memories[:5]])
    rel_text = "\n".join([f"- {other}: {score:.0f}" for other, score in relationships.items()]) or "- 暂无"
    prompt = f"""你是{agent.character.name}，{agent.character.character_class}。
性格：{agent.character.personality}
情境：{context}
记忆：{memory_text or '暂无'}
关系：{rel_text}
请用第一人称描述你此刻内心的想法（2-3句话）。"""
    return await generate_text(prompt)


async def generate_preset_choices(agent: BaseAgent, context: str, num_choices: int = 4) -> list[str]:
    prompt = f"""你是{agent.character.name}，{agent.character.character_class}。
性格：{agent.character.personality}
情境：{context}
生成{num_choices}个回复选项，JSON数组格式。"""
    result = await generate_json(prompt)
    return result if isinstance(result, list) else ["好的", "我不同意", "让我想想", "这太危险了"]
```

- [ ] **Step 3: Write test_player.py**

```python
import asyncio
import pytest
from app.player.controller import PlayerController
from app.models.action import Action, ActionType

@pytest.mark.asyncio
async def test_player_controller_submit():
    controller = PlayerController()
    action = Action(agent_id="aera", action_type=ActionType.DIALOGUE, content="我们出发吧")
    async def submit_later():
        await asyncio.sleep(0.1)
        controller.submit_action(action)
    task = asyncio.create_task(submit_later())
    result = await controller.request_input()
    assert result.content == "我们出发吧"
    await task

def test_player_controller_not_waiting():
    controller = PlayerController()
    assert controller.is_waiting() is False
```

- [ ] **Step 4: Run tests**: `cd backend && python -m pytest tests/test_player.py -v` → 2 PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/player/ backend/tests/test_player.py
git commit -m "feat: add player controller with async input and preset choices"
```

---

## Phase 6: Simulation Engine

### Task 14: World Event Generator

**Files:**
- Create: `backend/app/simulation/world.py`
- Create: `backend/tests/test_world.py`

- [ ] **Step 1: Write world.py**

```python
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
```

- [ ] **Step 2: Write test_world.py**

```python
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
```

- [ ] **Step 3: Run tests**: `cd backend && python -m pytest tests/test_world.py -v` → 3 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/simulation/world.py backend/tests/test_world.py
git commit -m "feat: add world event generator with encounters and rest cycles"
```

---

### Task 15: Conflict Resolver

**Files:**
- Create: `backend/app/simulation/conflict.py`
- Create: `backend/tests/test_conflict.py`

- [ ] **Step 1: Write conflict.py**

```python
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
```

- [ ] **Step 2: Write test_conflict.py**

```python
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
```

- [ ] **Step 3: Run tests**: `cd backend && python -m pytest tests/test_conflict.py -v` → 3 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/simulation/conflict.py backend/tests/test_conflict.py
git commit -m "feat: add conflict resolver based on relationship scores"
```

---

### Task 16: Simulation Engine

**Files:**
- Create: `backend/app/simulation/engine.py`
- Create: `backend/tests/test_engine.py`

- [ ] **Step 1: Write engine.py**

```python
import asyncio
from enum import Enum
from app.models.event import GameEvent, EventType
from app.models.action import Action, ActionType
from app.agents.base_agent import BaseAgent
from app.agents.graph import run_agent_decision
from app.simulation.event_bus import EventBus
from app.simulation.world import WorldGenerator
from app.simulation.conflict import ConflictResolver
from app.social.relationship import RelationshipService
from app.player.controller import PlayerController


class SimulationState(str, Enum):
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"
    WAITING_PLAYER = "waiting_player"


class SimulationEngine:
    def __init__(self):
        self.event_bus = EventBus()
        self.world = WorldGenerator()
        self.rs = RelationshipService()
        self.conflict_resolver = ConflictResolver(self.rs)
        self.player_controller = PlayerController()
        self.agents: list[BaseAgent] = []
        self.state = SimulationState.STOPPED
        self.turn = 0
        self._speed = 1.0
        self._running = False

    def add_agent(self, agent: BaseAgent):
        self.agents.append(agent)

    def set_player_agent(self, agent: BaseAgent):
        self.player_controller.set_player_agent(agent)

    async def start(self):
        self.state = SimulationState.RUNNING
        self._running = True
        while self._running:
            await self.run_turn()
            await asyncio.sleep(self._speed)

    def stop(self):
        self._running = False
        self.state = SimulationState.STOPPED

    def pause(self):
        self.state = SimulationState.PAUSED

    def resume(self):
        self.state = SimulationState.RUNNING

    def set_speed(self, seconds: float):
        self._speed = max(0.1, seconds)

    async def run_turn(self) -> dict:
        self.turn += 1
        agent_ids = [a.character.id for a in self.agents]
        world_events = self.world.generate(self.turn, agent_ids)

        for event in world_events:
            await self.event_bus.emit(event)

        actions = []
        for agent in self.agents:
            if agent == self.player_controller.player_agent:
                self.state = SimulationState.WAITING_PLAYER
                action = await self.player_controller.request_input()
                self.state = SimulationState.RUNNING
            else:
                ev = world_events[0] if world_events else GameEvent(type=EventType.REST, turn=self.turn, content="平静的一天")
                action = await run_agent_decision(agent, ev)
            actions.append(action)

        resolved = self.conflict_resolver.resolve(actions)
        result_events = []
        for action in resolved:
            event = GameEvent(type=EventType.DIALOGUE if action.action_type == ActionType.DIALOGUE else EventType.MOVEMENT, turn=self.turn, participants=[action.agent_id] + ([action.target] if action.target else []), content=action.content)
            result_events.append(event)
            await self.event_bus.emit(event)
            if action.target:
                delta = {"dialogue": 2.0, "attack": -15.0, "trade": 5.0, "defend": 8.0}.get(action.action_type.value, 0.0)
                self.rs.update(action.agent_id, action.target, delta, action.content, self.turn)

        for agent in self.agents:
            for event in world_events + result_events:
                await agent.remember_event(event)

        return {"turn": self.turn, "world_events": world_events, "actions": resolved, "result_events": result_events}
```

- [ ] **Step 2: Write test_engine.py**

```python
from app.simulation.engine import SimulationEngine, SimulationState
from app.agents.base_agent import BaseAgent
from app.agents.characters.aera import AERA
from app.agents.characters.kane import KANE

def test_engine_init():
    engine = SimulationEngine()
    assert engine.state == SimulationState.STOPPED and engine.turn == 0

def test_add_agent():
    engine = SimulationEngine()
    engine.add_agent(BaseAgent(AERA, engine.rs))
    assert len(engine.agents) == 1

def test_set_player():
    engine = SimulationEngine()
    engine.add_agent(BaseAgent(AERA, engine.rs))
    engine.add_agent(BaseAgent(KANE, engine.rs))
    engine.set_player_agent(engine.agents[0])
    assert engine.player_controller.player_agent == engine.agents[0]

def test_speed():
    engine = SimulationEngine()
    engine.set_speed(2.0)
    assert engine._speed == 2.0
    engine.set_speed(0.01)
    assert engine._speed == 0.1
```

- [ ] **Step 3: Run tests**: `cd backend && python -m pytest tests/test_engine.py -v` → 4 PASS

- [ ] **Step 4: Commit**

```bash
git add backend/app/simulation/engine.py backend/tests/test_engine.py
git commit -m "feat: add simulation engine with turn loop and player integration"
```

---

## Phase 7: API Layer & Frontend

### Task 17: REST API Endpoints

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/simulation.py`
- Create: `backend/app/api/agents.py`
- Create: `backend/app/api/social.py`
- Create: `backend/app/api/player.py`
- Create: `backend/app/api/websocket.py`
- Modify: `backend/app/main.py`

- [ ] **Step 1: Write simulation.py**

```python
from fastapi import APIRouter
router = APIRouter(prefix="/api/simulation", tags=["simulation"])
_engine = None
def set_engine(e): global _engine; _engine = e

@router.post("/start")
async def start():
    import asyncio; asyncio.create_task(_engine.start())
    return {"status": "started"}

@router.post("/pause")
async def pause(): _engine.pause(); return {"status": "paused"}

@router.post("/resume")
async def resume(): _engine.resume(); return {"status": "resumed"}

@router.post("/stop")
async def stop(): _engine.stop(); return {"status": "stopped"}

@router.get("/status")
async def status():
    return {"state": _engine.state.value, "turn": _engine.turn, "agent_count": len(_engine.agents), "speed": _engine._speed}

@router.post("/speed")
async def speed(seconds: float):
    _engine.set_speed(seconds); return {"speed": _engine._speed}
```

- [ ] **Step 2: Write agents.py**

```python
from fastapi import APIRouter
router = APIRouter(prefix="/api/agents", tags=["agents"])
_engine = None
def set_engine(e): global _engine; _engine = e

@router.get("/")
async def list_agents():
    return [{"id": a.character.id, "name": a.character.name, "class": a.character.character_class, "mood": a.character.current_mood} for a in _engine.agents]

@router.get("/{agent_id}")
async def get_agent(agent_id: str):
    for a in _engine.agents:
        if a.character.id == agent_id:
            return {"id": a.character.id, "name": a.character.name, "personality": a.character.personality, "backstory": a.character.backstory, "stats": a.character.stats.model_dump()}
    return {"error": "not found"}
```

- [ ] **Step 3: Write social.py**

```python
from fastapi import APIRouter
from app.social.graph import SocialGraph
router = APIRouter(prefix="/api/social", tags=["social"])
_engine = None
def set_engine(e): global _engine; _engine = e

@router.get("/graph")
async def get_graph():
    return SocialGraph(_engine.rs).get_full_graph([a.character.id for a in _engine.agents])

@router.get("/relationship/{a}/{b}")
async def get_rel(a: str, b: str):
    return {"from": a, "to": b, "score": _engine.rs.get_score(a, b)}
```

- [ ] **Step 4: Write player.py**

```python
from fastapi import APIRouter
from app.models.action import Action
router = APIRouter(prefix="/api/player", tags=["player"])
_engine = None
def set_engine(e): global _engine; _engine = e

@router.post("/action")
async def submit(action: Action):
    _engine.player_controller.submit_action(action)
    return {"status": "submitted"}

@router.get("/waiting")
async def waiting():
    return {"waiting": _engine.player_controller.is_waiting()}
```

- [ ] **Step 5: Write websocket.py**

```python
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.models.action import Action, ActionType
router = APIRouter()
_engine = None
_connections = []
def set_engine(e): global _engine; _engine = e

@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    _connections.append(websocket)
    try:
        while True:
            msg = json.loads(await websocket.receive_text())
            if msg.get("type") == "player_action":
                a = msg["action"]
                _engine.player_controller.submit_action(Action(agent_id=_engine.player_controller.player_agent.character.id, action_type=ActionType(a["type"]), content=a["content"], target=a.get("target")))
    except WebSocketDisconnect:
        _connections.remove(websocket)
```

- [ ] **Step 6: Update main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.api.simulation import router as sim_router
from app.api.agents import router as agents_router
from app.api.social import router as social_router
from app.api.player import router as player_router
from app.api.websocket import router as ws_router

settings = get_settings()
app = FastAPI(title=settings.app_name, debug=settings.debug)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(sim_router)
app.include_router(agents_router)
app.include_router(social_router)
app.include_router(player_router)
app.include_router(ws_router)

@app.get("/health")
async def health(): return {"status": "ok"}
```

- [ ] **Step 7: Commit**

```bash
git add backend/app/api/ backend/app/main.py
git commit -m "feat: add REST API endpoints and WebSocket for simulation control"
```

---

### Task 18: Vue3 Frontend

**Files:**
- Create: `frontend/` (Vite scaffold)
- Create: `frontend/src/views/CharacterSelect.vue`
- Create: `frontend/src/views/GameView.vue`
- Create: `frontend/src/stores/simulation.ts`
- Create: `frontend/src/composables/useWebSocket.ts`
- Create: `frontend/src/router/index.ts`

- [ ] **Step 1: Scaffold Vue3 project**

```bash
cd frontend && npm create vite@latest . -- --template vue-ts && npm install && npm install element-plus pinia vue-router@4 d3 @types/d3
```

- [ ] **Step 2: Write CharacterSelect.vue**

```vue
<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const chars = [
  {id:'aera',name:'艾拉',cls:'游侠/队长',desc:'冷静负责的领导者',icon:'🏹'},
  {id:'kane',name:'凯恩',cls:'战士',desc:'暴躁忠诚的副手',icon:'⚔️'},
  {id:'lina',name:'莉娜',cls:'法师',desc:'聪明傲慢的知识权威',icon:'📖'},
  {id:'tom',name:'汤姆',cls:'盗贼',desc:'幽默机灵的信任变量',icon:'🗡️'},
  {id:'sera',name:'塞拉',cls:'牧师',desc:'善良优柔的调解者',icon:'✨'},
  {id:'gron',name:'格隆',cls:'野蛮人',desc:'单纯暴躁的武力担当',icon:'🪓'},
  {id:'vela',name:'薇拉',cls:'吟游诗人',desc:'浪漫八卦的信息中枢',icon:'🎵'},
  {id:'darl',name:'达尔',cls:'圣骑士',desc:'正直固执的道德标杆',icon:'🛡️'},
]
async function select(id: string) {
  await fetch('http://localhost:8000/api/simulation/start', {method:'POST'})
  router.push({name:'game',params:{characterId:id}})
}
</script>
<template>
  <div class="select-container">
    <h1>桌游小镇 - 选择你的角色</h1>
    <div class="character-grid">
      <div v-for="c in chars" :key="c.id" class="character-card" @click="select(c.id)">
        <span class="icon">{{c.icon}}</span>
        <h3>{{c.name}}</h3>
        <p class="cls">{{c.cls}}</p>
        <p class="desc">{{c.desc}}</p>
      </div>
    </div>
  </div>
</template>
<style scoped>
.select-container{max-width:900px;margin:0 auto;padding:40px 20px;text-align:center}
.character-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin-top:30px}
.character-card{border:2px solid #333;border-radius:12px;padding:20px;cursor:pointer;transition:all .2s}
.character-card:hover{border-color:#409eff;transform:translateY(-4px)}
.icon{font-size:48px}
</style>
```

- [ ] **Step 3: Write useWebSocket.ts**

```typescript
import { ref, onMounted, onUnmounted } from 'vue'
export function useWebSocket(url: string) {
  const ws = ref<WebSocket|null>(null)
  const messages = ref<any[]>([])
  const connected = ref(false)
  function connect() {
    ws.value = new WebSocket(url)
    ws.value.onopen = () => { connected.value = true }
    ws.value.onmessage = (e) => { messages.value.push(JSON.parse(e.data)); if(messages.value.length>500) messages.value.shift() }
    ws.value.onclose = () => { connected.value = false; setTimeout(connect, 3000) }
  }
  function send(data: any) { if(ws.value?.readyState===WebSocket.OPEN) ws.value.send(JSON.stringify(data)) }
  onMounted(connect)
  onUnmounted(() => ws.value?.close())
  return { messages, connected, send }
}
```

- [ ] **Step 4: Write simulation.ts store**

```typescript
import { defineStore } from 'pinia'
import { ref } from 'vue'
export const useSimulationStore = defineStore('simulation', () => {
  const turn = ref(0)
  const state = ref('stopped')
  const agents = ref<any[]>([])
  async function fetchStatus() { const r = await fetch('http://localhost:8000/api/simulation/status'); const d = await r.json(); turn.value=d.turn; state.value=d.state }
  async function fetchAgents() { const r = await fetch('http://localhost:8000/api/agents'); agents.value = await r.json() }
  return { turn, state, agents, fetchStatus, fetchAgents }
})
```

- [ ] **Step 5: Write GameView.vue**

```vue
<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useSimulationStore } from '../stores/simulation'
import { useWebSocket } from '../composables/useWebSocket'
const route = useRoute()
const store = useSimulationStore()
const { messages, connected, send } = useWebSocket('ws://localhost:8000/ws')
const playerInput = ref('')
const characterId = route.params.characterId as string
onMounted(async () => { await store.fetchAgents(); await store.fetchStatus() })
function sendAction() { if(!playerInput.value.trim()) return; send({type:'player_action',action:{type:'dialogue',content:playerInput.value}}); playerInput.value='' }
</script>
<template>
  <div class="game-container">
    <header><h1>桌游小镇 - 扮演: {{characterId}}</h1><span :class="['status',connected?'online':'offline']">{{connected?'已连接':'断开'}}</span><span>回合: {{store.turn}}</span></header>
    <div class="main-area">
      <aside class="agent-panel"><div v-for="a in store.agents" :key="a.id" class="agent-card"><strong>{{a.name}}</strong><span class="agent-class">{{a.class}}</span></div></aside>
      <section class="event-stream"><div v-for="(m,i) in messages" :key="i" class="event-item">{{m}}</div></section>
    </div>
    <footer class="input-area"><input v-model="playerInput" @keyup.enter="sendAction" placeholder="输入你的回复..."/><button @click="sendAction">发送</button></footer>
  </div>
</template>
<style scoped>
.game-container{display:flex;flex-direction:column;height:100vh}
header{padding:10px 20px;background:#1a1a2e;color:white;display:flex;gap:20px;align-items:center}
.status{padding:2px 8px;border-radius:4px;font-size:12px}
.online{background:#4caf50}.offline{background:#f44336}
.main-area{display:flex;flex:1;overflow:hidden}
.agent-panel{width:200px;padding:10px;background:#f5f5f5;overflow-y:auto}
.agent-card{padding:8px;margin-bottom:8px;background:white;border-radius:6px}
.agent-class{display:block;font-size:12px;color:#666}
.event-stream{flex:1;padding:20px;overflow-y:auto}
.event-item{padding:8px 0;border-bottom:1px solid #eee}
.input-area{padding:10px 20px;background:#f0f0f0;display:flex;gap:10px}
.input-area input{flex:1;padding:8px 12px;border:1px solid #ccc;border-radius:4px}
.input-area button{padding:8px 20px;background:#409eff;color:white;border:none;border-radius:4px;cursor:pointer}
</style>
```

- [ ] **Step 6: Write router/index.ts**

```typescript
import { createRouter, createWebHistory } from 'vue-router'
import CharacterSelect from '../views/CharacterSelect.vue'
import GameView from '../views/GameView.vue'
export default createRouter({ history: createWebHistory(), routes: [
  { path: '/', name: 'select', component: CharacterSelect },
  { path: '/game/:characterId', name: 'game', component: GameView },
]})
```

- [ ] **Step 7: Update main.ts and App.vue**

main.ts:
```typescript
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import './style.css'
createApp(App).use(createPinia()).use(router).mount('#app')
```

App.vue:
```vue
<script setup lang="ts"></script>
<template><router-view /></template>
```

- [ ] **Step 8: Commit**

```bash
git add frontend/
git commit -m "feat: add Vue3 frontend with character select, game view, and WebSocket"
```

---

### Task 19: Docker Compose

**Files:**
- Create: `docker-compose.yml`
- Create: `backend/Dockerfile`
- Create: `frontend/Dockerfile`

- [ ] **Step 1: Write docker-compose.yml**

```yaml
version: '3.8'
services:
  milvus-standalone:
    image: milvusdb/milvus:v2.4-latest
    ports: ["19530:19530"]
    environment: {ETCD_USE_EMBED: "true", COMMON_STORAGETYPE: local}
    volumes: [milvus_data:/var/lib/milvus]
    command: ["milvus", "run", "standalone"]
  backend:
    build: ./backend
    ports: ["8000:8000"]
    depends_on: [milvus-standalone]
    environment:
      MILVUS_HOST: milvus-standalone
      LLM_API_KEY: ${LLM_API_KEY}
      LLM_BASE_URL: ${LLM_BASE_URL:-https://dashscope.aliyuncs.com/compatible-mode/v1}
      LLM_MODEL: ${LLM_MODEL:-qwen-plus}
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    depends_on: [backend]
volumes:
  milvus_data:
```

- [ ] **Step 2: Write backend/Dockerfile**

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 3: Write frontend/Dockerfile**

```dockerfile
FROM node:20-alpine
WORKDIR /app
COPY package*.json .
RUN npm install
COPY . .
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
```

- [ ] **Step 4: Commit**

```bash
git add docker-compose.yml backend/Dockerfile frontend/Dockerfile
git commit -m "feat: add Docker Compose for Milvus, backend, and frontend"
```

---

## Phase Summary

| Phase | Tasks | Description |
|-------|-------|-------------|
| 1 | 1-5 | Backend scaffolding, models, LLM client, database, event bus |
| 2 | 6-8 | Milvus memory store, retrieval algorithm, reflection mechanism |
| 3 | 9-10 | Relationship service, social graph API |
| 4 | 11-12 | 8 character definitions, LangGraph decision graph |
| 5 | 13 | Player controller, preset choices, inner monologue |
| 6 | 14-16 | World generator, conflict resolver, simulation engine |
| 7 | 17-19 | REST API, Vue3 frontend, Docker Compose |
