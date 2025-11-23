import json
import os
from openai import OpenAI

class Director:
    def __init__(self, api_key=None, model="gpt-4o"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)
        else:
            self.client = None
            print("Warning: No OpenAI API key found. Using simulated director logic.")

    def direct(self, analysis_path, criteria="Create a high-energy viral video summary."):
        """
        Reads analysis data and decides on cuts.
        """
        with open(analysis_path, 'r') as f:
            data = json.load(f)

        if self.client:
            return self._ai_direct(data, criteria)
        else:
            return self._simulated_direct(data, criteria)

    def _ai_direct(self, data, criteria):
        """
        Uses an LLM to decide on cuts.
        """
        # Compress data for prompt to avoid token limits
        frames_summary = []
        for f in data["frames"]:
            frames_summary.append({
                "time": f["timestamp"],
                "faces": f["face_count"],
                "scores": f["clip_scores"]
            })

        system_prompt = (
            "You are a professional video editor and director trying to create a viral video. "
            "You will be given a list of video frames with their timestamps, detected face counts, and semantic scores (excitement, action, etc.). "
            "Your goal is to select the best segments to keep based on the user's criteria. "
            "Output a JSON object with a key 'cuts' containing a list of objects, each with 'start' (float) and 'end' (float) and 'reason' (string). "
            "Merge adjacent interesting frames into continuous segments."
        )

        user_prompt = f"Criteria: {criteria}\n\nVideo Data: {json.dumps(frames_summary)}"

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return self._simulated_direct(data, criteria)

    def _simulated_direct(self, data, criteria):
        """
        Fallback logic if no LLM is available.
        Selects frames with high 'excitement' or 'action' scores.
        """
        print("Running simulated director logic...")
        cuts = []

        # Simple algorithm: Keep any frame with 'excitement' > 0.7 or 'action' > 0.2
        # Then merge overlapping/nearby frames.

        interesting_frames = []
        for f in data["frames"]:
            scores = f["clip_scores"]
            if scores.get("excitement", 0) > 0.7 or scores.get("action", 0) > 0.2:
                interesting_frames.append(f["timestamp"])

        if not interesting_frames:
            return {"cuts": []}

        # Merge logic
        merged_cuts = []
        if interesting_frames:
            current_start = interesting_frames[0]
            current_end = interesting_frames[0]

            # Assume each frame represents a 1-second block (or whatever interval was used)
            # We need to know the interval. We can guess from the data.
            interval = 1.0
            if len(data["frames"]) > 1:
                interval = data["frames"][1]["timestamp"] - data["frames"][0]["timestamp"]

            for i in range(1, len(interesting_frames)):
                ts = interesting_frames[i]
                if ts <= current_end + interval + 0.1: # Allow small gap
                    current_end = ts
                else:
                    merged_cuts.append({"start": current_start, "end": current_end + interval, "reason": "High excitement score"})
                    current_start = ts
                    current_end = ts

            merged_cuts.append({"start": current_start, "end": current_end + interval, "reason": "High excitement score"})

        return {"cuts": merged_cuts}

if __name__ == "__main__":
    # Test with the generated json
    import sys
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
        director = Director()
        decisions = director.direct(json_file)
        print(json.dumps(decisions, indent=2))

        output_file = json_file.replace(".json", "_cuts.json")
        with open(output_file, "w") as f:
            json.dump(decisions, f, indent=2)
