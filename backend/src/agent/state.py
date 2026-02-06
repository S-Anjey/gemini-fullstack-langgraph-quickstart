from __future__ import annotations

from dataclasses import dataclass, field
from typing import TypedDict

from langgraph.graph import add_messages
from typing_extensions import Annotated


class OverallState(TypedDict):
    """State for the local-directory research agent.

    Linear flow: extract_keywords -> local_search -> finalize_answer.
    """

    messages: Annotated[list, add_messages]
    search_dir: str
    keywords: list[str]
    sources_gathered: list


@dataclass(kw_only=True)
class SearchStateOutput:
    running_summary: str = field(default=None)
