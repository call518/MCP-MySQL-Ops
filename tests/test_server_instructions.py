"""Check server instructions and the documented MCP tool inventory."""

import re
from pathlib import Path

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


async def test_usage_guides_cover_registered_tools():
    """Require one example and the registered parameter names in both guides."""
    async with Client(mcp) as client:
        tools = {tool.name: tool.inputSchema for tool in await client.list_tools()}
    for filename in ("usage-guide.md", "usage-guide.ko.md"):
        guide = (Path(__file__).parents[1] / "docs" / filename).read_text("utf-8")
        entries = re.findall(
            r"^#### `(get_\w+)`[^\n]*\n(.*?)(?=^#{1,4} |\Z)", guide, re.M | re.S
        )
        assert len(entries) == len(dict(entries)), f"Duplicate tool in {filename}"
        assert set(dict(entries)) == set(tools), filename
        for name, body in entries:
            context = f"{filename} / {name}"
            inputs = re.search(r"^\*\*(?:Inputs|입력)\*\* (.+)$", body, re.M)
            assert inputs, context
            schema = tools[name]
            expected = set()
            for key, spec in schema["properties"].items():
                value = spec.get("default")
                if value is not None:
                    key += f"={str(value).lower() if isinstance(value, bool) else value}"
                expected.add(key)
            assert set(re.findall(r"`([^`]+)`", inputs[1])) == expected, context
            required = re.findall(r"`(\w+)` \((?:required|필수)\)", inputs[1])
            assert set(required) == set(schema.get("required", [])), context
            prompt = re.search(r"^> (.+)$", body, re.M)
            assert prompt and name in prompt[1] and len(prompt[1]) > len(name) + 10, context
