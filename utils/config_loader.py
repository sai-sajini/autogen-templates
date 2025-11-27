"""
Configuration loader for AutoGen multi-agent system.
Handles loading configuration from config.json and environment variables.
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential

# Load environment variables
load_dotenv()


class ConfigLoader:
    """Manages configuration loading and LLM client initialization."""
    
    def __init__(self, config_path: str = "config.json"):
        """
        Initialize configuration loader.
        
        Args:
            config_path: Path to configuration JSON file
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self._validate_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def _validate_config(self):
        """Validate required configuration fields."""
        required_fields = ['llm_config', 'agent_config']
        for field in required_fields:
            if field not in self.config:
                raise ValueError(f"Missing required configuration field: {field}")
    
    def get_llm_config(self) -> Dict[str, Any]:
        """
        Get LLM configuration for AutoGen agents.
        
        Returns:
            Dictionary with LLM configuration including API key
        """
        llm_config = self.config['llm_config'].copy()
        
        # Get GitHub token from environment
        github_token = os.getenv('GITHUB_TOKEN')
        if not github_token:
            raise ValueError("GITHUB_TOKEN not found in environment variables")
        
        # Build AutoGen-compatible LLM config
        autogen_llm_config = {
            "config_list": [
                {
                    "model": llm_config.get('model', 'gpt-4o'),
                    "api_key": github_token,
                    "base_url": llm_config.get('endpoint', 'https://models.inference.ai.azure.com'),
                    "api_type": "azure",
                }
            ],
            "temperature": llm_config.get('temperature', 0.7),
            "timeout": llm_config.get('timeout', 60),
            "cache_seed": llm_config.get('cache_seed'),
        }
        
        return autogen_llm_config
    
    def get_azure_client(self) -> ChatCompletionsClient:
        """
        Create Azure AI Inference client for direct API calls.
        
        Returns:
            ChatCompletionsClient instance
        """
        llm_config = self.config['llm_config']
        github_token = os.getenv('GITHUB_TOKEN')
        
        if not github_token:
            raise ValueError("GITHUB_TOKEN not found in environment variables")
        
        endpoint = llm_config.get('endpoint', 'https://models.inference.ai.azure.com')
        
        client = ChatCompletionsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(github_token)
        )
        
        return client
    
    def get_agent_config(self) -> Dict[str, Any]:
        """Get agent configuration."""
        return self.config.get('agent_config', {})
    
    def get_group_chat_config(self) -> Dict[str, Any]:
        """Get group chat configuration."""
        return self.config.get('group_chat_config', {})
    
    def get_rag_config(self) -> Dict[str, Any]:
        """Get RAG configuration."""
        return self.config.get('rag_config', {})
    
    def get_database_config(self) -> Dict[str, Any]:
        """Get database configuration."""
        return self.config.get('database', {})
    
    def get_code_execution_config(self) -> Dict[str, Any]:
        """Get code execution configuration."""
        agent_config = self.get_agent_config()
        return agent_config.get('code_execution_config', {})
    
    def get_work_dir(self) -> Path:
        """Get working directory path."""
        work_dir = os.getenv('WORK_DIR', './workspace')
        path = Path(work_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    def get_data_dir(self) -> Path:
        """Get data directory path."""
        data_dir = os.getenv('DATA_DIR', './data')
        path = Path(data_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global configuration instance
_config_instance: Optional[ConfigLoader] = None


def get_config(config_path: str = "config.json") -> ConfigLoader:
    """
    Get global configuration instance (singleton pattern).
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        ConfigLoader instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigLoader(config_path)
    return _config_instance


def reload_config(config_path: str = "config.json") -> ConfigLoader:
    """
    Reload configuration from file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        New ConfigLoader instance
    """
    global _config_instance
    _config_instance = ConfigLoader(config_path)
    return _config_instance
