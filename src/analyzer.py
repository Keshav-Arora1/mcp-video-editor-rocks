import cv2
import torch
import json
from PIL import Image
from ultralytics import YOLO
from transformers import CLIPProcessor, CLIPModel
from tqdm import tqdm
import os
import numpy as np

class VideoAnalyzer:
    def __init__(self, video_path, clip_model_name="openai/clip-vit-base-patch32", yolo_model_name="yolov8n.pt"):
        self.video_path = video_path
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {self.device}")

        # Initialize YOLO
        print(f"Loading YOLO model: {yolo_model_name}...")
        self.yolo = YOLO(yolo_model_name)

        # Initialize CLIP
        print(f"Loading CLIP model: {clip_model_name}...")
        self.clip_model = CLIPModel.from_pretrained(clip_model_name).to(self.device)
        self.clip_processor = CLIPProcessor.from_pretrained(clip_model_name)

    def analyze(self, interval_seconds=1.0, prompts=["excitement", "happy face", "action", "scenery"]):
        """
        Analyzes the video frame by frame (at intervals).

        Args:
            interval_seconds: How often to sample frames.
            prompts: List of text prompts for CLIP scoring.
        """
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {self.video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps

        frame_interval = int(fps * interval_seconds)

        results = {
            "video_path": self.video_path,
            "duration": duration,
            "fps": fps,
            "total_frames": total_frames,
            "frames": []
        }

        print(f"Starting analysis on {self.video_path} ({duration:.2f}s)...")

        for frame_idx in tqdm(range(0, total_frames, frame_interval)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if not ret:
                break

            timestamp = frame_idx / fps

            # Convert BGR (OpenCV) to RGB (PIL)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(rgb_frame)

            # YOLO Detection
            yolo_results = self.yolo(pil_image, verbose=False)[0]
            detections = []
            face_count = 0
            for box in yolo_results.boxes:
                cls_id = int(box.cls[0])
                label = self.yolo.names[cls_id]
                conf = float(box.conf[0])
                detections.append({"label": label, "confidence": conf})
                if label in ["person", "face"]: # YOLOv8n 'person' is common, faces might need a specific model but 'person' is a good proxy for now
                    face_count += 1

            # CLIP Scoring
            inputs = self.clip_processor(text=prompts, images=pil_image, return_tensors="pt", padding=True).to(self.device)
            with torch.no_grad():
                outputs = self.clip_model(**inputs)
                logits_per_image = outputs.logits_per_image  # this is the image-text similarity score
                probs = logits_per_image.softmax(dim=1) # softmax to get probabilities

            clip_scores = {prompt: float(probs[0][i]) for i, prompt in enumerate(prompts)}

            frame_data = {
                "frame_idx": frame_idx,
                "timestamp": timestamp,
                "detections": detections,
                "face_count": face_count, # Proxy using 'person' mostly for standard YOLO
                "clip_scores": clip_scores
            }
            results["frames"].append(frame_data)

        cap.release()
        return results

    def save_results(self, results, output_path):
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Analysis saved to {output_path}")

if __name__ == "__main__":
    # Simple test
    import sys
    if len(sys.argv) > 1:
        video_file = sys.argv[1]
        analyzer = VideoAnalyzer(video_file)
        res = analyzer.analyze()
        analyzer.save_results(res, video_file + ".json")
