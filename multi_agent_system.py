"""
Main Multi-Agent System Orchestration
Demonstrates all major AutoGen features in a comprehensive template.
"""

import autogen
from typing import Dict, Any, List, Optional
from pathlib import Path

from utils.config_loader import get_config
from utils.logger import setup_logger, get_logger
from agents import (
    create_orchestrator,
    create_researcher,
    create_analyst,
    create_coder,
    create_critic,
    create_user_proxy
)
from agents.orchestrator import create_custom_speaker_selection


class MultiAgentSystem:
    """
    Comprehensive multi-agent system demonstrating all AutoGen features.
    
    Features demonstrated:
    - Multiple agent types (AssistantAgent, UserProxyAgent)
    - Group chat with custom speaker selection
    - Tool/function calling
    - Code execution
    - Nested chats
    - Human-in-the-loop
    - State management
    - Logging and monitoring
    """
    
    def __init__(self, config_path: str = "config.json"):
        """
        Initialize the multi-agent system.
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = get_config(config_path)
        
        # Setup logger
        self.logger = setup_logger()
        self.logger.logger.info("Initializing Multi-Agent System")
        
        # Get configurations
        self.llm_config = self.config.get_llm_config()
        self.code_execution_config = self._prepare_code_execution_config()
        
        # Initialize agents
        self.agents = self._initialize_agents()
        
        # Initialize group chat
        self.group_chat = None
        self.group_chat_manager = None
        
        self.logger.logger.info("Multi-Agent System initialized successfully")
    
    def _prepare_code_execution_config(self) -> Dict[str, Any]:
        """Prepare code execution configuration."""
        code_config = self.config.get_code_execution_config()
        
        # Ensure work directory exists
        work_dir = Path(code_config.get('work_dir', './workspace'))
        work_dir.mkdir(parents=True, exist_ok=True)
        
        return {
            "work_dir": str(work_dir),
            "use_docker": code_config.get('use_docker', False),
            "timeout": code_config.get('timeout', 60),
            "last_n_messages": code_config.get('last_n_messages', 3)
        }
    
    def _initialize_agents(self) -> Dict[str, autogen.Agent]:
        """Initialize all agents."""
        self.logger.logger.info("Creating agents...")
        
        agents = {}
        
        # Create Orchestrator
        agents['Orchestrator'] = create_orchestrator(self.llm_config)
        self.logger.logger.info("Created Orchestrator agent")
        
        # Create Researcher
        agents['Researcher'] = create_researcher(self.llm_config)
        self.logger.logger.info("Created Researcher agent")
        
        # Create Analyst
        agents['Analyst'] = create_analyst(self.llm_config)
        self.logger.logger.info("Created Analyst agent")
        
        # Create Coder
        agents['Coder'] = create_coder(self.llm_config, self.code_execution_config)
        self.logger.logger.info("Created Coder agent")
        
        # Create Critic
        agents['Critic'] = create_critic(self.llm_config)
        self.logger.logger.info("Created Critic agent")
        
        # Create User Proxy
        agents['UserProxy'] = create_user_proxy(self.code_execution_config)
        self.logger.logger.info("Created UserProxy agent")
        
        return agents
    
    def setup_group_chat(
        self,
        max_round: int = 12,
        speaker_selection_method: str = "auto",
        allow_repeat_speaker: bool = True
    ):
        """
        Setup group chat with all agents.
        
        Args:
            max_round: Maximum number of conversation rounds
            speaker_selection_method: Method for selecting next speaker
            allow_repeat_speaker: Whether to allow the same agent to speak consecutively
        """
        self.logger.logger.info("Setting up group chat...")
        
        # Get all agents as a list
        agent_list = list(self.agents.values())
        
        # Create group chat
        self.group_chat = autogen.GroupChat(
            agents=agent_list,
            messages=[],
            max_round=max_round,
            speaker_selection_method=speaker_selection_method,
            allow_repeat_speaker=allow_repeat_speaker
        )
        
        # Add custom speaker selection if using auto method
        if speaker_selection_method == "auto":
            self.group_chat.select_speaker = create_custom_speaker_selection(self.agents)
        
        # Create group chat manager
        self.group_chat_manager = autogen.GroupChatManager(
            groupchat=self.group_chat,
            llm_config=self.llm_config
        )
        
        self.logger.logger.info(f"Group chat setup complete with {len(agent_list)} agents")
    
    def run_task(self, task: str, use_group_chat: bool = True) -> Dict[str, Any]:
        """
        Run a task using the multi-agent system.
        
        Args:
            task: Task description
            use_group_chat: Whether to use group chat (True) or two-agent chat (False)
            
        Returns:
            Dictionary with conversation results
        """
        self.logger.log_conversation_start(list(self.agents.keys()))
        self.logger.logger.info(f"Starting task: {task}")
        
        try:
            if use_group_chat:
                # Setup group chat if not already done
                if self.group_chat is None:
                    self.setup_group_chat()
                
                # Start group chat
                self.logger.logger.info("Initiating group chat...")
                chat_result = self.agents['UserProxy'].initiate_chat(
                    self.group_chat_manager,
                    message=task
                )
            else:
                # Two-agent conversation (UserProxy and Orchestrator)
                self.logger.logger.info("Initiating two-agent chat...")
                chat_result = self.agents['UserProxy'].initiate_chat(
                    self.agents['Orchestrator'],
                    message=task
                )
            
            self.logger.log_conversation_end("Task completed")
            
            return {
                "status": "success",
                "chat_history": chat_result.chat_history if hasattr(chat_result, 'chat_history') else [],
                "summary": chat_result.summary if hasattr(chat_result, 'summary') else "Task completed",
                "cost": chat_result.cost if hasattr(chat_result, 'cost') else None
            }
            
        except Exception as e:
            self.logger.logger.error(f"Error during task execution: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "message": "Task execution failed"
            }
    
    def run_sequential_chats(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Run sequential chats where each chat happens in order.
        
        This demonstrates AutoGen's sequential chat pattern.
        
        Args:
            tasks: List of task dictionaries with 'agent' and 'message' keys
            
        Returns:
            List of chat results
        """
        self.logger.logger.info(f"Starting sequential chats with {len(tasks)} tasks")
        
        results = []
        
        for i, task in enumerate(tasks):
            agent_name = task.get('agent', 'Orchestrator')
            message = task.get('message', '')
            
            self.logger.logger.info(f"Sequential chat {i+1}/{len(tasks)} with {agent_name}")
            
            try:
                agent = self.agents.get(agent_name)
                if not agent:
                    self.logger.logger.warning(f"Agent {agent_name} not found, using Orchestrator")
                    agent = self.agents['Orchestrator']
                
                chat_result = self.agents['UserProxy'].initiate_chat(
                    agent,
                    message=message,
                    max_turns=task.get('max_turns', 3)
                )
                
                results.append({
                    "status": "success",
                    "agent": agent_name,
                    "summary": chat_result.summary if hasattr(chat_result, 'summary') else "Completed"
                })
                
            except Exception as e:
                self.logger.logger.error(f"Error in sequential chat {i+1}: {str(e)}")
                results.append({
                    "status": "error",
                    "agent": agent_name,
                    "error": str(e)
                })
        
        return results
    
    def get_agent(self, name: str) -> Optional[autogen.Agent]:
        """Get an agent by name."""
        return self.agents.get(name)
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Get conversation history from group chat."""
        if self.group_chat:
            return self.group_chat.messages
        return []
    
    def reset_conversation(self):
        """Reset conversation history."""
        if self.group_chat:
            self.group_chat.messages = []
            self.logger.logger.info("Conversation history reset")
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get statistics about agents."""
        return {
            "total_agents": len(self.agents),
            "agent_names": list(self.agents.keys()),
            "group_chat_active": self.group_chat is not None,
            "message_count": len(self.group_chat.messages) if self.group_chat else 0
        }


def main():
    """Main function demonstrating the multi-agent system."""
    print("=" * 80)
    print("AutoGen Multi-Agent System - Comprehensive Template")
    print("=" * 80)
    print()
    
    # Initialize system
    print("Initializing multi-agent system...")
    system = MultiAgentSystem()
    
    print(f"✓ System initialized with {len(system.agents)} agents")
    print(f"  Agents: {', '.join(system.agents.keys())}")
    print()
    
    # Example task
    task = """
    Research the latest developments in multi-agent AI systems, analyze the key trends,
    and create a summary report with visualizations if applicable.
    """
    
    print("Task:")
    print(task)
    print()
    print("Starting multi-agent collaboration...")
    print("-" * 80)
    
    # Run task
    result = system.run_task(task, use_group_chat=True)
    
    print("-" * 80)
    print()
    
    if result['status'] == 'success':
        print("✓ Task completed successfully!")
        print(f"  Summary: {result.get('summary', 'N/A')}")
        print(f"  Messages exchanged: {len(result.get('chat_history', []))}")
        if result.get('cost'):
            print(f"  Cost: ${result['cost']}")
    else:
        print("✗ Task failed!")
        print(f"  Error: {result.get('error', 'Unknown error')}")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
