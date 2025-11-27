# AutoGen Multi-Agent System Template

A comprehensive template demonstrating all major features of Microsoft's AutoGen framework for building multi-agent AI systems.

## 🌟 Features

This template showcases:

- **Multiple Agent Types**: Orchestrator, Researcher, Analyst, Coder, Critic, and User Proxy
- **Group Chat**: Multi-agent collaboration with custom speaker selection
- **Tool Calling**: Web search, data analysis, RAG, and more
- **Code Execution**: Automatic code generation and execution
- **RAG**: Document embedding and retrieval using ChromaDB
- **Human-in-the-Loop**: Approval workflows and interactive sessions
- **Nested Chats**: Complex conversation patterns
- **State Management**: Conversation persistence and recovery
- **Streamlit UI**: Interactive web interface
- **Comprehensive Logging**: Track all agent interactions

## 📋 Prerequisites

- Python 3.9 or higher
- GitHub Token (for GitHub AI Models)
- 4GB+ RAM recommended

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download this template
cd template-01

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add your GitHub token:

```env
GITHUB_TOKEN=your_github_token_here
```

### 3. Run the System

**Option A: Streamlit Web Interface (Recommended)**

```bash
streamlit run streamlit_app.py
```

Then open your browser to `http://localhost:8501`

**Option B: Command Line**

```bash
python multi_agent_system.py
```

**Option C: Run Examples**

```bash
python examples/basic_two_agent.py
python examples/group_chat_demo.py
python examples/tool_calling_demo.py
```

## 📁 Project Structure

```
template-01/
├── agents/                 # Agent implementations
│   ├── orchestrator.py    # Coordinator agent
│   ├── researcher.py      # Research agent with web search
│   ├── analyst.py         # Data analysis agent
│   ├── coder.py          # Code generation agent
│   ├── critic.py         # Quality review agent
│   └── user_proxy.py     # User representative agent
├── tools/                 # Custom tools for agents
│   ├── web_search.py     # Web search functionality
│   ├── data_tools.py     # Data processing and visualization
│   └── rag_tools.py      # RAG implementation
├── utils/                 # Utility modules
│   ├── config_loader.py  # Configuration management
│   └── logger.py         # Logging utilities
├── examples/             # Example scripts
├── docs/                 # Documentation
│   ├── AUTOGEN_GUIDE.md # Complete AutoGen guide
│   ├── ARCHITECTURE.md   # System architecture
│   └── CUSTOMIZATION_GUIDE.md
├── data/                 # Data storage
├── workspace/            # Code execution workspace
├── logs/                 # Log files
├── multi_agent_system.py # Main orchestration
├── streamlit_app.py      # Web interface
├── config.json           # Configuration file
├── requirements.txt      # Dependencies
└── README.md            # This file
```

## 🎯 Usage Examples

### Example 1: Research Task

```python
from multi_agent_system import MultiAgentSystem

system = MultiAgentSystem()
result = system.run_task(
    "Research the latest AI developments and create a summary",
    use_group_chat=True
)
```

### Example 2: Data Analysis

```python
task = """
Analyze this data: [{"name": "A", "value": 10}, {"name": "B", "value": 20}]
Create a visualization and provide insights.
"""
result = system.run_task(task)
```

### Example 3: Code Generation

```python
task = "Write a Python function to calculate prime numbers up to n and test it with n=20"
result = system.run_task(task)
```

## 🔧 Configuration

Edit `config.json` to customize:

- **LLM Settings**: Model, temperature, max tokens
- **Agent Behavior**: Max rounds, auto-reply settings
- **Code Execution**: Work directory, timeout
- **RAG Settings**: Chunk size, embedding model
- **Logging**: Log level and format

## 📚 Documentation

- **[Complete AutoGen Guide](docs/AUTOGEN_GUIDE.md)**: Everything you need to know about building multi-agent systems
- **[Architecture](docs/ARCHITECTURE.md)**: System design and component details
- **[Customization Guide](docs/CUSTOMIZATION_GUIDE.md)**: How to adapt this template for your needs

## 🤝 Agent Roles

| Agent | Role | Capabilities |
|-------|------|-------------|
| **Orchestrator** | Coordinator | Task delegation, workflow management |
| **Researcher** | Information Gatherer | Web search, content extraction, RAG |
| **Analyst** | Data Specialist | Data analysis, visualization, insights |
| **Coder** | Programmer | Code generation, execution, debugging |
| **Critic** | Quality Reviewer | Review work, provide feedback |
| **UserProxy** | User Representative | Human interaction, code execution |

## 🛠️ Customization

To create your own multi-agent system:

1. **Define Your Agents**: Modify agents in `agents/` directory
2. **Add Custom Tools**: Create new tools in `tools/` directory
3. **Adjust Workflow**: Modify `multi_agent_system.py` orchestration
4. **Update UI**: Customize `streamlit_app.py` interface
5. **Configure**: Update `config.json` for your use case

See [Customization Guide](docs/CUSTOMIZATION_GUIDE.md) for details.

## 📊 Features Demonstrated

### AutoGen Core Features
- ✅ AssistantAgent
- ✅ UserProxyAgent
- ✅ GroupChat & GroupChatManager
- ✅ Custom speaker selection
- ✅ Function/tool calling
- ✅ Code execution (local)
- ✅ Nested chats
- ✅ Sequential chats
- ✅ Human-in-the-loop
- ✅ Conversation state management
- ✅ Message logging
- ✅ Termination conditions

### Extensions & Integrations
- ✅ GitHub AI Models (Azure Inference)
- ✅ ChromaDB for RAG
- ✅ Web search (DuckDuckGo)
- ✅ Data analysis (Pandas)
- ✅ Visualization (Matplotlib/Seaborn)
- ✅ SQLite database
- ✅ Streamlit UI

## 🐛 Troubleshooting

**Issue**: `GITHUB_TOKEN not found`
- **Solution**: Ensure `.env` file exists with your GitHub token

**Issue**: Import errors
- **Solution**: Run `pip install -r requirements.txt`

**Issue**: Code execution fails
- **Solution**: Check `workspace/` directory permissions

**Issue**: RAG initialization fails
- **Solution**: Ensure `data/` directory exists and is writable

## 📝 License

This template is provided as-is for educational and development purposes.

## 🙏 Acknowledgments

Built with:
- [Microsoft AutoGen](https://github.com/microsoft/autogen)
- [Streamlit](https://streamlit.io/)
- [ChromaDB](https://www.trychroma.com/)
- [GitHub AI Models](https://github.com/marketplace/models)

## 📧 Support

For issues and questions:
1. Check the [documentation](docs/)
2. Review [example scripts](examples/)
3. See AutoGen [official docs](https://microsoft.github.io/autogen/)

---

**Ready to build your own multi-agent system? Start by exploring the code and running the examples!** 🚀
