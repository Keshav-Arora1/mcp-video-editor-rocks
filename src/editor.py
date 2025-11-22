import ffmpeg
import json
import os

class VideoEditor:
    def __init__(self):
        pass

    def edit(self, video_path, cuts_path, output_path):
        """
        Cuts and stitches the video based on the cuts list.
        """
        with open(cuts_path, 'r') as f:
            data = json.load(f)
            cuts = data.get("cuts", [])

        if not cuts:
            print("No cuts found. Copying original video.")
            # fallback: just copy
            stream = ffmpeg.input(video_path)
            stream = ffmpeg.output(stream, output_path)
            ffmpeg.run(stream, overwrite_output=True)
            return

        print(f"Editing {video_path} with {len(cuts)} segments...")

        streams = []
        for cut in cuts:
            start = cut["start"]
            end = cut["end"]
            duration = end - start
            if duration <= 0:
                continue

            # Create a stream for this segment
            # We explicitly set start and duration to avoid issues
            segment = ffmpeg.input(video_path, ss=start, t=duration)
            streams.append(segment)

        if not streams:
            print("No valid segments created.")
            return

        # Concatenate streams
        # We need to map [v] and [a] if audio exists, but let's assume video only for MVP simplicity or standard concat
        # ffmpeg-python concat operator works well

        # Check if video has audio first?
        # For robustness, we usually separate video and audio, concat them, then merge.
        # But ffmpeg.concat(..., v=1, a=1) usually works if input has audio.
        # If input has NO audio, a=1 will fail.
        # Let's check probe.

        try:
            probe = ffmpeg.probe(video_path)
            has_audio = any(stream['codec_type'] == 'audio' for stream in probe['streams'])
        except ffmpeg.Error as e:
            print(f"Error probing video: {e}")
            has_audio = False # Assume false on error

        if len(streams) == 1:
            joined = streams[0]
        else:
            joined = ffmpeg.concat(*streams, v=1, a=1 if has_audio else 0)

        output = ffmpeg.output(joined, output_path)

        try:
            ffmpeg.run(output, overwrite_output=True)
            print(f"Video saved to {output_path}")
        except ffmpeg.Error as e:
            print(f"FFMPEG Error: {e.stderr.decode('utf8')}")
            raise

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 3:
        video_file = sys.argv[1]
        cuts_file = sys.argv[2]
        output_file = sys.argv[3]

        editor = VideoEditor()
        editor.edit(video_file, cuts_file, output_file)
    else:
        print("Usage: python src/editor.py <video> <cuts_json> <output>")
