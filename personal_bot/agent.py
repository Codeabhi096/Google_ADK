from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools import google_search
from google.adk.code_executors import BuiltInCodeExecutor
from langchain_tavily import TavilySearch
from google.adk.tools.langchain_tool import LangchainTool


#1. create the langchain tavily tool
tavily_search = TavilySearch(
    max_results=5,
    topic="general",
)

#2.wrap it so adk can use it
tavily_tool=LangchainTool(tool=tavily_search)

root_agent = Agent(
    model="gemini-3.5-flash-lite",
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',

    tools=[google_search , tavily_search],
    code_executor=BuiltInCodeExecutor(),


)
