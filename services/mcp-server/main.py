import requests
import json
import sys

# Configuration
RAG_API_URL = "http://localhost:8000"

def search_minutes(query: str, year: int = None):
    """
    Searches the Winkler & Stanley Council minutes for a given query.
    Returns quotes with citations.
    """
    payload = {
        "query": query,
        "limit": 5,
        "year_filter": year
    }
    
    try:
        response = requests.post(f"{RAG_API_URL}/search", json=payload)
        response.raise_for_status()
        results = response.json()
        
        if not results:
            return "No sources found in the indexed documents."
            
        formatted_output = "Found the following sources:\n\n"
        for i, res in enumerate(results):
            formatted_output += f"{i+1}. \"{res['text'][:200]}...\"\n"
            formatted_output += f"   Source: {res['source_file']}, Page {res['page_number']}\n\n"
            
        return formatted_output
    except Exception as e:
        return f"Error connecting to RAG system: {str(e)}"

def list_sources(year: int = None):
    """
    Lists available source documents. 
    (Placeholder: In a full implementation, this would query Qdrant for unique source filenames)
    """
    return "Functionality to list sources is not yet fully implemented in the API."

def get_page(source: str, page: int):
    """
    Retrieves full text of a page.
    (Placeholder: Requires separate storage of full text or re-extraction)
    """
    return "Full page retrieval not yet implemented."

# Minimal MCP Tool Dispatcher (for CLI interaction)
def handle_tool_call(tool_name, arguments):
    if tool_name == "search_minutes":
        return search_minutes(arguments.get("query"), arguments.get("year"))
    elif tool_name == "list_sources":
        return list_sources(arguments.get("year"))
    elif tool_name == "get_page":
        return get_page(arguments.get("source"), arguments.get("page"))
    else:
        return f"Unknown tool: {tool_name}"

if __name__ == "__main__":
    # Example usage for testing
    if len(sys.argv) > 1:
        tool = sys.argv[1]
        args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        print(handle_tool_call(tool, args))
    else:
        print("MCP Server ready. Usage: python main.py <tool_name> '<json_args>'")