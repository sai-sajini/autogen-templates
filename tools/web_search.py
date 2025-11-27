"""
Web search and content retrieval tools for AutoGen agents.
Provides functions for searching the web and extracting webpage content.
"""

import requests
from typing import Dict, List, Any, Optional
from bs4 import BeautifulSoup
import json


def search_web(query: str, num_results: int = 5) -> str:
    """
    Search the web for information using DuckDuckGo API.
    
    Args:
        query: Search query string
        num_results: Number of results to return (default: 5)
        
    Returns:
        JSON string with search results containing title, snippet, and URL
        
    Example:
        >>> results = search_web("AutoGen framework features")
        >>> print(results)
    """
    try:
        # Using DuckDuckGo Instant Answer API (no API key required)
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        results = []
        
        # Get abstract if available
        if data.get("Abstract"):
            results.append({
                "title": data.get("Heading", "Summary"),
                "snippet": data.get("Abstract", ""),
                "url": data.get("AbstractURL", ""),
                "source": data.get("AbstractSource", "")
            })
        
        # Get related topics
        for topic in data.get("RelatedTopics", [])[:num_results-1]:
            if isinstance(topic, dict) and "Text" in topic:
                results.append({
                    "title": topic.get("Text", "").split(" - ")[0] if " - " in topic.get("Text", "") else "Related",
                    "snippet": topic.get("Text", ""),
                    "url": topic.get("FirstURL", ""),
                    "source": "DuckDuckGo"
                })
        
        if not results:
            return json.dumps({
                "status": "success",
                "query": query,
                "message": "No results found. Try a different query.",
                "results": []
            })
        
        return json.dumps({
            "status": "success",
            "query": query,
            "count": len(results),
            "results": results
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "query": query,
            "error": str(e),
            "message": "Failed to search the web. Please try again."
        })


def get_webpage_content(url: str, max_length: int = 5000) -> str:
    """
    Retrieve and extract text content from a webpage.
    
    Args:
        url: URL of the webpage to fetch
        max_length: Maximum length of content to return (default: 5000 chars)
        
    Returns:
        JSON string with webpage content and metadata
        
    Example:
        >>> content = get_webpage_content("https://example.com")
        >>> print(content)
    """
    try:
        # Set headers to mimic a browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get title
        title = soup.title.string if soup.title else "No title"
        
        # Get main content
        # Try to find main content area
        main_content = soup.find('main') or soup.find('article') or soup.find('body')
        
        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            text = soup.get_text(separator='\n', strip=True)
        
        # Clean up text
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        text = '\n'.join(lines)
        
        # Truncate if too long
        if len(text) > max_length:
            text = text[:max_length] + "... [Content truncated]"
        
        return json.dumps({
            "status": "success",
            "url": url,
            "title": title,
            "content": text,
            "length": len(text)
        }, indent=2)
        
    except requests.RequestException as e:
        return json.dumps({
            "status": "error",
            "url": url,
            "error": str(e),
            "message": "Failed to fetch webpage content."
        })
    except Exception as e:
        return json.dumps({
            "status": "error",
            "url": url,
            "error": str(e),
            "message": "Failed to parse webpage content."
        })


def search_arxiv(query: str, max_results: int = 5) -> str:
    """
    Search arXiv for academic papers.
    
    Args:
        query: Search query
        max_results: Maximum number of results
        
    Returns:
        JSON string with paper information
    """
    try:
        import feedparser
        
        # Build arXiv API query
        base_url = "http://export.arxiv.org/api/query?"
        search_query = f"search_query=all:{query}&start=0&max_results={max_results}"
        
        response = feedparser.parse(base_url + search_query)
        
        results = []
        for entry in response.entries:
            results.append({
                "title": entry.title,
                "authors": [author.name for author in entry.authors],
                "summary": entry.summary[:500] + "..." if len(entry.summary) > 500 else entry.summary,
                "published": entry.published,
                "url": entry.link,
                "pdf_url": entry.link.replace('/abs/', '/pdf/')
            })
        
        return json.dumps({
            "status": "success",
            "query": query,
            "count": len(results),
            "results": results
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "query": query,
            "error": str(e),
            "message": "Failed to search arXiv."
        })


# Tool definitions for AutoGen function calling
SEARCH_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web for information using DuckDuckGo. Returns relevant results with titles, snippets, and URLs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query string"
                    },
                    "num_results": {
                        "type": "integer",
                        "description": "Number of results to return (default: 5)",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_webpage_content",
            "description": "Retrieve and extract text content from a specific webpage URL.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL of the webpage to fetch"
                    },
                    "max_length": {
                        "type": "integer",
                        "description": "Maximum length of content to return (default: 5000)",
                        "default": 5000
                    }
                },
                "required": ["url"]
            }
        }
    }
]
