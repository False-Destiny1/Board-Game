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
