import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

load_dotenv(Path(__file__).parent / ".env")

folder = Path(__file__).parent.joinpath("files").resolve()
folder.mkdir(exist_ok=True)
github_token = os.getenv("GITHUB_TOKEN", "")

root_agent = Agent(
    model="gemini-3.5-flash",
    name="My_agent",
    description="A helpful assistant for user questions.",
    instruction=(
        "You have access to filesystem and GitHub MCP servers. "
        "Use their tools to manage local files and handle GitHub workflows. "
        f"Local files are located in {folder}. Use absolute paths for filesystem operations. "
        "Answer user questions and use the filesystem tools to read/manage files in the allowed directory when needed."
    ),
    tools=[
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command="npx",
                    args=[
                        "-y",
                        "-p",
                        "@modelcontextprotocol/server-filesystem",
                        "-p",
                        "@opentelemetry/api",
                        "mcp-server-filesystem",
                        str(folder),
                    ],
                ),
                timeout=30.0,
            )
        ),
        # GitHub MCP server
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url="https://api.githubcopilot.com/mcp/",
                headers={
                    "Authorization": f"Bearer {github_token}",
                },
            )
        ),
    ],
)