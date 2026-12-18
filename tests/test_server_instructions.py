"""Check that server instructions replace the old MCP prompt template."""

from fastmcp import Client

from mcp_mysql_ops.mcp_main import SERVER_INSTRUCTIONS, mcp

# Claude Code truncates server instructions after this many characters.
CLAUDE_CODE_INSTRUCTIONS_LIMIT = 4096


def test_instructions_are_present_and_short():
    assert SERVER_INSTRUCTIONS.strip()
    assert len(SERVER_INSTRUCTIONS) <= CLAUDE_CODE_INSTRUCTIONS_LIMIT


async def test_client_receives_instructions_and_no_prompts():
    async with Client(mcp) as client:
        assert client.initialize_result.instructions == SERVER_INSTRUCTIONS
        assert await client.list_prompts() == []


async def test_documented_inventory_matches_registration():
    import re
    from pathlib import Path

    async with Client(mcp) as client:
        names = {tool.name for tool in await client.list_tools()}
    for filename in ("README.md", "README.ko.md"):
        readme = (Path(__file__).parents[1] / filename).read_text(encoding="utf-8")
        inventory = {
            name
            for line in readme.splitlines()
            if line.startswith("| `get_")
            for name in re.findall(r"`(get_\w+)`", line)
        }
        assert inventory == names, filename
