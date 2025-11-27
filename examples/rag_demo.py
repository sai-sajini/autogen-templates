"""
RAG Demo
Demonstrates Retrieval Augmented Generation with ChromaDB.
"""

import autogen
from utils.config_loader import get_config
from tools.rag_tools import initialize_rag, add_documents, search_documents


def main():
    print("=" * 80)
    print("Example 5: RAG (Retrieval Augmented Generation)")
    print("=" * 80)
    print()
    
    # Initialize RAG system
    print("Initializing RAG system...")
    result = initialize_rag()
    print("✓ RAG system initialized")
    print()
    
    # Add sample documents
    print("Adding sample documents to knowledge base...")
    documents = [
        "AutoGen is a framework by Microsoft for building multi-agent AI systems.",
        "Agents in AutoGen can collaborate, use tools, and execute code automatically.",
        "GroupChat enables multiple agents to work together on complex tasks.",
        "UserProxyAgent represents the human user and can execute code.",
        "AssistantAgent uses LLMs to generate responses and make decisions.",
        "RAG (Retrieval Augmented Generation) enhances agents with external knowledge.",
        "Tool calling allows agents to use Python functions as capabilities.",
        "Nested chats enable complex conversation patterns and workflows."
    ]
    
    metadatas = [{"source": "autogen_docs", "index": i} for i in range(len(documents))]
    add_documents(documents, metadatas)
    print(f"✓ Added {len(documents)} documents")
    print()
    
    # Load configuration
    config = get_config()
    llm_config = config.get_llm_config()
    
    print("Creating RAG-enabled agent...")
    
    # Create agent with RAG capability
    rag_agent = autogen.AssistantAgent(
        name="RAGAgent",
        system_message="""You are an AI assistant with access to a knowledge base.
        
        When answering questions:
        1. Use search_documents() to find relevant information
        2. Base your answers on the retrieved documents
        3. Cite the information you use
        4. If information is not in the knowledge base, say so
        
        Available tool:
        - search_documents(query, n_results): Search the knowledge base""",
        llm_config=llm_config
    )
    
    # Register RAG tool
    rag_agent.register_function(
        function_map={"search_documents": search_documents}
    )
    
    user_proxy = autogen.UserProxyAgent(
        name="User",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=5
    )
    
    print("✓ RAG-enabled agent created")
    print()
    print("Testing RAG retrieval...")
    print("-" * 80)
    
    # Test RAG
    user_proxy.initiate_chat(
        rag_agent,
        message="What is AutoGen and what can agents do in it?"
    )
    
    print("-" * 80)
    print()
    print("✓ RAG demonstration complete!")


if __name__ == "__main__":
    main()
