
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from google.genai import types
from google.adk.agents import Agent
from google.adk.tools import google_search
from google.adk.tools.agent_tool import AgentTool
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.integrations.langchain import LangchainTool

from langchain_tavily import TavilySearch


# --------------------------------
# 1. Custom Time Tool
# --------------------------------

def get_current_time(timezone: str) -> dict:
    """Get current date and time for a given timezone."""

    try:
        now = datetime.now(ZoneInfo(timezone))

        return {
            "status": "success",
            "timezone": timezone,
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "weekday": now.strftime("%A")
        }

    except ZoneInfoNotFoundError:
        return {
            "status": "error",
            "error_message": f"Unknown timezone: {timezone}"
        }


# --------------------------------
# 2. Tavily Search Tool
# --------------------------------

tavily_search = TavilySearch(
    max_results=5,
    topic="general"
)

tavily_tool = LangchainTool(
    tool=tavily_search
)


# --------------------------------
# 3. Google Search Agent
# --------------------------------

google_search_agent = Agent(
    model="gemini-3.5-flash",
    name="google_search_agent",
    description="Specialist agent for Google Search.",
    instruction="""
    You are a Google Search specialist.
    Search the web when the user needs current information.
    Provide relevant and accurate search results.
    """,
    tools=[google_search]
)


# --------------------------------
# 4. Code Execution Agent
# --------------------------------

code_agent = Agent(
    model="gemini-2.5-flash",
    name="code_agent",
    description="Specialist agent for Python code execution.",
    instruction="""
    You are a Python coding and execution specialist.
    Write and execute Python code when required.
    Explain the output clearly.
    """,
    code_executor=BuiltInCodeExecutor()
)


# --------------------------------
# 5. Root Agent
# --------------------------------

root_agent = Agent(
    model="gemini-3.5-flash",
    name="root_agent",
    description="A helpful multi-tool AI assistant.",

    instruction="""
    You are a helpful AI assistant with multiple tools.

    Available capabilities:

    1. Google Search Agent:
       Use for searching information on Google.

    2. Code Agent:
       Use for writing and executing Python code.

    3. Tavily Search:
       Use for web search and retrieving current information.

    4. Current Time:
       Use get_current_time whenever the user asks
       for the current date or time in a timezone.

    Select the appropriate tool according to the user's request.
    Give clear and accurate responses.
    """,

    tools=[
        AgentTool(agent=google_search_agent),
        AgentTool(agent=code_agent),
        tavily_tool,
        get_current_time,
    ],
    generate_content_config=types.GenerateContentConfig(
        tool_config=types.ToolConfig(
            include_server_side_tool_invocations=True
        ),
    )
)
