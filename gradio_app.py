import gradio as gr
import json
import os
import asyncio
from mcp_servers.video_analyzer_mcp import analyze_video
from mcp_servers.director_mcp import direct_video
from mcp_servers.editor_mcp import render_video

# Note: In a real MCP deployment, these would be remote calls.
# Here, we import the functions directly to simulate the agent calling tools.
# This demonstrates the flow without requiring 3 separate background processes in this demo env.

def agent_process(video_path, criteria):
    """
    Simulates the Agentic Flow:
    1. Agent decides to Analyze.
    2. Agent looks at Analysis, decides to Direct.
    3. Agent looks at Cuts, decides to Render.
    """
    yield "🤖 Agent: Starting process...\n"

    if not os.path.exists(video_path):
        yield f"❌ Error: Video file {video_path} not found."
        return

    # Step 1: Analyze
    yield "🤖 Agent: Deciding to use tool 'analyze_video'...\n"
    yield f"👁️  Running Video Analyzer on {video_path}...\n"
    try:
        analysis_json_str = analyze_video(video_path)
        analysis_data = json.loads(analysis_json_str)
        frames_count = len(analysis_data.get("frames", []))
        yield f"✅ Analysis Complete. Found {frames_count} frames.\n"
    except Exception as e:
        yield f"❌ Analysis Failed: {e}\n"
        return

    # Step 2: Direct
    yield "🤖 Agent: Analysis received. Deciding to use tool 'direct_video'...\n"
    yield f"🧠 Director thinking with criteria: '{criteria}'...\n"
    try:
        cuts_json_str = direct_video(analysis_json_str, criteria)
        cuts_data = json.loads(cuts_json_str)
        num_cuts = len(cuts_data.get("cuts", []))
        yield f"✅ Director made decisions. {num_cuts} segments selected.\n"
    except Exception as e:
        yield f"❌ Direction Failed: {e}\n"
        return

    # Step 3: Edit
    yield "🤖 Agent: Cuts received. Deciding to use tool 'render_video'...\n"
    output_path = f"edited_{os.path.basename(video_path)}"
    yield f"✂️  Editor rendering to {output_path}...\n"
    try:
        result_str = render_video(video_path, cuts_json_str, output_path)
        result = json.loads(result_str)
        if result.get("status") == "success":
             yield f"✅ Editing Complete!\n"
             yield result["output_path"] # Return path for video component
        else:
             yield f"❌ Editing Failed: {result}\n"
    except Exception as e:
        yield f"❌ Editing Failed: {e}\n"
        return

def run_gradio_interface(video_file, criteria):
    # Gradio passes the file object (temp path)
    # We accept prompts and run the generator
    # We need to handle the generator output to update the chatbot log and the video output

    logs = ""
    video_out = None

    # Since we want streaming updates, we use a generator
    for update in agent_process(video_file, criteria):
        if isinstance(update, str) and not update.endswith(".mp4") and not update.endswith(".mkv") and not update.endswith(".mov"):
            logs += update
            yield logs, None
        else:
            # It's the video path
            video_out = update
            yield logs, video_out

with gr.Blocks(title="MCP Video Agent") as demo:
    gr.Markdown("# 🤖 MCP VideoScalpel Agent")
    gr.Markdown("This agent uses **Model Context Protocol** tools to intelligently edit your videos.")

    with gr.Row():
        with gr.Column():
            video_input = gr.Video(label="Input Video")
            criteria_input = gr.Textbox(label="Editing Instructions", value="Create a viral high-energy summary.", placeholder="e.g. Keep only the funny parts")
            submit_btn = gr.Button("🚀 Run Agent", variant="primary")

        with gr.Column():
            log_output = gr.Textbox(label="Agent Thoughts & Tool Usage", lines=10, interactive=False)
            video_output = gr.Video(label="Final Edited Video")

    submit_btn.click(
        fn=run_gradio_interface,
        inputs=[video_input, criteria_input],
        outputs=[log_output, video_output]
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
