import argparse
import os
from src.analyzer import VideoAnalyzer
from src.director import Director
from src.editor import VideoEditor

def main():
    parser = argparse.ArgumentParser(description="Super Powerful Automatic Video Editor")
    parser.add_argument("video_path", help="Path to the input video file")
    parser.add_argument("--criteria", default="Create a viral high-energy summary.", help="Criteria for the AI director")
    parser.add_argument("--output", default="final_output.mp4", help="Path for the output video")
    parser.add_argument("--skip-analysis", action="store_true", help="Skip analysis if json already exists")

    args = parser.parse_args()

    video_path = args.video_path
    base_name = os.path.basename(video_path)
    analysis_file = f"{video_path}.json"
    cuts_file = f"{video_path}_cuts.json"
    output_file = args.output

    # 1. Analyze
    if not args.skip_analysis or not os.path.exists(analysis_file):
        print("=== Step 1: Analyzing Video (The Eyes) ===")
        analyzer = VideoAnalyzer(video_path)
        # You can customize prompts here if needed, or pass them via CLI in a future update
        analysis_results = analyzer.analyze()
        analyzer.save_results(analysis_results, analysis_file)
    else:
        print("=== Step 1: Analysis Skipped (Using cached data) ===")

    # 2. Direct
    print("=== Step 2: Directing Edits (The Brain) ===")
    director = Director()
    decisions = director.direct(analysis_file, criteria=args.criteria)

    # Save decisions for inspection
    with open(cuts_file, "w") as f:
        import json
        json.dump(decisions, f, indent=2)
    print(f"Decisions saved to {cuts_file}")

    # 3. Edit
    print("=== Step 3: Rendering Video (The Hands) ===")
    editor = VideoEditor()
    editor.edit(video_path, cuts_file, output_file)

    print(f"=== DONE. Video saved to {output_file} ===")

if __name__ == "__main__":
    main()
