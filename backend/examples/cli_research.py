import argparse

from langchain_core.messages import HumanMessage

from agent.graph import graph


def main() -> None:
    """Run the local-directory research agent from the command line."""
    parser = argparse.ArgumentParser(
        description="Run the LangGraph local-directory research agent"
    )
    parser.add_argument("question", help="Research question")
    parser.add_argument(
        "--dir",
        required=True,
        help="Local directory containing .md (and optionally .txt) files to search",
    )
    parser.add_argument(
        "--reasoning-model",
        default="llama-3.3-70b-versatile",
        help="Model used for keyword extraction and final answer",
    )
    args = parser.parse_args()

    state = {
        "messages": [HumanMessage(content=args.question)],
        "search_dir": args.dir,
    }
    config = {
        "configurable": {
            "query_generator_model": args.reasoning_model,
            "answer_model": args.reasoning_model,
        }
    }

    result = graph.invoke(state, config=config)
    messages = result.get("messages", [])
    if messages:
        print(messages[-1].content)


if __name__ == "__main__":
    main()
