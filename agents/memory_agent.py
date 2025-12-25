"""Memory agent integrating with Chroma for Project Mentor AI.

Stores and retrieves conversational memory using Chroma vector DB.
"""
from utils.helpers import tool, get_memory_client
from typing import Dict, List
import os


COLLECTION_NAME = "project_mentor_memory"


@tool
def memory_agent(action: str, payload: dict) -> Dict[str, object]:
    """Store or retrieve memories.

    Actions supported:
    - 'store' with payload {'user': str, 'message': str}
    - 'query' with payload {'query': str}

    Returns a dict with keys depending on action.
    """
    client = get_memory_client()
    if client is None:
        return {"error": "Chroma not available"}

    collection = client.get_or_create_collection(COLLECTION_NAME)

    if action == "store":
        user = payload.get("user", "unknown")
        message = payload.get("message", "")
        try:
            collection.add(documents=[message], metadatas=[{"user": user}], ids=[str(hash(message))])
            return {"result": "Stored"}
        except Exception as e:
            return {"error": str(e)}

    elif action == "query":
        q = payload.get("query", "")
        try:
            results = collection.query(query_texts=[q], n_results=5)
            messages = results.get("documents", [[]])[0]
            return {"results": messages}
        except Exception as e:
            return {"error": str(e)}

    else:
        return {"error": "unknown action"}
