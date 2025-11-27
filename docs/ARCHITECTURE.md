# System Architecture

This document describes the architecture of the AutoGen Multi-Agent System template.

## Overview

The system is built using a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────┐
│                  Streamlit UI Layer                      │
│              (User Interface & Visualization)            │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│              Multi-Agent Orchestration Layer             │
│         (Workflow Management & Coordination)             │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Agent Layer                           │
│    (Specialized Agents with Different Capabilities)     │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                    Tools Layer                           │
│        (Web Search, Data Processing, RAG, etc.)         │
└─────────────────────────────────────────────────────────┘
                           │
┌─────────────────────────────────────────────────────────┐
│                Infrastructure Layer                      │
│      (Config, Logging, State Management, Storage)       │
└─────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Streamlit UI Layer

**Purpose**: Provide interactive web interface for users

**Components**:
- `streamlit_app.py`: Main application
- Chat interface for user interaction
- Agent dashboard for monitoring
- Analytics and visualization
- Configuration panel

**Key Features**:
- Real-time conversation display
- Agent status monitoring
- File upload for RAG
- Conversation export
- System configuration

### 2. Multi-Agent Orchestration Layer

**Purpose**: Coordinate multi-agent workflows

**Components**:
- `multi_agent_system.py`: Main orchestration class
- Group chat management
- Sequential chat coordination
- State management
- Conversation history

**Key Features**:
- Dynamic agent selection
- Workflow orchestration
- Task delegation
- Result aggregation

### 3. Agent Layer

**Purpose**: Specialized AI agents for different tasks

**Agents**:

| Agent | File | Role | Capabilities |
|-------|------|------|-------------|
| Orchestrator | `agents/orchestrator.py` | Coordinator | Task delegation, workflow management |
| Researcher | `agents/researcher.py` | Information Gatherer | Web search, RAG, content extraction |
| Analyst | `agents/analyst.py` | Data Specialist | Analysis, visualization, insights |
| Coder | `agents/coder.py` | Programmer | Code generation, execution, debugging |
| Critic | `agents/critic.py` | Quality Reviewer | Review, feedback, quality assurance |
| UserProxy | `agents/user_proxy.py` | User Representative | Human interaction, code execution |

**Agent Architecture**:
```
┌──────────────────────────────┐
│         Agent                │
├──────────────────────────────┤
│ - Name                       │
│ - System Message             │
│ - LLM Config                 │
│ - Registered Tools           │
│ - Conversation History       │
├──────────────────────────────┤
│ Methods:                     │
│ - send_message()             │
│ - receive_message()          │
│ - execute_tool()             │
│ - generate_response()        │
└──────────────────────────────┘
```

### 4. Tools Layer

**Purpose**: Provide capabilities to agents

**Tool Categories**:

**Web Search Tools** (`tools/web_search.py`):
- `search_web()`: DuckDuckGo search
- `get_webpage_content()`: Content extraction
- `search_arxiv()`: Academic paper search

**Data Tools** (`tools/data_tools.py`):
- `save_to_file()`: File operations
- `read_from_file()`: File reading
- `analyze_data()`: Statistical analysis
- `create_visualization()`: Chart generation
- `save_to_database()`: Database operations
- `query_database()`: SQL queries

**RAG Tools** (`tools/rag_tools.py`):
- `initialize_rag()`: Setup vector database
- `add_documents()`: Add to knowledge base
- `search_documents()`: Semantic search
- `get_relevant_context()`: Context retrieval

**Tool Interface**:
```python
def tool_function(param1: type, param2: type = default) -> str:
    """
    Tool description for LLM.
    
    Args:
        param1: Description
        param2: Description
        
    Returns:
        JSON string with results
    """
    try:
        # Implementation
        return json.dumps({"status": "success", "data": result})
    except Exception as e:
        return json.dumps({"status": "error", "error": str(e)})
```

### 5. Infrastructure Layer

**Purpose**: Support services and utilities

**Components**:

**Configuration** (`utils/config_loader.py`):
- Load config from JSON
- Manage environment variables
- LLM configuration
- API key management

**Logging** (`utils/logger.py`):
- Structured logging
- Agent conversation logs
- Tool call tracking
- Error logging

**State Management**:
- Conversation history
- Checkpointing
- Session management
- Persistence

**Storage**:
- SQLite database for conversations
- ChromaDB for vector storage
- File system for workspace
- Logs directory

## Data Flow

### Typical Request Flow

```
1. User Input (Streamlit UI)
        ↓
2. MultiAgentSystem.run_task()
        ↓
3. UserProxy initiates chat with GroupChatManager
        ↓
4. GroupChatManager selects next speaker
        ↓
5. Selected Agent generates response
        ↓
6. Agent may call tools
        ↓
7. Tool executes and returns result
        ↓
8. Agent incorporates result into response
        ↓
9. Response sent to conversation
        ↓
10. Repeat steps 4-9 until task complete
        ↓
11. Results returned to UI
        ↓
12. Display to user
```

### Tool Calling Flow

