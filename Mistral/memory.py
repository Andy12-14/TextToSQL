"""Memory management for conversation history."""
import json
import sys
from pathlib import Path
from typing import List, Dict, Any
from config import MEMORY_FILE


def load_memory() -> List[Dict[str, Any]]:
    """Load conversation history from JSON file.

    Returns:
        List of message dictionaries, empty list if file doesn't exist
    """
    if not MEMORY_FILE.exists():
        return []

    try:
        with open(MEMORY_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"Warning: Could not parse {MEMORY_FILE}, starting fresh", file=sys.stderr)
        return []
    except Exception as e:
        print(f"Warning: Error loading memory: {e}", file=sys.stderr)
        return []


def save_memory(messages: List[Dict[str, Any]]) -> None:
    """Save conversation history to JSON file.

    Args:
        messages: List of message dictionaries to save
    """
    try:
        with open(MEMORY_FILE, 'w') as f:
            json.dump(messages, f, indent=2)
    except Exception as e:
        print(f"Error saving memory: {e}", file=sys.stderr)


def get_memory_size_kb(messages: List[Dict[str, Any]]) -> float:
    """Calculate the size of conversation history in KB.

    Args:
        messages: List of message dictionaries

    Returns:
        Size in kilobytes
    """
    json_str = json.dumps(messages)
    size_bytes = len(json_str.encode('utf-8'))
    return size_bytes / 1024


