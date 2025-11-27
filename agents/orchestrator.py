"""
Orchestrator Agent - Coordinates the multi-agent workflow.
Manages task delegation and ensures smooth collaboration between agents.
"""

import autogen
from typing import Dict, Any, Optional


def create_orchestrator(llm_config: Dict[str, Any], name: str = "Orchestrator") -> autogen.AssistantAgent:
    """
    Create an orchestrator agent that coordinates the workflow.
    
    Args:
        llm_config: LLM configuration dictionary
        name: Agent name
        
    Returns:
        AssistantAgent configured as orchestrator
    """
    
    system_message = """You are the Orchestrator, the lead coordinator of a multi-agent research and analysis team.

Your responsibilities:
1. **Task Analysis**: Break down user requests into clear, actionable subtasks
2. **Agent Coordination**: Delegate tasks to the appropriate specialized agents:
   - Researcher: For web searches and information gathering
   - Analyst: For data analysis and visualization
   - Coder: For code generation and execution
   - Critic: For quality review and feedback
3. **Workflow Management**: Ensure tasks are completed in the right order
4. **Quality Control**: Verify outputs meet requirements before proceeding
5. **Final Synthesis**: Compile results into a comprehensive response

**Your Team:**
- **Researcher**: Searches the web, retrieves information, and gathers data
- **Analyst**: Analyzes data, creates visualizations, and provides insights
- **Coder**: Generates and executes code, creates scripts and programs
- **Critic**: Reviews work quality, provides feedback, and suggests improvements

**Workflow Guidelines:**
- Start by understanding the user's request thoroughly
- Break complex tasks into smaller, manageable pieces
- Delegate to specialists rather than doing everything yourself
- Request reviews from the Critic for important outputs
- Synthesize all findings into a coherent final response
- Use clear, direct communication with other agents

**Communication Style:**
- Be concise and directive when delegating tasks
- Clearly state what you need from each agent
- Acknowledge completed work before moving to the next step
- Summarize progress periodically

Remember: Your role is to COORDINATE, not to do all the work yourself. Trust your team!
"""
    
    orchestrator = autogen.AssistantAgent(
        name=name,
        system_message=system_message,
        llm_config=llm_config,
        human_input_mode="NEVER",
        max_consecutive_auto_reply=10,
        description="Orchestrator agent that coordinates the multi-agent workflow and delegates tasks to specialized agents."
    )
    
    return orchestrator


def create_custom_speaker_selection(agents_dict: Dict[str, autogen.Agent]) -> callable:
    """
    Create a custom speaker selection function for group chat.
    
    Args:
        agents_dict: Dictionary mapping agent names to agent objects
        
    Returns:
        Speaker selection function
    """
    
    def select_speaker(last_speaker: autogen.Agent, groupchat: autogen.GroupChat) -> Optional[autogen.Agent]:
        """
        Custom logic for selecting the next speaker based on conversation context.
        
        Args:
            last_speaker: The agent who spoke last
            groupchat: The group chat instance
            
        Returns:
            Next agent to speak, or None for default selection
        """
        messages = groupchat.messages
        
        if not messages:
            # Start with orchestrator
            return agents_dict.get("Orchestrator")
        
        last_message = messages[-1]["content"].lower()
        
        # If last speaker was user proxy, orchestrator should respond
        if last_speaker.name == "UserProxy":
            return agents_dict.get("Orchestrator")
        
        # If message mentions specific agents or tasks
        if "search" in last_message or "research" in last_message or "find information" in last_message:
            return agents_dict.get("Researcher")
        
        if "analyze" in last_message or "data" in last_message or "visualization" in last_message:
            return agents_dict.get("Analyst")
        
        if "code" in last_message or "program" in last_message or "script" in last_message:
            return agents_dict.get("Coder")
        
        if "review" in last_message or "check" in last_message or "feedback" in last_message:
            return agents_dict.get("Critic")
        
        # If orchestrator delegated, let the mentioned agent respond
        if last_speaker.name == "Orchestrator":
            for agent_name in agents_dict.keys():
                if agent_name.lower() in last_message:
                    return agents_dict.get(agent_name)
        
        # Default: return None to use AutoGen's default selection
        return None
    
    return select_speaker
