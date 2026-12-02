# MCP Python Fundamentals

A hands-on implementation of the Model Context Protocol (MCP)
using Python, FastMCP, and the Anthropic Claude API.

Developed through Anthropic's Claude Academy courses to explore
MCP architecture, LLM integrations, client-server communication,
and protocol capabilities.

## Features

| Feature | Description | Status |
|---|---|---|
| Tools | Tool discovery and execution | Implemented |
| Resources | Document retrieval and context injection | Implemented |
| Prompts | Reusable and parameterized workflows | Implemented |
| Sampling | Server-initiated LLM requests | Implemented |
| Logging | Server-to-client notifications | Verified |
| Progress | Server-side progress reporting | Partial |
| Roots | Client-defined filesystem boundaries | Tested |
| Interactive CLI | AI-powered chat and autocompletion | Implemented |
| Multi-server | Connections to multiple MCP servers | Implemented |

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

    Client --- Roots[Approved Roots]
    Server <-->|Roots Discovery| Roots

    Tools --> Validation[Path Validation]
    Validation --> Filesystem[Local Filesystem]
```

The MCP server exposes three core primitives:

- **Tools:** Model-controlled operations.
- **Resources:** Application-controlled contextual data.
- **Prompts:** User-controlled reusable instructions.

Sampling and Roots are client capabilities. Logging and
Progress provide server-to-client notifications.

## Technology Stack

- Python 3.10–3.13
- MCP Python SDK 1.8.0 / FastMCP
- Anthropic Claude API
- JSON-RPC / STDIO
- asyncio / prompt-toolkit
- uv / MCP Inspector

## Getting Started

Clone the repository:

```bash
git clone https://github.com/Dadogg80/mcp-python-fundamentals.git
cd mcp-python-fundamentals
```

Configure the environment:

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

Install dependencies and start the application:

```bash
uv sync --locked
uv run main.py
```

Never commit `.env` files or API credentials.

## Usage

### Interactive CLI

```text
> Tell me about @deposition.md
> /format deposition.md
> Use the summarize tool to summarize this text: ...
> Use the add tool to calculate 10 + 25.
```

Use `@` for document context, `/` for reusable prompts,
and Tab for autocompletion.

### Roots

Start the application with an approved directory:

```bash
mkdir -p roots_demo
echo "MCP Roots test document" > roots_demo/example.txt

uv run main.py --root ./roots_demo
```

Multiple directories can be configured:

```bash
uv run main.py --root ./documents --root ./videos
```

Example requests:

```text
> List the approved root directories.
> List the contents of the approved directory.
```

The server validates resolved filesystem paths against the
client-provided Roots before allowing directory access.

Roots are application-level boundaries, not an operating
system sandbox.

## Testing and Debugging

Launch MCP Inspector:

```bash
uv run mcp dev mcp_server.py
```

Manual CLI testing covers tool execution, logging
notifications, Roots discovery, and directory access control.

Automated testing is not currently configured.

## Project Structure

```text
mcp-python-fundamentals/
├── core/
│   ├── chat.py
│   ├── claude.py
│   ├── cli.py
│   ├── cli_chat.py
│   ├── tools.py
│   └── utils.py
├── main.py
├── mcp_client.py
├── mcp_server.py
├── pyproject.toml
├── uv.lock
├── .env.example
└── README.md
```

## Compatibility and Limitations

The project retains MCP Python SDK 1.8.0 for compatibility
with the original course environment.

- Progress callback integration requires additional
  handling in SDK 1.8.0.
- The research tool remains an incomplete exercise.
- Filesystem access is restricted by application-level
  path validation.
- Video conversion is outside the current project scope.
- Sampling, Logging, and Roots are deprecated in the
  [MCP 2026-07-28 revision](https://modelcontextprotocol.io/specification/2026-07-28/changelog).

This is an educational project, not a production-ready
MCP implementation.

## Claude Academy

| Course | Status |
|---|---|
| Introduction to Model Context Protocol | Completed |
| Model Context Protocol: Advanced Topics | In progress |

The introductory course assessment was passed and the
completion badge was earned on December 2, 2026.

Advanced topics covered:

- Sampling
- Logging and Progress Notifications
- Roots

Next topics:

- JSON message types
- STDIO transport
- Streamable HTTP
- State management

## References

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Claude Academy](https://academy.claude.com/)

## Attribution

Based on course exercises and starter code provided by
Anthropic through Claude Academy.