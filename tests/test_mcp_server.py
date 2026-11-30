"""End-to-end tests against the real MCP server over stdio. No API key needed."""
import sys
from types import SimpleNamespace

import pytest

from core.tools import ToolManager
from mcp_client import MCPClient

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with MCPClient(command=sys.executable, args=["mcp_server.py"]) as c:
        yield c


async def test_lists_documents_as_json(client):
    ids = await client.read_resource("docs://documents")
    assert "report.pdf" in ids


async def test_reads_one_document(client):
    text = await client.read_resource("docs://documents/report.pdf")
    assert "condenser tower" in text


async def test_prompts_include_format_and_summarize(client):
    names = {p.name for p in await client.list_prompts()}
    assert {"format", "summarize"} <= names
    messages = await client.get_prompt("summarize", {"doc_id": "plan.md"})
    assert "plan.md" in messages[0].content.text


def _tool_use(name, tool_input):
    block = SimpleNamespace(type="tool_use", id="toolu_1", name=name, input=tool_input)
    return SimpleNamespace(content=[block])


async def test_tool_call_success(client):
    [result] = await ToolManager.execute_tool_requests({"docs": client}, _tool_use("read_doc_tool", {"doc_id": "spec.txt"}))
    assert result["is_error"] is False
    assert "technical requirements" in result["content"]


async def test_tool_error_is_reported_as_error(client):
    [result] = await ToolManager.execute_tool_requests({"docs": client}, _tool_use("read_doc_tool", {"doc_id": "missing.md"}))
    assert result["is_error"] is True


async def test_unknown_tool_is_reported_as_error(client):
    [result] = await ToolManager.execute_tool_requests({"docs": client}, _tool_use("no_such_tool", {}))
    assert result["is_error"] is True
