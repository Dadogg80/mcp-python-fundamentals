# MCP Python Fundamentals

A hands-on implementation of the Model Context Protocol (MCP) using the Python SDK, demonstrating how AI applications and large language models can interact with external tools, resources, and services through a standardized communication protocol.

The project consists of an MCP server, an MCP client, and an interactive command-line chat application integrated with the Anthropic Claude API.

Developed as part of Anthropic's **Introduction to Model Context Protocol** course through Claude Academy.

## Features

- MCP client-server architecture
- Interactive AI-powered command-line application
- Configurable Claude language model
- Tool discovery and execution
- Document retrieval and editing
- Static resources and dynamic resource templates
- Reusable and parameterized prompts
- Command and argument autocompletion
- Context injection into LLM conversations
- Asynchronous client-server communication
- Testing and debugging with MCP Inspector

## Architecture

The application demonstrates how a language model interacts with external functionality through an MCP client and server.

```text
                  User
                    |
                    v
            CLI Application
              /           \
             v             v
        Claude API     MCP Client
                           |
                    JSON-RPC / STDIO
                           |
                           v
                       MCP Server
                           |
            +--------------+--------------+
            |              |              |
          Tools         Resources       Prompts
            |              |              |
            +--------------+--------------+
                           |
                 Document Management
```

The host application coordinates communication between the user, the language model, and the MCP client.

The MCP server exposes functionality through three core primitives: Tools, Resources, and Prompts.

## MCP Server Primitives

### Tools — Model-controlled

Tools allow the language model to request the execution of predefined functions, subject to the application's permissions and execution policies.

This project exposes tools for reading and editing document contents:

- `read_doc_contents`
- `edit_document`

Tools are defined using Python SDK decorators, type hints, and parameter descriptions.

### Resources — Application-controlled

Resources expose contextual data that the client application can retrieve and include in conversations.

The project explores:

- Static resource URIs
- Parameterized resource templates
- Document discovery and retrieval
- JSON and plain-text MIME types
- Context injection

Example resource URIs:

```text
docs://documents
docs://documents/{doc_id}
```

### Prompts — User-controlled

Prompts provide reusable instructions for common tasks and workflows.

The project demonstrates:

- Prompt discovery and retrieval
- Parameterized prompts
- Document formatting
- Argument autocompletion
- Command-based workflows

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| MCP Python SDK | Protocol implementation |
| FastMCP | MCP server development |
| Anthropic API | LLM integration |
| Claude Haiku 4.5 | Default language model |
| JSON-RPC | Protocol messaging |
| STDIO | Client-server transport |
| asyncio | Asynchronous communication |
| prompt-toolkit | Interactive CLI |
| MCP Inspector | Testing and debugging |
| uv | Dependency and environment management |
| python-dotenv | Environment configuration |

## Prerequisites

- Python 3.10–3.13
- Anthropic API key
- uv (recommended)

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Dadogg80/mcp-python-fundamentals.git
cd mcp-python-fundamentals
```

### 2. Configure environment variables

Copy the provided `.env.example` file to `.env`:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the following variables:

```env
CLAUDE_MODEL="claude-haiku-4-5"
ANTHROPIC_API_KEY=""

# Set to 1 if you're using uv to run the project
# Set to 0 if you're *not* using uv
USE_UV=1
```

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `CLAUDE_MODEL` | Claude model used by the application | `claude-haiku-4-5` |
| `ANTHROPIC_API_KEY` | API key used to authenticate with the Anthropic API | Required |
| `USE_UV` | Determines whether the application uses uv or Python directly | `1` |

Obtain an API key from the [Claude Console](https://console.anthropic.com/) and add it to your local `.env` file.

The language model can be changed by updating `CLAUDE_MODEL` to a supported Anthropic model identifier.

**Security:** Never commit your `.env` file or API credentials to version control. The `.env.example` file should contain configuration defaults and empty placeholders only.

### 3. Install dependencies

#### Option A: Using uv (recommended)

Install uv:

```bash
pip install uv
```

Create and activate a virtual environment:

```bash
uv venv
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

Install project dependencies:

```bash
uv pip install -e .
```

Ensure the following setting is enabled in `.env`:

```env
USE_UV=1
```

Start the application:

```bash
uv run main.py
```

#### Option B: Using pip

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install "anthropic<1" python-dotenv prompt-toolkit "mcp[cli]>=1.8.0,<2" "certifi==2026.10.18"
```

Update the following setting in `.env`:

```env
USE_UV=0
```

Start the application:

```bash
python main.py
```

## Usage

### Interactive Chat

Enter a message in the command-line interface to interact with the configured Claude language model.

### Document Retrieval

Use the `@` symbol followed by a document ID to include document content as context in your query.

```text
> Tell me about @deposition.md
```

### Prompt-based Commands

Use the `/` prefix to invoke reusable prompts exposed by the MCP server.

```text
> /format deposition.md
```

Press Tab to access available command completions.

## Testing and Debugging

MCP Inspector provides a browser-based interface for inspecting the communication between MCP clients and servers.

Start the inspector using:

```bash
uv run mcp dev mcp_server.py
```

It can be used to inspect and test:

- Server initialization
- Tool discovery and execution
- Resource discovery and retrieval
- Resource templates
- Prompt discovery and retrieval
- Argument completion
- Request-response messages
- Server errors and notifications

Manual inspection has been performed using MCP Inspector. Automated testing, linting, and static type checking are not currently configured.

## Project Structure

```text
mcp-python-fundamentals/
├── main.py
├── mcp_server.py
├── mcp_client.py
├── pyproject.toml
├── .env.example
└── README.md
```

The main application handles user interaction and LLM integration. The MCP client manages communication with the MCP server, which exposes the tools, resources, and prompts.

## Extending the Project

The project provides a foundation for further MCP integrations.

Additional documents can be added to the `docs` dictionary in `mcp_server.py`.

Potential extensions include:

- Database integrations
- External REST API integrations
- Remote MCP servers
- Authentication and authorization
- Role-based access control
- Persistent document storage
- AI agent integrations
- Automated testing and evaluation
- Production-oriented observability

## Course Completion

**Anthropic — Claude Academy**

**Introduction to Model Context Protocol**

- Status: Completed
- Lessons: 10
- Final assessment: Passed
- Completion badge: Earned
- Completion date: December 2, 2026

[Official course](https://academy.claude.com/courses/introduction-to-model-context-protocol)

## Attribution

This educational project is based on the practical exercises and starter code provided through Anthropic's Introduction to Model Context Protocol course.

It is intended to demonstrate practical understanding of MCP fundamentals, client-server architecture, LLM integrations, and protocol-based communication.

## References

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Anthropic Claude Academy](https://academy.claude.com/)
- [Anthropic API Documentation](https://docs.anthropic.com/)
