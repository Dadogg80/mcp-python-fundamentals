from pathlib import Path

from core.utils import (
    file_url_to_path,
    local_path,
    local_roots,
)
from mcp.server.fastmcp import FastMCP
from pydantic import Field
from mcp.server.fastmcp.prompts import base
from mcp.server.fastmcp import FastMCP, Context
from mcp.types import SamplingMessage, TextContent

mcp = FastMCP("DocumentMCP", log_level="ERROR")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

async def is_path_allowed(
    requested_path: Path,
    ctx: Context,
) -> bool:
    """Check whether a path is within an approved root."""

    roots_result = await ctx.session.list_roots()
    client_roots = local_roots(roots_result.roots)

    requested_path = local_path(requested_path).resolve()

    for root in client_roots:
        root_path = file_url_to_path(root.uri).resolve()

        if not root_path.is_dir():
            continue

        try:
            requested_path.relative_to(root_path)
            return True

        except ValueError:
            continue

    return False

@mcp.tool(
    name="list_roots",
    description="List the approved root directories"
)

@mcp.tool(
    name="read_dir",
    description="Read the contents of a directory within an approved root"
)
async def read_dir(
    path: str = Field(
        description="Path to a directory to read"
    ),
    *,
    ctx: Context,
) -> list[str]:
    """Read directory contents within an approved root."""

    requested_path = local_path(path).resolve()

    if not await is_path_allowed(requested_path, ctx):
        raise ValueError(
            "Access denied: path is outside approved roots"
        )

    if not requested_path.is_dir():
        raise ValueError(
            f"Directory does not exist: {path}"
        )

    return [
        entry.name
        for entry in requested_path.iterdir()
    ]

async def list_roots(ctx: Context) -> list[str]:
    """List the approved root directories."""

    roots_result = await ctx.session.list_roots()
    client_roots = local_roots(roots_result.roots)

    return [
        str(file_url_to_path(root.uri))
        for root in client_roots
    ]


@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string",
)
def read_document(
    doc_id: str = Field(..., description="The ID of the document to read")
):
    """Read the contents of a document by its ID.

    Raises:
        ValueError: If the document with the specified ID is not found.

    Returns:
        str: The content of the document.
    """
    
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found!")
    
    return docs[doc_id]


@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in the documents content with a new string."
)
def edit_document(
    doc_id: str = Field(description="Id of the document that will be edited"),
    old_str: str = Field(description="The text to replace. Must match exactly, including whitespace."),
    new_str: str = Field(description="The new text to insert in place of the old text.")
):
    """Edit a document by replacing a string in the document's content with a new string.

    Raises:
        ValueError: If the document with the specified ID is not found.

    Returns:
        str: The updated content of the document after the replacement.
    """
    
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")
    
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)

@mcp.tool(
    name="research",
    description="Research a given topic"
)
async def research(
    topic: str = Field(description="Topic to research"),
    *,
    context: Context
) -> str:
    """Research a given topic and generate a report based on the findings.

    Args:
        context (Context): The context of the request.
        topic (str, optional): The topic to research. Defaults to Field(description="Topic to research").

    Returns:
        str: The generated report based on the research findings.
    """
    
    await context.info("About to do research...")
    await context.report_progress(20, 100)
    sources = await do_research(topic)

    await context.info("Writing report...")
    await context.report_progress(70, 100)
    results = await generate_report(sources)

    return results

@mcp.tool(
    name="summarize",
    description="Summarizes the given text."
)
async def summarize(text_to_summarize: str, ctx: Context):
    """Summarizes the given text.

    Raises:
        ValueError: If the summarization fails.

    Returns:
        str: The summarized text.
    """
    
    prompt = f"""
    Please summarize the following text:
    {text_to_summarize}
    """

    result = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text=prompt
                )
            )
        ],
        max_tokens=4000,
        system_prompt="You are a helpful research assistant",
    )

    if result.content.type == "text":
        return result.content.text
    else:
        raise ValueError("Sampling failed")

@mcp.tool(
    name="add",
    description="Adds two numbers"
)
async def add(a: int, b: int, ctx: Context) -> int:
    """Adds two numbers and reports progress.

    Args:
        a (int): The first number to add.
        b (int): The second number to add.
        ctx (Context): The context object for reporting progress and info messages.

    Returns:
        int: The sum of the two numbers.
    """

    await ctx.info("OK, adding...")
    await ctx.report_progress(80, 100)

    return a + b

@mcp.resource(
    "docs://documents",
    mime_type="application/json"
)
def list_docs() -> list[str]:
    """List all document IDs available in the system.

    Returns:
        list[str]: A list of all document IDs available in the system.
    """
    
    return list(docs.keys())


@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain"
)
def fetch_doc(doc_id: str) -> str:
    """Fetch the contents of a document by its ID.

    Args:
        doc_id (str): The ID of the document to fetch.
from pathlib import Path

from core.utils import (
    file_url_to_path,
    local_path,
    local_roots,
)

    Returns:
        str: The content of the document.

    Raises:
        ValueError: If the document with the specified ID is not found.
    """
    
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")

    return docs[doc_id]

@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format."
)
def format_document(
    doc_id: str = Field(description="Id of the document to format")
) -> list[base.Message]:
    prompt = f"""
        Your goal is to reformat a document to be written with markdown syntax.

        The id of the document you need to reformat is:
        <document_id>
        {doc_id}
        </document_id>

        Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
        Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
    """

    return [
        base.UserMessage(prompt)
    ]

if __name__ == "__main__":
    mcp.run(transport="stdio")
