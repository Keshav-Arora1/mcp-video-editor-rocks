import json
import os
import sys
from mcp.server.fastmcp import FastMCP

# Add src to path so we can import existing logic
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.editor import VideoEditor

# Create the MCP server
mcp = FastMCP("video-editor")

@mcp.tool()
def render_video(video_path: str, cuts_json_str: str, output_path: str) -> str:
    """
    Renders the final video based on cuts.
    """
    print(f"Rendering video to {output_path}")
    try:
        # Write cuts to a temp file because VideoEditor expects a file path for cuts
        temp_cuts_file = f"{video_path}_temp_cuts.json"
        with open(temp_cuts_file, "w") as f:
            f.write(cuts_json_str)

        editor = VideoEditor()
        editor.edit(video_path, temp_cuts_file, output_path)

        # Clean up
        if os.path.exists(temp_cuts_file):
            os.remove(temp_cuts_file)

        return json.dumps({"status": "success", "output_path": output_path})
    except Exception as e:
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    mcp.run()
