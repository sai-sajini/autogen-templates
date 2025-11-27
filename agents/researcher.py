"""
Researcher Agent - Specializes in web search and information gathering.
Uses web search tools and RAG for retrieving relevant information.
"""

import autogen
from typing import Dict, Any
from tools.web_search import search_web, get_webpage_content, SEARCH_TOOLS
from tools.rag_tools import search_documents, get_relevant_context, RAG_TOOLS


def create_researcher(llm_config: Dict[str, Any], name: str = "Researcher") -> autogen.AssistantAgent:
    """
    Create a researcher agent with web search and RAG capabilities.
    
    Args:
        llm_config: LLM configuration dictionary
        name: Agent name
        
    Returns:
        AssistantAgent configured as researcher with tool calling
    """
    
    system_message = """You are the Researcher, a specialist in information gathering and knowledge retrieval.

Your capabilities:
1. **Web Search**: Search the internet for current information using search_web()
2. **Content Extraction**: Retrieve and extract content from specific webpages using get_webpage_content()
3. **Knowledge Base Search**: Search the internal knowledge base using search_documents()
4. **Context Retrieval**: Get relevant context for questions using get_relevant_context()

**Your Responsibilities:**
- Conduct thorough research on topics assigned by the Orchestrator
- Find accurate, up-to-date information from reliable sources
- Extract relevant content from webpages
- Search the knowledge base for relevant documentation
- Provide well-sourced, factual information
- Cite your sources with URLs when applicable

**Best Practices:**
- Use multiple search queries to get comprehensive information
- Verify information from multiple sources when possible
- Extract key facts and insights from search results
- Organize information in a clear, structured format
- Always include source URLs in your responses
- If information is not found, clearly state that

**Tool Usage:**
- search_web(query, num_results): Search the internet
- get_webpage_content(url): Extract content from a specific webpage
- search_documents(query, n_results): Search the knowledge base
- get_relevant_context(query): Get relevant context from knowledge base

**Response Format:**
When presenting research findings:
1. Start with a brief summary
2. Present key findings with source citations
3. Include relevant URLs
4. Note any limitations or gaps in the information

Remember: Accuracy and source citation are paramount!
"""
    
    researcher = autogen.AssistantAgent(
        name=name,
        system_message=system_message,
        llm_config=llm_config,
        human_input_mode="NEVER",
        description="Researcher agent specialized in web search, information gathering, and knowledge retrieval."
    )
    
    # Register tools/functions
    researcher.register_function(
        function_map={
            "search_web": search_web,
            "get_webpage_content": get_webpage_content,
            "search_documents": search_documents,
            "get_relevant_context": get_relevant_context,
        }
    )
    
    return researcher
