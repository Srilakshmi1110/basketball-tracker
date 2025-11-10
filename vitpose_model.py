# vitpose_model.py

import torch
import numpy as np
import cv2
from transformers import AutoImageProcessor, VitPoseForPoseEstimation

# Select your model ID (from Hugging Face Hub) – example:
MODEL_ID = "usyd-community/vitpose-base-simple"

# Load the image processor (for preparing inputs)
processor = AutoImageProcessor.from_pretrained(MODEL_ID, use_fast=True)

# Load the pose estimation model
model = VitPoseForPoseEstimation.from_pretrained(MODEL_ID)
model.eval()
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

def analyze_pose(frame: np.ndarray):
    """
    Run pose estimation on a single frame (OpenCV BGR format) 
    and return keypoints as a numpy array of shape (num_keypoints, 2).
    """
    # Convert BGR → RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Prepare input tensor
    inputs = processor(images=rgb, return_tensors="pt").to(device)

    # Perform inference
    with torch.no_grad():
        outputs = model(**inputs)

    # Post-process to extract keypoints
    # Depending on model version, you may call:
    results = processor.post_process_pose_estimation(outputs, target_sizes=[(rgb.shape[0], rgb.shape[1])])
    keypoints = results[0].keypoints.cpu().numpy()  # shape: (num_joints, 2)

    return keypoints

if __name__ == "__main__":
    # quick test (requires sample frame)
    test_frame = cv2.imread("media/sample_frame.jpg")
    if test_frame is None:
        print("⚠️ Could not load test frame.")
    else:
        kps = analyze_pose(test_frame)
        print("Keypoints shape:", kps.shape)
        print("First few keypoints:", kps[:5])
