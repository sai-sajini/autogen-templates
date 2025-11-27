"""
Data processing and analysis tools for AutoGen agents.
Provides functions for file I/O, data analysis, visualization, and database operations.
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime


def save_to_file(content: str, filename: str, directory: str = "./workspace") -> str:
    """
    Save content to a file.
    
    Args:
        content: Content to save
        filename: Name of the file
        directory: Directory to save the file (default: ./workspace)
        
    Returns:
        JSON string with operation status and file path
    """
    try:
        dir_path = Path(directory)
        dir_path.mkdir(parents=True, exist_ok=True)
        
        file_path = dir_path / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return json.dumps({
            "status": "success",
            "message": f"Content saved successfully",
            "file_path": str(file_path),
            "size_bytes": len(content)
        })
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to save file"
        })


def read_from_file(filename: str, directory: str = "./workspace") -> str:
    """
    Read content from a file.
    
    Args:
        filename: Name of the file to read
        directory: Directory containing the file (default: ./workspace)
        
    Returns:
        JSON string with file content
    """
    try:
        file_path = Path(directory) / filename
        
        if not file_path.exists():
            return json.dumps({
                "status": "error",
                "message": f"File not found: {filename}"
            })
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return json.dumps({
            "status": "success",
            "filename": filename,
            "content": content,
            "size_bytes": len(content)
        })
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to read file"
        })


def analyze_data(data: Union[str, List[Dict]], analysis_type: str = "summary") -> str:
    """
    Analyze data and return statistical summary.
    
    Args:
        data: Data to analyze (JSON string or list of dictionaries)
        analysis_type: Type of analysis - 'summary', 'describe', 'correlation'
        
    Returns:
        JSON string with analysis results
    """
    try:
        # Parse data if it's a string
        if isinstance(data, str):
            data = json.loads(data)
        
        # Convert to DataFrame
        df = pd.DataFrame(data)
        
        result = {
            "status": "success",
            "analysis_type": analysis_type,
            "shape": {"rows": len(df), "columns": len(df.columns)},
            "columns": list(df.columns)
        }
        
        if analysis_type == "summary":
            result["summary"] = {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "column_types": df.dtypes.astype(str).to_dict(),
                "missing_values": df.isnull().sum().to_dict()
            }
            
        elif analysis_type == "describe":
            # Get statistical description
            desc = df.describe(include='all').to_dict()
            result["statistics"] = desc
            
        elif analysis_type == "correlation":
            # Calculate correlation for numeric columns
            numeric_df = df.select_dtypes(include=['number'])
            if not numeric_df.empty:
                corr = numeric_df.corr().to_dict()
                result["correlation"] = corr
            else:
                result["message"] = "No numeric columns found for correlation"
        
        return json.dumps(result, indent=2, default=str)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to analyze data"
        })


def create_visualization(
    data: Union[str, List[Dict]], 
    chart_type: str = "bar",
    x_column: Optional[str] = None,
    y_column: Optional[str] = None,
    title: str = "Data Visualization",
    filename: str = "chart.png",
    directory: str = "./workspace"
) -> str:
    """
    Create a data visualization and save as image.
    
    Args:
        data: Data to visualize (JSON string or list of dictionaries)
        chart_type: Type of chart - 'bar', 'line', 'scatter', 'histogram', 'pie'
        x_column: Column name for x-axis
        y_column: Column name for y-axis
        title: Chart title
        filename: Output filename
        directory: Directory to save the chart
        
    Returns:
        JSON string with operation status and file path
    """
    try:
        # Parse data if it's a string
        if isinstance(data, str):
            data = json.loads(data)
        
        df = pd.DataFrame(data)
        
        # Create figure
        plt.figure(figsize=(10, 6))
        sns.set_style("whitegrid")
        
        if chart_type == "bar":
            if x_column and y_column:
                plt.bar(df[x_column], df[y_column])
                plt.xlabel(x_column)
                plt.ylabel(y_column)
            else:
                df.plot(kind='bar')
                
        elif chart_type == "line":
            if x_column and y_column:
                plt.plot(df[x_column], df[y_column], marker='o')
                plt.xlabel(x_column)
                plt.ylabel(y_column)
            else:
                df.plot(kind='line')
                
        elif chart_type == "scatter":
            if x_column and y_column:
                plt.scatter(df[x_column], df[y_column])
                plt.xlabel(x_column)
                plt.ylabel(y_column)
                
        elif chart_type == "histogram":
            column = y_column or x_column or df.columns[0]
            plt.hist(df[column], bins=20, edgecolor='black')
            plt.xlabel(column)
            plt.ylabel("Frequency")
            
        elif chart_type == "pie":
            column = y_column or x_column or df.columns[0]
            df[column].value_counts().plot(kind='pie', autopct='%1.1f%%')
        
        plt.title(title)
        plt.tight_layout()
        
        # Save figure
        dir_path = Path(directory)
        dir_path.mkdir(parents=True, exist_ok=True)
        file_path = dir_path / filename
        
        plt.savefig(file_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return json.dumps({
            "status": "success",
            "message": "Visualization created successfully",
            "file_path": str(file_path),
            "chart_type": chart_type
        })
        
    except Exception as e:
        plt.close()
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to create visualization"
        })


def save_to_database(data: Union[str, List[Dict]], table_name: str, db_path: str = "./data/conversations.db") -> str:
    """
    Save data to SQLite database.
    
    Args:
        data: Data to save (JSON string or list of dictionaries)
        table_name: Name of the database table
        db_path: Path to SQLite database file
        
    Returns:
        JSON string with operation status
    """
    try:
        # Parse data if it's a string
        if isinstance(data, str):
            data = json.loads(data)
        
        # Ensure database directory exists
        db_file = Path(db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert to DataFrame
        df = pd.DataFrame(data)
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        
        # Save to database
        df.to_sql(table_name, conn, if_exists='append', index=False)
        
        conn.close()
        
        return json.dumps({
            "status": "success",
            "message": f"Data saved to table '{table_name}'",
            "rows_inserted": len(df),
            "database": db_path
        })
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to save to database"
        })


def query_database(query: str, db_path: str = "./data/conversations.db") -> str:
    """
    Execute SQL query on SQLite database.
    
    Args:
        query: SQL query to execute
        db_path: Path to SQLite database file
        
    Returns:
        JSON string with query results
    """
    try:
        db_file = Path(db_path)
        
        if not db_file.exists():
            return json.dumps({
                "status": "error",
                "message": f"Database not found: {db_path}"
            })
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        
        # Execute query
        df = pd.read_sql_query(query, conn)
        
        conn.close()
        
        # Convert to JSON
        results = df.to_dict(orient='records')
        
        return json.dumps({
            "status": "success",
            "query": query,
            "row_count": len(results),
            "results": results
        }, indent=2, default=str)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to execute query"
        })


# Tool definitions for AutoGen function calling
DATA_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "save_to_file",
            "description": "Save content to a file in the workspace directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {"type": "string", "description": "Content to save"},
                    "filename": {"type": "string", "description": "Name of the file"},
                    "directory": {"type": "string", "description": "Directory path", "default": "./workspace"}
                },
                "required": ["content", "filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_data",
            "description": "Analyze data and return statistical summary. Supports summary, describe, and correlation analysis.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {"type": "string", "description": "JSON string of data to analyze"},
                    "analysis_type": {"type": "string", "description": "Type: summary, describe, or correlation", "default": "summary"}
                },
                "required": ["data"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_visualization",
            "description": "Create a data visualization chart and save as PNG image.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {"type": "string", "description": "JSON string of data"},
                    "chart_type": {"type": "string", "description": "Chart type: bar, line, scatter, histogram, pie"},
                    "x_column": {"type": "string", "description": "Column for x-axis"},
                    "y_column": {"type": "string", "description": "Column for y-axis"},
                    "title": {"type": "string", "description": "Chart title"},
                    "filename": {"type": "string", "description": "Output filename", "default": "chart.png"}
                },
                "required": ["data", "chart_type"]
            }
        }
    }
]
