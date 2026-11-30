# MCP document chat

A command-line chat with Claude that uses a **Model Context Protocol (MCP)** server for documents. The server exposes three kinds of MCP capability:

- **Tools** the model can call: `read_doc_tool`, `edit_doc`
- **Resources** the client reads directly: `docs://documents` lists IDs, `docs://documents/{id}` returns one document
- **Prompts** the user runs as slash commands: `/format <doc>`, `/summarize <doc>`

The chat loop sends tool definitions from every connected MCP server to Claude, runs the requested tool calls, and returns the results until Claude produces a final answer.

> **Origin:** this started as the starter project from Anthropic's MCP course. The course provides the CLI and chat scaffolding (`main.py`, `core/`). I implemented the MCP server's tools, resources and prompts, and the client's resource reading. I then fixed a few bugs and added end-to-end tests (listed below).

## Run it

```bash
cp .env.example .env        # set ANTHROPIC_API_KEY and CLAUDE_MODEL
uv sync
uv run main.py              # or: python main.py, after installing the dependencies
```

Extra MCP servers can be attached as arguments, and their tools become available to the model too:

```bash
uv run main.py path/to/another_server.py
```

### In the chat

```
> what does @report.pdf say about the tower?   # @ inlines a document (Tab completes IDs)
> /summarize plan.md                           # runs an MCP prompt
> /format deposition.md
```

## Tests

End-to-end tests start the real server over stdio and check resources, prompts, tool calls and error reporting. They need no API key:

```bash
uv run --group dev pytest
```

## What I changed beyond the course

- **Added the `/summarize` prompt.** It was advertised but missing.
- **Fixed tool error handling.** A tool call that raised an exception crashed the loop (`tool_output` was unbound), and errors were reported to the model as `success`.
- **Fixed slash commands.** `/command` with no argument crashed, and a command that only printed a usage message still triggered a model call.
- **Made `edit_doc` report its result.** It now fails clearly when the text isn't found, and returns the updated document.
- **Added `.env.example`** with the required `CLAUDE_MODEL` setting, plus the end-to-end tests.

## Layout

```
mcp_server.py   MCP server: document tools, resources, prompts (FastMCP, stdio)
mcp_client.py   MCP client wrapper: tools, prompts, resources
core/chat.py    agent loop: Claude ↔ MCP tools
core/tools.py   collects tools across servers, runs tool calls
core/cli*.py    prompt_toolkit CLI with @-mentions and /-commands
tests/          end-to-end tests against the real server
```
