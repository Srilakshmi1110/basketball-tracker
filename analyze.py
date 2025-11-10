import cv2
import numpy as np
import json
from vitpose_model import analyze_pose
from db_connect import get_connection

def process_media(video_path, player_name, user_id):
    """
    Processes a video file, extracts pose data, 
    and stores performance metrics into Oracle DB.
    """

    conn = get_connection()
    cursor = conn.cursor()

    # Get player_id
    cursor.execute(
        "SELECT player_id FROM PLAYER WHERE player_name=:1 AND user_id=:2",
        (player_name, user_id)
    )
    result = cursor.fetchone()
    if not result:
        cursor.close()
        conn.close()
        raise ValueError(f"Player '{player_name}' not found for this user")

    player_id = result[0]

    # Create session
    session_id_var = cursor.var(int)
    cursor.execute("""
        INSERT INTO PLAYER_SESSION (player_id, session_date)
        VALUES (:1, CURRENT_TIMESTAMP)
        RETURNING session_id INTO :2
    """, (player_id, session_id_var))
    session_id = session_id_var.getvalue()[0]

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError("Unable to open video file")

    frame_count = 0
    print(f"🎥 Processing video: {video_path}")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1

        keypoints = analyze_pose(frame)

        if len(keypoints) > 10:
            shoulder = keypoints[5]
            elbow = keypoints[7]
            wrist = keypoints[9]

            vec1 = elbow - shoulder
            vec2 = wrist - elbow
            cosine = np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
            angle = np.degrees(np.arccos(cosine))
            posture_score = max(0, 100 - abs(angle - 90))
            jump_height = np.random.uniform(10, 50)

            cursor.execute("""
                INSERT INTO POSEDATA (session_id, keypoints)
                VALUES (:1, :2)
            """, (session_id, json.dumps(keypoints.tolist())))

            cursor.execute("""
                INSERT INTO PERFORMANCEMETRICS (session_id, angle, posture_score, jump_height)
                VALUES (:1, :2, :3, :4)
            """, (session_id, float(angle), float(posture_score), float(jump_height)))

    cap.release()
    conn.commit()
    cursor.close()
    conn.close()
    print(f"✅ Processed {frame_count} frames for session {session_id}")
    return frame_count
    