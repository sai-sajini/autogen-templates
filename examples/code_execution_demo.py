"""
Code Execution Demo
Demonstrates automatic code generation and execution.
"""

import autogen
from pathlib import Path
from utils.config_loader import get_config


def main():
    print("=" * 80)
    print("Example 4: Code Generation and Execution")
    print("=" * 80)
    print()
    
    # Load configuration
    config = get_config()
    llm_config = config.get_llm_config()
    
    # Ensure workspace exists
    workspace = Path("./workspace")
    workspace.mkdir(exist_ok=True)
    
    print("Creating agents...")
    
    # Create coder agent
    coder = autogen.AssistantAgent(
        name="Coder",
        system_message="""You are an expert Python programmer.
        
        When asked to solve a problem:
        1. Write clean, well-commented Python code
        2. Include error handling
        3. Test your code
        4. Explain what the code does
        
        Always put code in markdown code blocks with ```python""",
        llm_config=llm_config
    )
    
    # Create executor agent
    executor = autogen.UserProxyAgent(
        name="Executor",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=10,
        code_execution_config={
            "work_dir": str(workspace),
            "use_docker": False,
            "timeout": 60
        }
    )
    
    print("✓ Coder and Executor agents created")
    print(f"  Workspace: {workspace.absolute()}")
    print()
    print("Starting code generation task...")
    print("-" * 80)
    
    # Task: Generate and execute code
    executor.initiate_chat(
        coder,
        message="""Write a Python function to:
        1. Generate the first 10 Fibonacci numbers
        2. Calculate their sum
        3. Print both the sequence and the sum
        
        Then execute the code to verify it works."""
    )
    
    print("-" * 80)
    print()
    print("✓ Code generation and execution complete!")
    print(f"  Check {workspace} for generated files")


if __name__ == "__main__":
    main()
