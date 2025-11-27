"""
Logging utilities for AutoGen multi-agent system.
Provides structured logging for agent conversations and system events.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


class AgentLogger:
    """Custom logger for multi-agent system."""
    
    def __init__(self, name: str, log_file: Optional[str] = None, level: str = "INFO"):
        """
        Initialize logger.
        
        Args:
            name: Logger name
            log_file: Optional log file path
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # Remove existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler (if specified)
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
    
    def log_agent_message(self, agent_name: str, message: str, message_type: str = "INFO"):
        """
        Log an agent message.
        
        Args:
            agent_name: Name of the agent
            message: Message content
            message_type: Type of message (INFO, WARNING, ERROR)
        """
        log_message = f"[{agent_name}] {message}"
        
        if message_type.upper() == "ERROR":
            self.logger.error(log_message)
        elif message_type.upper() == "WARNING":
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
    
    def log_conversation_start(self, participants: list):
        """Log the start of a conversation."""
        self.logger.info(f"=== Conversation Started ===")
        self.logger.info(f"Participants: {', '.join(participants)}")
        self.logger.info(f"Timestamp: {datetime.now().isoformat()}")
    
    def log_conversation_end(self, summary: Optional[str] = None):
        """Log the end of a conversation."""
        self.logger.info(f"=== Conversation Ended ===")
        if summary:
            self.logger.info(f"Summary: {summary}")
        self.logger.info(f"Timestamp: {datetime.now().isoformat()}")
    
    def log_tool_call(self, agent_name: str, tool_name: str, args: dict):
        """Log a tool/function call."""
        self.logger.info(f"[{agent_name}] Calling tool: {tool_name}")
        self.logger.debug(f"Tool arguments: {args}")
    
    def log_tool_result(self, agent_name: str, tool_name: str, result: any, success: bool = True):
        """Log a tool/function result."""
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"[{agent_name}] Tool {tool_name} - {status}")
        self.logger.debug(f"Tool result: {result}")
    
    def log_code_execution(self, agent_name: str, code: str, result: str, success: bool = True):
        """Log code execution."""
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"[{agent_name}] Code execution - {status}")
        self.logger.debug(f"Code:\n{code}")
        self.logger.debug(f"Result:\n{result}")
    
    def log_state_change(self, from_state: str, to_state: str, reason: Optional[str] = None):
        """Log a state transition."""
        msg = f"State transition: {from_state} -> {to_state}"
        if reason:
            msg += f" (Reason: {reason})"
        self.logger.info(msg)


# Global logger instance
_logger_instance: Optional[AgentLogger] = None


def setup_logger(name: str = "AutoGen", log_file: Optional[str] = None, level: str = "INFO") -> AgentLogger:
    """
    Setup global logger instance.
    
    Args:
        name: Logger name
        log_file: Optional log file path
        level: Logging level
        
    Returns:
        AgentLogger instance
    """
    global _logger_instance
    
    # Create logs directory if log_file is specified
    if log_file is None:
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / f"autogen_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    _logger_instance = AgentLogger(name, str(log_file), level)
    return _logger_instance


def get_logger() -> AgentLogger:
    """
    Get global logger instance.
    
    Returns:
        AgentLogger instance
    """
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = setup_logger()
    return _logger_instance
