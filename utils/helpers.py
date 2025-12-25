"""Helper utilities for Project Mentor AI.

This file provides:
- compatibility shim for a `@tool` decorator (tries to import Strands' decorator,
  otherwise provides a no-op decorator so the project is importable)
- simple safe calculator fallback
- wrappers for Bedrock (boto3) calls
- OpenSearch client helper

Fill AWS/OpenSearch credentials via environment variables; see README or
Docker run script for examples.
"""
from __future__ import annotations

import os
import json
import subprocess
import logging
from functools import wraps
from typing import Callable, Optional

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def get_tool_decorator():
    """Attempt to import a `tool` decorator from common Strands package names.

    If the real decorator is not available, return a no-op decorator so code
    remains importable for local testing.
    """
    candidates = [
        ("strands", "tool"),
        ("strands_agents", "tool"),
        ("strands.agents", "tool"),
        ("strands_agents.tools", "tool"),
    ]
    for module_name, attr in candidates:
        try:
            module = __import__(module_name, fromlist=[attr])
            tool = getattr(module, attr)
            logger.info("Using tool decorator from %s", module_name)
            return tool
        except Exception:
            continue

    # Fallback no-op decorator
    def tool(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        return wrapper

    logger.warning("Strands tool decorator not found; using no-op fallback.")
    return tool


tool = get_tool_decorator()


def safe_calculate(expression: str) -> str:
    """Evaluate a math expression in a constrained environment.

    This is a lightweight fallback if a designated `calculator` tool isn't
    available. It only allows simple arithmetic and math functions.
    """
    allowed_names = {
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
    }
    try:
        # Only allow digits, operators, parentheses, and math names
        code = compile(expression, "<string>", "eval")
        for name in code.co_names:
            if name not in allowed_names:
                raise NameError(f"Use of '{name}' not allowed in safe_calculate")
        result = eval(code, {"__builtins__": {}}, allowed_names)
        return str(result)
    except Exception as e:
        logger.exception("Calculator error")
        return f"Calculation error: {e}"


def run_python_repl(code: str) -> str:
    """Run a snippet of Python code and capture stdout/stderr.

    WARNING: This runs arbitrary code — only for trusted environments.
    """
    try:
        # Create a temporary subprocess to run python -c
        proc = subprocess.run(["python3", "-c", code], capture_output=True, text=True, timeout=10)
        out = proc.stdout.strip()
        err = proc.stderr.strip()
        if err:
            return f"ERROR:\n{err}"
        return out or "(no output)"
    except Exception as e:
        logger.exception("python_repl failed")
        return f"python_repl error: {e}"


def run_shell(command: str) -> str:
    """Run a shell command and return output.

    WARNING: This runs arbitrary shell commands — only for trusted environments.
    """
    try:
        proc = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=20)
        out = proc.stdout.strip()
        err = proc.stderr.strip()
        if proc.returncode != 0:
            return f"SHELL_ERROR:\n{err}"
        return out or "(no output)"
    except Exception as e:
        logger.exception("shell command failed")
        return f"shell error: {e}"


def call_local_llm(prompt: str, model_name: str = "gpt2") -> str:
    """Call a local LLM using transformers to generate a response for `prompt`.

    Uses a small open-source model for generation.
    """
    try:
        from transformers import pipeline
        generator = pipeline('text-generation', model=model_name)
        result = generator(prompt, max_length=100, num_return_sequences=1)
        return result[0]['generated_text']
    except Exception as e:
        logger.exception("Local LLM call failed")
        return f"LLM error: {e}"


def get_memory_client():
    """Create a Chroma client for memory storage."""
    try:
        import chromadb
        client = chromadb.PersistentClient(path="./chroma_db")
        return client
    except Exception as e:
        logger.exception("Failed to create Chroma client")
        return None
