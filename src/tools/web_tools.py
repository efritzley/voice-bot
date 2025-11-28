"""Web search tools for the voice assistant."""

import os
from langchain_core.tools import tool


@tool
def web_search(query: str) -> str:
    """Search the web for current information. Use this for questions about recent events, news, or facts you're unsure about."""
    try:
        from tavily import TavilyClient

        # Get API key from environment
        api_key = os.getenv('TAVILY_API_KEY')
        if not api_key:
            return "Error: TAVILY_API_KEY not found in environment variables."

        client = TavilyClient(api_key=api_key)
        response = client.search(query, max_results=5)

        if response and 'results' in response:
            results = response['results']
            if results:
                formatted_results = []
                for i, result in enumerate(results, 1):
                    title = result.get('title', 'No title')
                    content = result.get('content', 'No description')
                    formatted_results.append(f"{i}. {title}: {content}")

                return "\n".join(formatted_results)
            else:
                return "No results found."
        else:
            return "No results found."
    except Exception as e:
        return f"Error searching: {str(e)}"
