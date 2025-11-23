# MCP VideoScalpel

A "Winning MCP Hackathon" Project.

This project demonstrates an Agentic Video Editor using the Model Context Protocol (MCP). It decomposes the video editing pipeline into three distinct MCP servers that are orchestrated by an intelligent agent via a Gradio UI.

## Architecture

### 1. MCP Servers
The core logic is split into microservices-ready MCP tools:

*   **`mcp_servers/video_analyzer_mcp.py`**:
    *   **Tool**: `analyze_video(path)`
    *   **Tech**: YOLOv8 (Object Detection), CLIP (Semantic Scoring).
    *   **Role**: The "Eyes". Scans the video and produces a frame-by-frame semantic report.

*   **`mcp_servers/director_mcp.py`**:
    *   **Tool**: `direct_video(analysis_json, criteria)`
    *   **Tech**: LLM (GPT-4o via OpenAI) or Heuristic Fallback.
    *   **Role**: The "Brain". specific viral hooks and emotional beats to decide which segments to keep.

*   **`mcp_servers/editor_mcp.py`**:
    *   **Tool**: `render_video(path, cuts_json, output_path)`
    *   **Tech**: FFMPEG-Python.
    *   **Role**: The "Hands". Physically executes the cuts and stitches the final video.

### 2. The Agent (Gradio UI)
*   **`gradio_app.py`**: A sleek Gradio 6 interface.
*   **Agentic Flow**: The agent receives a user prompt (e.g., "Make a funny summary"), iteratively calls the MCP tools, and streams its "thoughts" to the user in real-time.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

**Run the Agent UI:**

```bash
python gradio_app.py
```
Open your browser to `http://localhost:7860`.

**Run individual MCP Servers (for debugging or direct connection):**

```bash
python mcp_servers/video_analyzer_mcp.py
```

## Features (Hackathon Checklist)
- [x] **MCP Servers**: 3 independent servers with defined tool schemas.
- [x] **Agentic Flow**: Linear but intelligent tool selection chain (`analyze` -> `direct` -> `edit`).
- [x] **Gradio UI**: Interactive chat-like interface for video editing.
- [x] **Multi-modal**: Handles video input and text instructions.

## Future Roadmap (V2/V3)
- **Modal Deployment**: Deploy each MCP server to the cloud for infinite scaling.
- **Blaxel Integration**: Use Asset Hunter MCP to find B-roll.
- **DeepSeek R1**: Switch the director brain to a reasoning model.
