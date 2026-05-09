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
