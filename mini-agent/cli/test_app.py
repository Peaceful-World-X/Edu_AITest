from pathlib import Path

import app
import pytest

from minimal_agent import SessionManager


@pytest.mark.asyncio
async def test_pick_session_creates_session_when_store_is_empty(
    tmp_path: Path,
) -> None:
    agent = app._build_agent(tmp_path)
    agent.session_manager = SessionManager(base_dir=tmp_path / "sessions")

    session = await app._pick_session(agent)

    assert session is not None
    assert session.workspace_root == str(tmp_path)
    assert len(agent.session_manager.list_sessions()) == 1
