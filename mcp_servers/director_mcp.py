import json
import os
import sys
from mcp.server.fastmcp import FastMCP

# Add src to path so we can import existing logic
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.director import Director

# Create the MCP server
mcp = FastMCP("video-director")

@mcp.tool()
def direct_video(analysis_json_str: str, criteria: str) -> str:
    """
    Decides on video cuts based on analysis data and user criteria.
    Takes analysis JSON string and returns a cut list JSON string.
    """
    print(f"Directing video with criteria: {criteria}")
    try:
        # Director expects a file path or data.
        # We need to adapt src/director.py slightly or write a temporary file,
        # OR refactor Director to accept a dict.
        # Checking src/director.py: it reads from file in `direct`.
        # Let's modify Director to accept dict to be cleaner, or just write temp file here.

        # For now, let's parse the json and modify the Director class slightly or just rely on internal methods
        data = json.loads(analysis_json_str)

        director = Director()
        # We call the internal _ai_direct or _simulated_direct directly to avoid file I/O overhead
        # But Director.direct handles the choice.

        # Quick fix: We will monkeypatch or subclass if needed, but let's see if we can just pass the data
        # actually, let's update src/director.py to be more flexible in a separate step if needed.
        # For now, I'll use the internal methods which take 'data' (dict).

        if director.client:
            decisions = director._ai_direct(data, criteria)
        else:
            decisions = director._simulated_direct(data, criteria)

        return json.dumps(decisions)
    except Exception as e:
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    mcp.run()
