# MCP Python Fundamentals

A hands-on implementation of the Model Context Protocol (MCP)
using Python, FastMCP, and the Anthropic Claude API.

The project explores how AI applications interact with external
tools, resources, and services through a standardized protocol.

Developed as part of Anthropic's Claude Academy courses.

## Features

| Feature | Description |
|---|---|
| Tools | Tool discovery and execution |
| Resources | Document retrieval and context injection |
| Prompts | Reusable and parameterized workflows |
| Sampling | Server-initiated LLM requests through the client |
| Logging | Server-to-client log notifications |
| Progress | Server-side reporting; client integration pending |
| Interactive CLI | AI-powered chat with autocompletion |
| Multi-server support | Connections to multiple MCP servers |

## Architecture

```mermaid
flowchart TD
    User[User] <--> Host[CLI Host Application]
    Host <--> LLM[Claude API]
    Host <--> Client[MCP Client]

    Client <-->|JSON-RPC / STDIO| Server[FastMCP Server]

    Server --- Tools[Tools]
    Server --- Resources[Resources]
    Server --- Prompts[Prompts]

    Client <-->|Sampling| LLM
    Server -.->|Logging Notifications| Client
```

The host application coordinates communication between the user,
the language model, and the MCP client.

The MCP server exposes three core primitives:

- **Tools:** Model-controlled operations.
- **Resources:** Application-controlled contextual data.
- **Prompts:** User-controlled reusable instructions.

## Technology Stack

- Python 3.10–3.13
- MCP Python SDK 1.8.0
- FastMCP
- Anthropic Claude API
- JSON-RPC / STDIO
- asyncio
- prompt-toolkit
- uv
- MCP Inspector

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Dadogg80/mcp-python-fundamentals.git
cd mcp-python-fundamentals
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Update `.env`:

```env
CLAUDE_MODEL="claude-haiku-4-5"
ANTHROPIC_API_KEY=""
USE_UV=1
```

Obtain an API key from the
[Claude Console](https://console.anthropic.com/).

Never commit API keys or `.env` files to version control.

The main chat model is configurable through `CLAUDE_MODEL`.
The sampling callback currently uses Claude Haiku 4.5.

### 3. Install and run

```bash
uv sync --locked
source .venv/bin/activate
uv run main.py
```

The virtual environment activation is optional when using `uv run`.

## Usage

### Document context

```text
> Tell me about @deposition.md
```

### Reusable prompts

```text
> /format deposition.md
```

### Sampling

```text
> Use the summarize tool to summarize the following text: ...
```

### Notifications

```text
> Use the add tool to calculate 10 + 25.
```

Press Tab for command and argument autocompletion.

## Testing and Debugging

Launch MCP Inspector:

```bash
uv run mcp dev mcp_server.py
```

MCP Inspector supports inspection of tools, resources,
prompts, protocol messages, and server responses.

Tool execution and logging notifications have been manually
verified through the CLI.

Automated testing is not currently configured.

## Project Structure

```text
mcp-python-fundamentals/
├── core/
├── main.py
├── mcp_client.py
├── mcp_server.py
├── pyproject.toml
├── uv.lock
├── .env.example
└── README.md
```

## Implementation Status

| Feature | Status |
|---|---|
| Tools | Implemented |
| Resources | Implemented |
| Prompts | Implemented |
| Sampling | Implemented |
| Logging Notifications | Verified |
| Progress Notifications | Partial implementation |
| Roots | Pending |
| Streamable HTTP | Pending |
| Advanced State Management | Pending |

## Compatibility and Known Limitations

The project retains MCP Python SDK 1.8.0 to maintain
compatibility with the original course environment.

Progress callback integration is pending because
`ClientSession.call_tool()` in SDK 1.8.0 does not support
the `progress_callback` parameter.

The research tool remains an incomplete exercise, and
tool execution error handling requires improvement.

Sampling and Logging are retained for educational purposes
but are deprecated in the
[MCP 2026-07-28 revision](https://modelcontextprotocol.io/specification/2026-07-28/changelog).

This project is intended for educational purposes,
not production deployment.

## Claude Academy

### Introduction to Model Context Protocol

- Status: Completed
- Lessons: 10
- Final assessment: Passed
- Completion badge: Earned
- Completed: December 2, 2026

### Model Context Protocol: Advanced Topics

- Status: In progress
- Current topics: Sampling and Notifications
- Next topic: Roots

## References

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Claude Academy](https://academy.claude.com/)

## Attribution

Based on course exercises and starter code provided by
Anthropic through Claude Academy.