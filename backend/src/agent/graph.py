import os

from dotenv import load_dotenv
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph

from agent.configuration import Configuration
from agent.local_search import search_directory
from agent.prompts import (
    answer_instructions,
    get_current_date,
    keyword_extraction_instructions,
)
from agent.state import OverallState
from agent.tools_and_schemas import Keywords
from agent.utils import get_research_topic

load_dotenv()

if os.getenv("LLAMA_API_KEY") is None:
    raise ValueError("LLAMA_API_KEY is not set")


def extract_keywords(state: OverallState, config: RunnableConfig) -> dict:
    """Extract keywords from the user's query for local file search.

    Args:
        state (OverallState): Agent state with conversation messages.
        config (RunnableConfig): Runtime model configuration.

    Returns:
        dict: {"keywords": list[str]}
    """
    configurable = Configuration.from_runnable_config(config)
    research_topic = get_research_topic(state["messages"])

    llm = ChatGroq(
        model=configurable.query_generator_model,
        temperature=0.2,
        max_retries=2,
        api_key=os.getenv("LLAMA_API_KEY"),
    )
    structured = llm.with_structured_output(Keywords)
    prompt = keyword_extraction_instructions.format(
        current_date=get_current_date(),
        research_topic=research_topic,
    )
    result = structured.invoke(prompt)
    return {"keywords": result.keywords}


def local_search(state: OverallState, config: RunnableConfig) -> dict:
    """Search local Markdown files for snippets matching extracted keywords.

    Args:
        state (OverallState): Agent state with keywords and search directory.
        config (RunnableConfig): Runtime configuration.

    Returns:
        dict: {"sources_gathered": list[dict]}
    """
    search_dir = state.get("search_dir")
    if not search_dir:
        raise ValueError("search_dir not found. Provide --dir when running the CLI.")

    keywords = state.get("keywords") or []
    results = search_directory(
        keywords,
        search_dir,
        snippet_lines = 30,
    )
    return {"sources_gathered": results}


def finalize_answer(state: OverallState, config: RunnableConfig) -> dict:
    """Generate a final answer using retrieved local snippets only.

    Args:
        state (OverallState): Agent state with gathered sources and messages.
        config (RunnableConfig): Runtime model configuration.

    Returns:
        dict: {"messages": list[AIMessage]}
    """
    configurable = Configuration.from_runnable_config(config)
    research_topic = get_research_topic(state["messages"])
    sources = state.get("sources_gathered") or []

    blocks = [
        f"File: {s['path']}\nSnippet:\n{s['snippet']}"
        for s in sources
    ]
    summaries = "\n\n---\n\n".join(blocks) if blocks else "(No matching snippets found.)"

    prompt = answer_instructions.format(
        current_date=get_current_date(),
        research_topic=research_topic,
        summaries=summaries,
    )

    llm = ChatGroq(
        model=configurable.answer_model,
        temperature=0,
        max_retries=2,
        api_key=os.getenv("LLAMA_API_KEY"),
    )
    result = llm.invoke(prompt)

    return {"messages": [AIMessage(content=result.content)]}


builder = StateGraph(OverallState, config_schema=Configuration)
builder.add_node("extract_keywords", extract_keywords)
builder.add_node("local_search", local_search)
builder.add_node("finalize_answer", finalize_answer)

builder.add_edge(START, "extract_keywords")
builder.add_edge("extract_keywords", "local_search")
builder.add_edge("local_search", "finalize_answer")
builder.add_edge("finalize_answer", END)

graph = builder.compile(name="local-research-agent")
