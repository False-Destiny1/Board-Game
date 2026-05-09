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

    # Vector store: "chroma" | "milvus" | "memory"
    vector_store_backend: str = "chroma"
    chroma_persist_dir: str = "./chroma_data"

    # Milvus
    milvus_host: str = "localhost"
    milvus_port: int = 19530
    use_in_memory_store: bool = False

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
