from unittest.mock import AsyncMock

import pytest

from mcp_mysql_ops import mcp_main as server


@pytest.mark.parametrize("kwargs,scope", [({}, "GLOBAL"), ({"scope": "session"}, "SESSION")])
async def test_status_scope(monkeypatch, kwargs, scope):
    query = AsyncMock(return_value=[{"Variable_name": "Questions", "Value": "12"}])
    monkeypatch.setattr(server, "execute_query", query)
    tool = getattr(server.get_server_status, "fn", server.get_server_status)
    assert "12" in await tool(search_term="Questions", **kwargs)
    query.assert_awaited_once_with(
        f"SHOW {scope} STATUS LIKE %s", ["%Questions%"], database=None
    )
