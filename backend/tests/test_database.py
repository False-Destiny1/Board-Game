import pytest
from app.database import Base, engine
from app.models.db_models import RelationshipDB, AgentStateDB


@pytest.mark.asyncio
async def test_db_tables_exist():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    assert "relationships" in Base.metadata.tables
    assert "agent_states" in Base.metadata.tables
