# Customization Guide

This guide shows you how to adapt this AutoGen template for your own multi-agent system.

## Table of Contents

1. [Adding New Agents](#adding-new-agents)
2. [Creating Custom Tools](#creating-custom-tools)
3. [Modifying Conversation Flows](#modifying-conversation-flows)
4. [Integrating New LLM Providers](#integrating-new-llm-providers)
5. [Extending the Streamlit UI](#extending-the-streamlit-ui)
6. [Common Customization Patterns](#common-customization-patterns)

---

## Adding New Agents

### Step 1: Create Agent File

Create a new file in `agents/` directory:

```python
# agents/my_agent.py

import autogen
from typing import Dict, Any

def create_my_agent(llm_config: Dict[str, Any], name: str = "MyAgent") -> autogen.AssistantAgent:
    """
    Create your custom agent.
    
    Args:
        llm_config: LLM configuration
        name: Agent name
        
    Returns:
        Configured AssistantAgent
    """
    
    system_message = """You are [describe role].
    
    Your responsibilities:
    1. [Responsibility 1]
    2. [Responsibility 2]
    
    Your capabilities:
    - [Capability 1]
    - [Capability 2]
    
    [Add any specific instructions]
    """
    
    agent = autogen.AssistantAgent(
        name=name,
        system_message=system_message,
        llm_config=llm_config,
        description="Brief description for group chat"
    )
    
    return agent
```

### Step 2: Register Tools (if needed)

```python
from tools.my_tools import my_function

agent.register_function(
    function_map={"my_function": my_function}
)
```

### Step 3: Add to System

Update `agents/__init__.py`:

```python
from .my_agent import create_my_agent

__all__ = [
    # ... existing agents
    'create_my_agent',
]
```

Update `multi_agent_system.py`:

```python
from agents import create_my_agent

# In _initialize_agents method:
agents['MyAgent'] = create_my_agent(self.llm_config)
```

---

## Creating Custom Tools

### Step 1: Define Tool Function

Create file in `tools/` directory:

```python
# tools/my_tools.py

import json
from typing import Any, Dict

def my_custom_tool(param1: str, param2: int = 10) -> str:
    """
    Description of what this tool does.
    
    Args:
        param1: Description of param1
        param2: Description of param2 (default: 10)
        
    Returns:
        JSON string with results
    """
    try:
        # Your implementation here
        result = {
            "status": "success",
            "data": "your_data"
        }
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e)
        })
```

### Step 2: Create Tool Schema (Optional)

```python
MY_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "my_custom_tool",
        "description": "What this tool does",
        "parameters": {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Param description"
                },
                "param2": {
                    "type": "integer",
                    "description": "Param description",
                    "default": 10
                }
            },
            "required": ["param1"]
        }
    }
}
```

### Step 3: Register with Agent

```python
from tools.my_tools import my_custom_tool

agent.register_function(
    function_map={"my_custom_tool": my_custom_tool}
)
```

---

## Modifying Conversation Flows

### Custom Speaker Selection

```python
def my_speaker_selection(last_speaker, groupchat):
    """Custom logic for selecting next speaker."""
    messages = groupchat.messages
    
    if not messages:
        return my_first_agent
    
    last_message = messages[-1]["content"].lower()
    
    # Your custom logic
    if "keyword" in last_message:
        return specific_agent
    
    # Default
    return None
```

Apply to group chat:

```python
group_chat.select_speaker = my_speaker_selection
```

### Sequential Workflow

```python
def run_custom_workflow(self, task: str):
    """Custom sequential workflow."""
    
    # Step 1: Planning
    result1 = self.agents['Planner'].initiate_chat(
        self.agents['UserProxy'],
        message=f"Create a plan for: {task}",
        max_turns=2
    )
    
    # Step 2: Execution
    result2 = self.agents['Executor'].initiate_chat(
        self.agents['UserProxy'],
        message=f"Execute this plan: {result1.summary}",
        max_turns=5
    )
    
    # Step 3: Review
    result3 = self.agents['Reviewer'].initiate_chat(
        self.agents['UserProxy'],
        message=f"Review this work: {result2.summary}",
        max_turns=2
    )
    
    return result3
```

---

## Integrating New LLM Providers

### OpenAI

```python
llm_config = {
    "config_list": [{
        "model": "gpt-4",
        "api_key": os.getenv("OPENAI_API_KEY")
    }],
    "temperature": 0.7
}
```

### Azure OpenAI

```python
llm_config = {
    "config_list": [{
        "model": "gpt-4",
        "api_key": os.getenv("AZURE_OPENAI_API_KEY"),
        "base_url": os.getenv("AZURE_OPENAI_ENDPOINT"),
        "api_type": "azure",
        "api_version": "2024-02-01"
    }],
    "temperature": 0.7
}
```

### Anthropic Claude

```python
llm_config = {
    "config_list": [{
        "model": "claude-3-opus-20240229",
        "api_key": os.getenv("ANTHROPIC_API_KEY"),
        "base_url": "https://api.anthropic.com"
    }],
    "temperature": 0.7
}
```

### Local Models (Ollama)

```python
llm_config = {
    "config_list": [{
        "model": "llama2",
        "base_url": "http://localhost:11434/v1",
        "api_key": "dummy"  # Ollama doesn't need a key
    }],
    "temperature": 0.7
}
```

---

## Extending the Streamlit UI

### Add New Tab

In `streamlit_app.py`:

```python
tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Chat", 
    "🤖 Agents", 
    "📊 Analytics",
    "🔧 My Custom Tab"  # New tab
])

with tab4:
    st.subheader("My Custom Feature")
    # Your custom UI code here
```

### Add Custom Widget

```python
def my_custom_widget():
    """Custom Streamlit widget."""
    st.subheader("My Widget")
    
    user_input = st.text_input("Enter something:")
    
    if st.button("Process"):
        result = process_input(user_input)
        st.success(f"Result: {result}")

# Use in main app
my_custom_widget()
```

### Add Visualization

```python
import plotly.graph_objects as go

def create_custom_chart(data):
    """Create custom chart."""
    fig = go.Figure(data=[
        go.Bar(x=data['x'], y=data['y'])
    ])
    
    fig.update_layout(
        title="My Custom Chart",
        xaxis_title="X Axis",
        yaxis_title="Y Axis"
    )
    
    st.plotly_chart(fig)
```

---

## Common Customization Patterns

### Pattern 1: Domain-Specific System

For a customer support system:

```python
# Create specialized agents
ticket_analyzer = create_agent(
    "TicketAnalyzer",
    "Analyze customer support tickets and categorize issues"
)

solution_finder = create_agent(
    "SolutionFinder",
    "Find solutions from knowledge base"
)

response_writer = create_agent(
    "ResponseWriter",
    "Write professional customer responses"
)

# Custom workflow
def handle_ticket(ticket_text):
    # Analyze
    analysis = ticket_analyzer.chat(ticket_text)
    
    # Find solution
    solution = solution_finder.chat(analysis)
    
    # Write response
    response = response_writer.chat(solution)
    
    return response
```

### Pattern 2: Data Pipeline

For data processing:

```python
# Agents for each stage
data_validator = create_agent("Validator", "Validate data quality")
data_transformer = create_agent("Transformer", "Transform data")
data_analyzer = create_agent("Analyzer", "Analyze results")

# Pipeline
def process_data(data):
    validated = data_validator.process(data)
    transformed = data_transformer.process(validated)
    analyzed = data_analyzer.process(transformed)
    return analyzed
```

### Pattern 3: Research Assistant

For research tasks:

```python
# Research workflow
searcher = create_researcher()  # Web search
summarizer = create_summarizer()  # Summarize findings
fact_checker = create_fact_checker()  # Verify facts
report_writer = create_writer()  # Write report

def research_topic(topic):
    findings = searcher.search(topic)
    summary = summarizer.summarize(findings)
    verified = fact_checker.verify(summary)
    report = report_writer.write(verified)
    return report
```

---

## Tips for Customization

1. **Start Small**: Begin with one agent or tool
2. **Test Independently**: Test each component separately
3. **Iterate**: Refine system messages based on results
4. **Log Everything**: Use logging to debug issues
5. **Monitor Costs**: Track API usage and costs
6. **Version Control**: Use git to track changes
7. **Document**: Document your customizations

---

## Example: Complete Custom Agent

Here's a complete example of a custom agent for sentiment analysis:

```python
# agents/sentiment_analyzer.py

import autogen
from typing import Dict, Any
import json

def analyze_sentiment(text: str) -> str:
    """Analyze sentiment of text."""
    # Your sentiment analysis logic
    return json.dumps({
        "text": text,
        "sentiment": "positive",
        "score": 0.85
    })

def create_sentiment_analyzer(
    llm_config: Dict[str, Any],
    name: str = "SentimentAnalyzer"
) -> autogen.AssistantAgent:
    """Create sentiment analysis agent."""
    
    system_message = """You are a sentiment analysis specialist.
    
    Your capabilities:
    - Analyze sentiment of text using analyze_sentiment()
    - Provide detailed emotional analysis
    - Suggest improvements for negative sentiment
    
    Always explain your analysis clearly."""
    
    agent = autogen.AssistantAgent(
        name=name,
        system_message=system_message,
        llm_config=llm_config,
        description="Sentiment analysis specialist"
    )
    
    # Register tool
    agent.register_function(
        function_map={"analyze_sentiment": analyze_sentiment}
    )
    
    return agent
```

Use it:

```python
from agents.sentiment_analyzer import create_sentiment_analyzer

analyzer = create_sentiment_analyzer(llm_config)
result = analyzer.chat("Analyze: This product is amazing!")
```

---

## Next Steps

1. Review the example scripts in `examples/`
2. Study the existing agent implementations
3. Experiment with small changes
4. Build your custom system incrementally
5. Share your improvements!

**Happy customizing!** 🚀
