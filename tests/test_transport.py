"""Check the transport options main() passes to mcp.run()."""

import pytest

from mcp_mysql_ops import mcp_main


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (
            ["--type", "streamable-http", "--host", "127.0.0.1", "--port", "8123"],
            {
                "transport": "streamable-http",
                "host": "127.0.0.1",
                "port": 8123,
                "stateless_http": True,
            },
        ),
        (["--type", "stdio"], {"transport": "stdio"}),
    ],
)
def test_main_passes_transport_options(monkeypatch, argv, expected):
    calls = []
    monkeypatch.setattr(mcp_main.mcp, "run", lambda **kwargs: calls.append(kwargs))
    monkeypatch.setattr(mcp_main.mcp, "auth", None)
    monkeypatch.setenv("REMOTE_AUTH_ENABLE", "false")

    mcp_main.main(argv)

    assert calls == [expected]
