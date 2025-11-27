"""
Tool Calling Demo
Demonstrates function/tool calling capabilities.
"""

import autogen
import json
from utils.config_loader import get_config


# Define custom tools
def get_weather(city: str) -> str:
    """
    Get weather information for a city.
    
    Args:
        city: Name of the city
        
    Returns:
        Weather information as JSON string
    """
    # Simulated weather data
    weather_data = {
        "city": city,
        "temperature": 72,
        "condition": "Sunny",
        "humidity": 45,
        "wind_speed": 10
    }
    
    return json.dumps(weather_data, indent=2)


def calculate(expression: str) -> str:
    """
    Calculate a mathematical expression.
    
    Args:
        expression: Mathematical expression to evaluate
        
    Returns:
        Result of the calculation
    """
    try:
        result = eval(expression)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


def main():
    print("=" * 80)
    print("Example 3: Tool/Function Calling")
    print("=" * 80)
    print()
    
    # Load configuration
    config = get_config()
    llm_config = config.get_llm_config()
    
    print("Creating agent with tools...")
    
    # Create assistant with tools
    assistant = autogen.AssistantAgent(
        name="ToolUser",
        system_message="""You are an assistant with access to tools.
        
        Available tools:
        - get_weather(city): Get weather for a city
        - calculate(expression): Calculate math expressions
        
        Use these tools to answer user questions.""",
        llm_config=llm_config
    )
    
    # Register tools
    assistant.register_function(
        function_map={
            "get_weather": get_weather,
            "calculate": calculate
        }
    )
    
    user_proxy = autogen.UserProxyAgent(
        name="User",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=5
    )
    
    print("✓ Agent created with 2 tools")
    print("  - get_weather(city)")
    print("  - calculate(expression)")
    print()
    print("Starting conversation...")
    print("-" * 80)
    
    # Test tool calling
    user_proxy.initiate_chat(
        assistant,
        message="""Please help me with two things:
        1. What's the weather in New York?
        2. Calculate 15 * 23 + 100
        """
    )
    
    print("-" * 80)
    print()
    print("✓ Tool calling demonstration complete!")


if __name__ == "__main__":
    main()
