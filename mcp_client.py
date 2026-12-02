import sys
import asyncio
import json
from pathlib import Path
from pydantic import FileUrl

from typing import Optional, Any
from contextlib import AsyncExitStack
from pydantic import AnyUrl
from anthropic import AsyncAnthropic

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.client.session import RequestContext
from mcp.types import (
    CreateMessageRequestParams,
    CreateMessageResult,
    TextContent,
    SamplingMessage,
    LoggingMessageNotificationParams,
    Root,
    ListRootsResult,
    ErrorData,
)

anthropic_client = AsyncAnthropic()
model = "claude-haiku-4-5"

class MCPClient:
    def __init__(
        self,
        command: str,
        args: list[str],
        env: Optional[dict] = None,
        roots: Optional[list[str]] = None,
    ):
        self._command = command
        self._args = args
        self._env = env
        self._roots = self._create_roots(roots) if roots else []
        self._session: Optional[ClientSession] = None
        self._exit_stack: AsyncExitStack = AsyncExitStack()
        
    def _create_roots(self, root_paths: list[str]) -> list[Root]:
        """Convert directory paths to MCP Root objects."""

        roots = []

        for path in root_paths:
            p = Path(path).expanduser().resolve(strict=True)

            if not p.is_dir():
                raise ValueError(f"Root must be a directory: {path}")

            file_url = FileUrl(p.as_uri())

            roots.append(
                Root(
                    uri=file_url,
                    name=p.name or "Root",
                )
            )

        return roots
    
    async def _handle_list_roots(
        self,
        context: RequestContext["ClientSession", Any],
    ) -> ListRootsResult | ErrorData:
        """Handle root directory requests from the MCP server."""

        return ListRootsResult(roots=self._roots)

    async def connect(self):
        server_params = StdioServerParameters(
            command=self._command,
            args=self._args,
            env=self._env,
        )
        stdio_transport = await self._exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        _stdio, _write = stdio_transport
        self._session = await self._exit_stack.enter_async_context(
        ClientSession(
            _stdio,
            _write,
            sampling_callback=self.sampling_callback,
            logging_callback=self.logging_callback,
            list_roots_callback=self._handle_list_roots,
        )
        )

        await self._session.initialize()

    def session(self) -> ClientSession:
        if self._session is None:
            raise ConnectionError(
                "Client session not initialized or cache not populated. Call connect_to_server first."
            )
        return self._session

    async def list_tools(self) -> list[types.Tool]:
        """_summary_

        Returns:
            list[types.Tool]: _description_
        """
        
        result = await self.session().list_tools()
        return result.tools

    async def call_tool(
        self, tool_name: str,
        tool_input: dict
    ) -> types.CallToolResult | None:
        """Call a tool on the MCP server.

        Args:
            tool_name (str): The name of the tool to call.
            tool_input (dict): The input parameters for the tool.

        Returns:
            types.CallToolResult | None: The result of the tool call, or None if the call failed.
        """
        
        return await self.session().call_tool(
            tool_name,
            tool_input,
        )
        
    async def list_prompts(self) -> list[types.Prompt]:
        """List all prompts defined by the MCP server.

        Returns:
            list[types.Prompt]: A list of prompts defined by the MCP server.
        """
        
        result = await self.session().list_prompts()
        return result.prompts

    async def get_prompt(
        self,
        prompt_name,
        args: dict[str, str]
    ):
        """Get the messages for a specific prompt defined by the MCP server.

        Args:
            prompt_name (str): The name of the prompt to retrieve.
            args (dict[str, str]): The arguments for the prompt.

        Returns:
            str: The messages for the specified prompt as a string.
        """
        
        result = await self.session().get_prompt(prompt_name, args)
        return result.messages

    async def read_resource(
        self,
        uri: str
    ) -> Any:
        """Read a resource from the MCP server and parse its contents.

        Args:
            uri (str): The URI of the resource to read.

        Returns:
            Any: The parsed contents of the resource. If the resource is JSON, it will be returned as a Python object; otherwise, it will be returned as a string.
        """
        
        result = await self.session().read_resource(AnyUrl(uri))
        resource = result.contents[0]

        if isinstance(resource, types.TextResourceContents):
            if resource.mimeType == "application/json":
                return json.loads(resource.text)
            
        return resource.text
    
    
    async def chat(
        self,
        input_messages: list[SamplingMessage],
        max_tokens=4000
    ) -> str:
        """Chat with the model using the provided input messages.
    
        Args:
            input_messages (list[SamplingMessage]): The list of input messages to send to the model.
            max_tokens (int, optional): The maximum number of tokens to generate in the response. Defaults to 4000.

        Returns:
            str: The generated response text from the model.
        """
        
        messages = []
        for msg in input_messages:
            if msg.role == "user" and msg.content.type == "text":
                content = (
                    msg.content.text
                    if hasattr(msg.content, "text")
                    else str(msg.content)
                )
                messages.append({"role": "user", "content": content})
            elif msg.role == "assistant" and msg.content.type == "text":
                content = (
                    msg.content.text
                    if hasattr(msg.content, "text")
                    else str(msg.content)
                )
                messages.append({"role": "assistant", "content": content})
        response = await anthropic_client.messages.create(
            model=model,
            messages=messages,
            max_tokens=max_tokens,
        )
        text = "".join([p.text for p in response.content if p.type == "text"])
        return text


    async def sampling_callback(
        self,
        context: RequestContext,
        params: CreateMessageRequestParams,
    ) -> CreateMessageResult:
        """Handle the sampling callback by generating a response from the model using the provided messages.

        Args:
            context (RequestContext): The context of the request.
            params (CreateMessageRequestParams): The parameters of the create message request.

        Returns:
            CreateMessageResult: The result of the create message request containing the assistant's response.
        """
        
        text = await self.chat(params.messages)

        return CreateMessageResult(
            role="assistant",
            model=model,
            content=TextContent(type="text", text=text),
        )
    
    
    async def logging_callback(
        self,
        params: LoggingMessageNotificationParams
    ):
        """Handle logging messages from the server.

        Args:
            params (LoggingMessageNotificationParams): The parameters of the logging message notification.
        """
        
        print(params.data)

    async def print_progress_callback(
        self,
        progress: float,
        total: float | None,
        message: str | None,
    ) -> None:
        """Handle progress notifications from the MCP server.

        Args:
            progress (float): The current progress value.
            total (float | None): The total value for progress, if available.
            message (str | None): An optional message describing the progress.
        """

        if total is not None and total > 0:
            percentage = (progress / total) * 100
            print(f"Progress: {progress}/{total} ({percentage:.1f}%)")
        else:
            print(f"Progress: {progress}")

        if message:
            print(message)
                
    async def cleanup(self):
        await self._exit_stack.aclose()
        self._session = None

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.cleanup()


# For testing
# async def main():
#     async with MCPClient(
#         command="uv", args=["run", "mcp_server.py"]
#     ) as client:
#         result = await client.list_tools()
#         print(result)


# for testing sampling callback
# async def main():
#     async with MCPClient(
#         command="uv",
#         args=["run", "mcp_server.py"],
#     ) as client:
#         result = await client.call_tool(
#             tool_name="summarize",
#             tool_input={
#                 "text_to_summarize": (
#                     "Model Context Protocol is an open standard "
#                     "that enables AI applications to communicate "
#                     "with external tools and data sources."
#                 )
#             },
#         )

#         print(result)
        
# For testing notifications
async def main():
    async with MCPClient(
        command="uv",
        args=["run", "mcp_server.py"],
    ) as client:
        result = await client.call_tool(
            tool_name="add",
            tool_input={"a": 1, "b": 3},
        )

        print(result)

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(main())
