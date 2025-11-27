"""
Group Chat Demo
Demonstrates multi-agent collaboration using GroupChat.
"""

import autogen
from utils.config_loader import get_config


def main():
    print("=" * 80)
    print("Example 2: Group Chat with Multiple Agents")
    print("=" * 80)
    print()
    
    # Load configuration
    config = get_config()
    llm_config = config.get_llm_config()
    
    print("Creating agents...")
    
    # Create multiple specialized agents
    planner = autogen.AssistantAgent(
        name="Planner",
        system_message="You are a planning specialist. Break down tasks into steps.",
        llm_config=llm_config,
        description="Planning specialist who breaks down complex tasks"
    )
    
    researcher = autogen.AssistantAgent(
        name="Researcher",
        system_message="You are a research specialist. Gather information and facts.",
        llm_config=llm_config,
        description="Research specialist who gathers information"
    )
    
    writer = autogen.AssistantAgent(
        name="Writer",
        system_message="You are a writing specialist. Create clear, engaging content.",
        llm_config=llm_config,
        description="Writing specialist who creates content"
    )
    
    user_proxy = autogen.UserProxyAgent(
        name="User",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=10,
        code_execution_config=False
    )
    
    print("✓ Created 4 agents: Planner, Researcher, Writer, User")
    print()
    
    # Create group chat
    print("Setting up group chat...")
    group_chat = autogen.GroupChat(
        agents=[planner, researcher, writer, user_proxy],
        messages=[],
        max_round=12,
        speaker_selection_method="auto"
    )
    
    manager = autogen.GroupChatManager(
        groupchat=group_chat,
        llm_config=llm_config
    )
    
    print("✓ Group chat configured")
    print()
    print("Starting collaborative task...")
    print("-" * 80)
    
    # Start group conversation
    user_proxy.initiate_chat(
        manager,
        message="""Create a brief article about the benefits of multi-agent AI systems.
        
        Planner: Create an outline
        Researcher: Add key facts
        Writer: Write the final article
        """
    )
    
    print("-" * 80)
    print()
    print("✓ Group collaboration complete!")
    print(f"  Total messages: {len(group_chat.messages)}")


if __name__ == "__main__":
    main()
