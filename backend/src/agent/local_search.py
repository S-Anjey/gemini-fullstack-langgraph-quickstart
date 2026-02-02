import os
from typing import Dict, List

from agent.utils import split_markdown_file


def copy_lines(filepath: str, start: int, end: int) -> str:
    """Return the text of a file between start and end lines (1-based, inclusive)."""
    with open(filepath, encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    return ''.join(lines[start - 1:end])


def count_matched_keywords(text: str, keywords: List[str]) -> int:
    """Count how many distinct keywords appear in the text."""
    text_lower = text.lower()
    return sum(1 for kw in keywords if kw.lower() in text_lower)


def search_file_with_links(filepath: str, keywords: List[str], snippet_lines: int = 50) -> List[Dict]:
    """Search a Markdown file for blocks whose headers match keywords.

    Args:
        filepath (str): Path to the Markdown file.
        keywords (List[str]): Keywords to match in block headers.
        snippet_lines (int): Max number of lines to return per block.

    Returns:
        List[Dict]: Matching snippets with file paths.
    """
    results = []

    if not os.path.isfile(filepath):
        return results

    blocks = split_markdown_file(filepath)

    for blk in blocks:
        header_text = blk['header']
        if count_matched_keywords(header_text, keywords) >= 2:
            snippet = '\n'.join(copy_lines(filepath, blk['start_line'], blk['end_line']).splitlines()[:snippet_lines])
            results.append({'path': filepath, 'snippet': snippet})

    return results


def search_directory(keywords: List[str], directory: str, snippet_lines: int = 50) -> List[Dict]:
    """Recursively search all Markdown files in a directory for blocks whose headers match keywords.

    Args:
        keywords (List[str]): Keywords to match in block headers.
        directory (str): Path to the directory to search.
        snippet_lines (int): Max number of lines to return per block.

    Returns:
        List[Dict]: Matching snippets with file paths.
    """
    results = []

    for root, _, files in os.walk(directory):
        for name in files:
            if name.lower().endswith(".md"):
                filepath = os.path.join(root, name)
                file_results = search_file_with_links(filepath, keywords, snippet_lines)
                results.extend(file_results)

    seen = set()
    unique_results = []
    for r in results:
        key = (r['path'], r['snippet'])
        if key not in seen:
            seen.add(key)
            unique_results.append(r)

    return unique_results
