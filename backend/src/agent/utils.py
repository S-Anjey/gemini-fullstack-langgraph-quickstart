import os
import re
from typing import Dict, List

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage


def get_research_topic(messages: List[AnyMessage]) -> str:
    """Get the research topic from the messages."""
    # check if request has a history and combine the messages into a single string
    if len(messages) == 1:
        research_topic = messages[-1].content
    else:
        research_topic = ""
        for message in messages:
            if isinstance(message, HumanMessage):
                research_topic += f"User: {message.content}\n"
            elif isinstance(message, AIMessage):
                research_topic += f"Assistant: {message.content}\n"
    return research_topic


def split_markdown_file(filepath: str) -> List[Dict]:
    """Split a Markdown file into sections and return only headers + start/end lines.

    Args:
        filepath: Path to the Markdown file
    Returns:
        List of dictionaries: [{'header': str, 'start_line': int, 'end_line': int}]
    """
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    with open(filepath, encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    sections = []
    current_section = None
    for i, line in enumerate(lines, 1):  
        header_match = re.match(r'^(#{1,6})\s+(.+)$', line)
        if header_match:
            if current_section is not None:
                current_section['end_line'] = i - 1
                sections.append(current_section)
            current_section = {
                'header': line.strip(),
                'start_line': i,
            }

    if current_section is not None:
        current_section['end_line'] = len(lines)
        sections.append(current_section)

    return sections