```
1. Agent decides to use tool
        ↓
2. Generates tool call with parameters
        ↓
3. AutoGen extracts tool call
        ↓
4. Executes registered function
        ↓
5. Function returns result (JSON string)
        ↓
6. Result added to conversation
        ↓
7. Agent sees result and continues
```

### Code Execution Flow

```
1. Coder agent generates code
        ↓
2. Code wrapped in markdown code block
        ↓
3. UserProxy detects code block
        ↓
4. Code extracted and saved to workspace
        ↓
5. Code executed in subprocess
        ↓
6. Execution results captured
        ↓
7. Results returned to conversation
        ↓
8. Coder sees results and may iterate
```

## Configuration Management

### Configuration Hierarchy

```
1. config.json (Base configuration)
        ↓
2. .env file (Environment variables)
        ↓
3. Runtime overrides (Optional)
```

### Configuration Structure

```json
{
  "llm_config": {
    "provider": "github",
    "model": "gpt-4o",
    "temperature": 0.7
  },
  "agent_config": {
    "max_consecutive_auto_reply": 10,
    "code_execution_config": {...}
  },
  "group_chat_config": {
    "max_round": 12,
    "speaker_selection_method": "auto"
  },
  "rag_config": {...},
  "database": {...},
  "logging": {...}
}
```

## Security Considerations

### Code Execution
- Isolated workspace directory
- Timeout limits
- Resource restrictions
- Optional Docker isolation

### API Keys
- Stored in environment variables
- Never committed to version control
- Loaded at runtime only

### Input Validation
- All tool inputs validated
- SQL injection prevention
- Path traversal protection

### Logging
- Sensitive data redaction
- Secure log storage
- Access control

## Scalability

### Current Design
- Single-process execution
- Local state management
- File-based persistence

### Scaling Options

**Horizontal Scaling**:
- Distribute agents across processes
- Use message queue (Redis, RabbitMQ)
- Shared state storage (PostgreSQL)

**Vertical Scaling**:
- Increase compute resources
- Optimize LLM calls
- Cache frequent queries

**Performance Optimization**:
- Async execution
- Parallel tool calls
- Response caching
- Connection pooling

## Extension Points

### Adding New Agents
1. Create agent file in `agents/`
2. Implement creation function
3. Register in `multi_agent_system.py`
4. Update UI if needed

### Adding New Tools
1. Create tool file in `tools/`
2. Implement tool function
3. Register with agent
4. Update documentation

### Custom Conversation Patterns
1. Implement in `multi_agent_system.py`
2. Add to UI controls
3. Document usage

### New LLM Providers
1. Update `config_loader.py`
2. Add provider configuration
3. Test compatibility

## Technology Stack

### Core Framework
- **AutoGen**: Multi-agent orchestration
- **Python 3.9+**: Programming language

### LLM Integration
- **Azure AI Inference**: GitHub Models API
- **OpenAI Compatible**: Standard interface

### Data & Storage
- **ChromaDB**: Vector database for RAG
- **SQLite**: Relational database
- **Pandas**: Data processing

### UI & Visualization
- **Streamlit**: Web interface
- **Matplotlib/Seaborn**: Charts
- **Plotly**: Interactive visualizations

### Utilities
- **Sentence Transformers**: Text embeddings
- **BeautifulSoup**: Web scraping
- **Requests**: HTTP client

## Directory Structure

```
template-01/
├── agents/              # Agent implementations
│   ├── __init__.py
│   ├── orchestrator.py
│   ├── researcher.py
│   ├── analyst.py
│   ├── coder.py
│   ├── critic.py
│   └── user_proxy.py
├── tools/               # Custom tools
│   ├── __init__.py
│   ├── web_search.py
│   ├── data_tools.py
│   └── rag_tools.py
├── utils/               # Utilities
│   ├── __init__.py
│   ├── config_loader.py
│   └── logger.py
├── examples/            # Example scripts
├── docs/                # Documentation
├── data/                # Data storage
│   ├── chroma_db/      # Vector database
│   └── conversations.db # SQLite database
├── workspace/           # Code execution
├── logs/                # Log files
├── multi_agent_system.py # Main orchestration
├── streamlit_app.py     # Web interface
├── config.json          # Configuration
├── requirements.txt     # Dependencies
└── README.md           # Documentation
```

## Deployment Options

### Local Development
```bash
streamlit run streamlit_app.py
```

### Production Deployment

**Option 1: Streamlit Cloud**
- Push to GitHub
- Connect to Streamlit Cloud
- Configure secrets

**Option 2: Docker**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "streamlit_app.py"]
```

**Option 3: Cloud Platforms**
- AWS (EC2, ECS, Lambda)
- Azure (App Service, Container Instances)
- Google Cloud (Cloud Run, Compute Engine)

## Monitoring & Observability

### Logging
- Application logs in `logs/`
- Agent conversation logs
- Tool execution logs
- Error tracking

### Metrics
- Message count
- Agent activity
- Tool usage
- API costs

### Debugging
- Conversation history export
- Step-by-step execution logs
- Error stack traces
- State inspection

---

This architecture provides a solid foundation for building production-ready multi-agent systems while remaining flexible and extensible for custom requirements.
