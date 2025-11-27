"""
Streamlit Frontend for AutoGen Multi-Agent System
Interactive web interface for monitoring and controlling the multi-agent system.
"""

import streamlit as st
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
import pandas as pd

from multi_agent_system import MultiAgentSystem
from utils.logger import get_logger
from tools.rag_tools import initialize_rag, add_documents


# Page configuration
st.set_page_config(
    page_title="AutoGen Multi-Agent System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ddd;
        margin: 0.5rem 0;
    }
    .status-active {
        color: #28a745;
        font-weight: bold;
    }
    .status-inactive {
        color: #6c757d;
    }
    .message-user {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .message-agent {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
if 'system' not in st.session_state:
    st.session_state.system = None
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'task_running' not in st.session_state:
    st.session_state.task_running = False


def initialize_system():
    """Initialize the multi-agent system."""
    try:
        with st.spinner("Initializing multi-agent system..."):
            st.session_state.system = MultiAgentSystem()
            st.success("✓ System initialized successfully!")
            return True
    except Exception as e:
        st.error(f"Failed to initialize system: {str(e)}")
        return False


def display_agent_status(system: MultiAgentSystem):
    """Display status cards for all agents."""
    st.subheader("🤖 Agent Status")
    
    stats = system.get_agent_stats()
    
    cols = st.columns(3)
    
    agent_info = {
        "Orchestrator": {"icon": "🎯", "role": "Coordinator"},
        "Researcher": {"icon": "🔍", "role": "Information Gatherer"},
        "Analyst": {"icon": "📊", "role": "Data Analyst"},
        "Coder": {"icon": "💻", "role": "Code Generator"},
        "Critic": {"icon": "✅", "role": "Quality Reviewer"},
        "UserProxy": {"icon": "👤", "role": "User Representative"}
    }
    
    for i, (agent_name, info) in enumerate(agent_info.items()):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="agent-card">
                <h4>{info['icon']} {agent_name}</h4>
                <p><strong>Role:</strong> {info['role']}</p>
                <p class="status-active">● Active</p>
            </div>
            """, unsafe_allow_html=True)


def display_conversation_history():
    """Display conversation history."""
    st.subheader("💬 Conversation History")
    
    if not st.session_state.conversation_history:
        st.info("No conversations yet. Start a task to see the conversation!")
        return
    
    for msg in st.session_state.conversation_history:
        role = msg.get('role', 'unknown')
        content = msg.get('content', '')
        agent = msg.get('name', 'System')
        
        if role == 'user':
            st.markdown(f"""
            <div class="message-user">
                <strong>👤 User:</strong><br>
                {content}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="message-agent">
                <strong>🤖 {agent}:</strong><br>
                {content}
            </div>
            """, unsafe_allow_html=True)


def run_task(task: str, use_group_chat: bool = True):
    """Run a task using the multi-agent system."""
    st.session_state.task_running = True
    
    try:
        with st.spinner("🚀 Agents are working on your task..."):
            result = st.session_state.system.run_task(task, use_group_chat)
        
        if result['status'] == 'success':
            st.success("✓ Task completed successfully!")
            
            # Update conversation history
            chat_history = result.get('chat_history', [])
            st.session_state.conversation_history.extend(chat_history)
            
            # Display summary
            if result.get('summary'):
                st.info(f"**Summary:** {result['summary']}")
            
            # Display cost if available
            if result.get('cost'):
                st.metric("Cost", f"${result['cost']:.4f}")
        else:
            st.error(f"✗ Task failed: {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        st.error(f"Error running task: {str(e)}")
    
    finally:
        st.session_state.task_running = False


def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AutoGen Multi-Agent System</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # System initialization
        if st.session_state.system is None:
            if st.button("🚀 Initialize System", type="primary", use_container_width=True):
                initialize_system()
        else:
            st.success("✓ System Active")
            
            if st.button("🔄 Reset System", use_container_width=True):
                st.session_state.system = None
                st.session_state.conversation_history = []
                st.rerun()
        
        st.markdown("---")
        
        # Chat mode selection
        st.subheader("Chat Mode")
        use_group_chat = st.radio(
            "Select mode:",
            ["Group Chat", "Two-Agent Chat"],
            help="Group Chat: All agents collaborate. Two-Agent: User and Orchestrator only."
        )
        use_group_chat = (use_group_chat == "Group Chat")
        
        st.markdown("---")
        
        # System stats
        if st.session_state.system:
            st.subheader("📊 System Stats")
            stats = st.session_state.system.get_agent_stats()
            st.metric("Total Agents", stats['total_agents'])
            st.metric("Messages", stats['message_count'])
        
        st.markdown("---")
        
        # RAG initialization
        st.subheader("📚 Knowledge Base")
        if st.button("Initialize RAG", use_container_width=True):
            with st.spinner("Initializing RAG system..."):
                result = initialize_rag()
                result_dict = json.loads(result)
                if result_dict['status'] == 'success':
                    st.success("✓ RAG initialized!")
                else:
                    st.error(f"Failed: {result_dict.get('error')}")
        
        # Document upload
        uploaded_file = st.file_uploader("Upload Document", type=['txt', 'md', 'pdf'])
        if uploaded_file:
            content = uploaded_file.read().decode('utf-8')
            if st.button("Add to Knowledge Base"):
                with st.spinner("Adding document..."):
                    result = add_documents([content], [{"filename": uploaded_file.name}])
                    result_dict = json.loads(result)
                    if result_dict['status'] == 'success':
                        st.success("✓ Document added!")
                    else:
                        st.error(f"Failed: {result_dict.get('error')}")
        
        st.markdown("---")
        
        # Export conversation
        if st.session_state.conversation_history:
            if st.button("💾 Export Conversation", use_container_width=True):
                export_data = json.dumps(st.session_state.conversation_history, indent=2)
                st.download_button(
                    "Download JSON",
                    export_data,
                    file_name=f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    # Main content
    if st.session_state.system is None:
        st.info("👈 Please initialize the system using the sidebar to get started.")
        
        # Show example tasks
        st.subheader("📋 Example Tasks")
        
        examples = [
            "Research the latest developments in multi-agent AI systems and summarize the key findings.",
            "Analyze the following data: [1, 2, 3, 4, 5] and create a visualization.",
            "Write a Python function to calculate the Fibonacci sequence and test it.",
            "Search for information about AutoGen framework and create a summary report."
        ]
        
        for i, example in enumerate(examples, 1):
            st.markdown(f"**{i}.** {example}")
        
        return
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat Interface", "🤖 Agent Dashboard", "📊 Analytics"])
    
    with tab1:
        # Chat interface
        st.subheader("Task Input")
        
        # Task input
        task_input = st.text_area(
            "Enter your task:",
            height=100,
            placeholder="Describe what you want the agents to do..."
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            run_button = st.button(
                "🚀 Run Task",
                type="primary",
                disabled=st.session_state.task_running or not task_input,
                use_container_width=True
            )
        with col2:
            if st.button("🗑️ Clear History", use_container_width=True):
                st.session_state.conversation_history = []
                if st.session_state.system:
                    st.session_state.system.reset_conversation()
                st.rerun()
        
        if run_button and task_input:
            run_task(task_input, use_group_chat)
            st.rerun()
        
        st.markdown("---")
        
        # Display conversation
        display_conversation_history()
    
    with tab2:
        # Agent dashboard
        display_agent_status(st.session_state.system)
        
        st.markdown("---")
        
        # Agent details
        st.subheader("📋 Agent Details")
        
        selected_agent = st.selectbox(
            "Select an agent to view details:",
            list(st.session_state.system.agents.keys())
        )
        
        if selected_agent:
            agent = st.session_state.system.get_agent(selected_agent)
            
            st.markdown(f"**Name:** {agent.name}")
            st.markdown(f"**Description:** {agent.description if hasattr(agent, 'description') else 'N/A'}")
            
            with st.expander("System Message"):
                st.text(agent.system_message if hasattr(agent, 'system_message') else 'N/A')
    
    with tab3:
        # Analytics
        st.subheader("📊 Conversation Analytics")
        
        if st.session_state.conversation_history:
            # Message count by agent
            agent_messages = {}
            for msg in st.session_state.conversation_history:
                agent = msg.get('name', 'Unknown')
                agent_messages[agent] = agent_messages.get(agent, 0) + 1
            
            df = pd.DataFrame(list(agent_messages.items()), columns=['Agent', 'Messages'])
            st.bar_chart(df.set_index('Agent'))
            
            # Total messages
            st.metric("Total Messages", len(st.session_state.conversation_history))
            
            # Message details
            with st.expander("View All Messages"):
                st.json(st.session_state.conversation_history)
        else:
            st.info("No conversation data available yet.")


if __name__ == "__main__":
    main()
