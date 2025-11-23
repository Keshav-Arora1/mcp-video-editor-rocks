import json
import os
import sys
from mcp.server.fastmcp import FastMCP
import modal

# Add src to path so we can import existing logic
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.analyzer import VideoAnalyzer

# Create the MCP server
mcp = FastMCP("video-analyzer")

@mcp.tool()
def analyze_video(video_path: str, interval_seconds: float = 1.0) -> str:
    """
    Analyzes a video using YOLO and CLIP to detect objects and score semantics.
    Returns a JSON string with the analysis report.
    """
    print(f"Analyzing video: {video_path}")
    try:
        analyzer = VideoAnalyzer(video_path)
        results = analyzer.analyze(interval_seconds=interval_seconds)

        # We return the JSON string
        return json.dumps(results)
    except Exception as e:
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    mcp.run()
