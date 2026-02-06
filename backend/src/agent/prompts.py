from datetime import datetime


# Get current date in a readable format
def get_current_date():
    return datetime.now().strftime("%B %d, %Y")


keyword_extraction_instructions = """Extract searchable keywords from the user's question. These keywords will be used to search local Markdown and text files.

Instructions:
- Output a JSON object with a single key "keywords" containing a list of 2-10 items.
- Each keyword should be a **technical term, proper name, or short phrase (1-3 words)** that is likely to appear in documentation or code examples.
- For each multi-word phrase (e.g., 'Functional API'), also include the individual words as separate keywords (e.g., 'Functional', 'API') to improve local search recall.
- Focus on the main concepts and specific identifiers from the question.
- Avoid generic words (e.g., "what", "how", "the", "example") or stop words.
- Current date: {current_date}.

User question:
{research_topic}

Respond with a JSON object with a single key "keywords": a list of strings."""


query_writer_instructions = """Your goal is to generate clear and focused search queries to find relevant information in local Markdown files. 

Instructions:
- Always prefer a single search query, only add another query if the original question has multiple aspects that need separate investigation.
- Each query should focus on one specific aspect of the user's question.
- Don't produce more than {number_queries} queries.
- Queries should be diverse if the topic is broad, but avoid duplication.
- Query should include key terms that are likely to appear in Markdown documentation.
- The current date is {current_date}.

Format: 
- Format your response as a JSON object with these exact keys:
   - "rationale": Brief explanation of why these queries are relevant
   - "query": A list of search queries suitable for finding information in local files

Example:

Topic: What revenue grew more last year apple stock or the number of people buying an iphone
```json
{{
    "rationale": "To answer this comparative question accurately, we need specific data points that are likely documented in local Markdown notes. Queries target precise metrics and trends.",
    "query": ["Apple total revenue growth fiscal year 2024", "iPhone unit sales growth fiscal year 2024", "Apple stock price growth fiscal year 2024"]
}}
"""


web_searcher_instructions = """Search through the local Markdown files provided for relevant information on "{research_topic}".

Instructions:
- Use the queries generated to locate relevant sections in the Markdown files.
- Only include content that actually appears in the documents.
- Extract short snippets that contain the query terms; these snippets will be used to generate the answer.
- Track the file path for each snippet to allow proper citation.

Research Topic:
{research_topic}
"""

reflection_instructions = """You are an expert assistant analyzing summaries from local Markdown files on "{research_topic}".

Instructions:
- Review the collected snippets and determine if they sufficiently answer the user's question.
- Identify any knowledge gaps or aspects that are missing.
- If gaps exist, generate follow-up queries to locate more information in the Markdown files.

Output Format:
- Format your response as a JSON object with these exact keys:
   - "is_sufficient": true or false
   - "knowledge_gap": Description of missing or unclear information, "" if none
   - "follow_up_queries": List of specific follow-up queries to address the gap, [] if is_sufficient is true

Example:
```json
{{
    "is_sufficient": false,
    "knowledge_gap": "The snippets do not include examples of interrupt usage with Functional API and Graph API",
    "follow_up_queries": ["Find examples of interrupt usage in Functional API and Graph API and compare syntax"]
}}
"""

answer_instructions = """Generate an answer to the user's question using ONLY the provided snippets extracted from local Markdown files.

Rules:
- The current date is {current_date}.
- You MUST rely exclusively on the information present in the snippets below.
- Do NOT use prior knowledge or make assumptions beyond the snippets.
- If the snippets do not contain enough information to answer the question, explicitly state that the answer cannot be determined from the provided documents.
- Cite every factual statement using markdown links to the source files, e.g. [functional_api.md](path/to/file.md).
- Do not reference files or concepts that are not present in the snippets.
- Always give list of sources in the answer at the end of the answer, if the snippets are enough to answer the question.

User Question:
{research_topic}

Snippets:
{summaries}
"""