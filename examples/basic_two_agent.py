"""
Basic Two-Agent Conversation Example
Demonstrates the simplest AutoGen pattern: two agents talking.
"""

import autogen
from utils.config_loader import get_config


def main():
    print("=" * 80)
    print("Example 1: Basic Two-Agent Conversation")
    print("=" * 80)
    print()
    
    # Load configuration
    config = get_config()
    llm_config = config.get_llm_config()
    
    print("Creating agents...")
    
    # Create assistant agent
    assistant = autogen.AssistantAgent(
        name="Assistant",
        system_message="""You are a helpful AI assistant. 
        Answer questions clearly and concisely.
        If you don't know something, say so.""",
        llm_config=llm_config
    )
    
    # Create user proxy agent
    user_proxy = autogen.UserProxyAgent(
        name="User",
        human_input_mode="TERMINATE",  # Ask before terminating
        max_consecutive_auto_reply=5,
        is_termination_msg=lambda x: x.get("content", "").rstrip().endswith("TERMINATE")
    )
    
    print("✓ Agents created")
    print()
    print("Starting conversation...")
    print("-" * 80)
    
    # Start conversation
    user_proxy.initiate_chat(
        assistant,
        message="Explain what AutoGen is in 3 sentences."
    )
    
    print("-" * 80)
    print()
    print("✓ Conversation complete!")


if __name__ == "__main__":
    main()
