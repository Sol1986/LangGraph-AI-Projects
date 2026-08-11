import os

from dotenv import load_dotenv
from typing import Annotated
from typing_extensions import TypedDict
from playwright.async_api import async_playwright
from langchain_openai import ChatOpenAI
from langchain_community.agent_toolkits import PlayWrightBrowserToolkit
from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
import gradio as gr


load_dotenv(override=True)

print(
    "API key loaded:",
    bool(os.getenv("OPENAI_API_KEY"))
)


class State(TypedDict):
    messages: Annotated[list, add_messages]

graph = None
browser = None
playwright_instance = None


async def initialize_agent():
    global graph
    global browser
    global playwright_instance

    if graph is not None:
        return graph

    print("Starting Playwright...")

    playwright_instance = await async_playwright().start()

    browser = await playwright_instance.chromium.launch(
        headless=False
    )

    print("Browser started")

    toolkit = PlayWrightBrowserToolkit.from_browser(
        async_browser=browser
    )

    tools = toolkit.get_tools()

    llm = ChatOpenAI(
        model="gpt-5.4-mini"
    ).bind_tools(tools)


    async def chatbot(state: State):
        print("Calling LLM...")

        response = await llm.ainvoke(state["messages"])

        print("LLM finished")
        print("Tool calls:", response.tool_calls)

        return {"messages": [response]}


    builder = StateGraph(State)

    builder.add_node("chatbot",chatbot)
    builder.add_node("tools",ToolNode(tools=tools))
    builder.add_edge(START,"chatbot")
    builder.add_conditional_edges("chatbot",tools_condition)
    builder.add_edge("tools","chatbot")
    memory = MemorySaver()

    graph = builder.compile(checkpointer=memory)

    return graph


config = {
    "configurable": {
        "thread_id": "test-1"
    }
}


async def chat(user_input: str, history):
    agent = await initialize_agent()

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        },
        config=config
    )

    return result["messages"][-1].content


gr.ChatInterface(chat).launch()