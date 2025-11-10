from db_connect import get_connection
import json

def Player_Session(user_id, player_name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT player_id FROM PLAYER WHERE player_name=:1 AND user_id=:2",
        (player_name, user_id)
    )
    result = cursor.fetchone()
    if not result:
        cursor.close()
        conn.close()
        return []

    player_id = result[0]

    cursor.execute("""
        SELECT ps.session_id, ps.session_date,
               pm.angle, pm.posture_score, pm.jump_height,
               pd.keypoints
        FROM PLAYER_SESSION ps
        LEFT JOIN PERFORMANCEMETRICS pm ON ps.session_id = pm.session_id
        LEFT JOIN POSEDATA pd ON ps.session_id = pd.session_id
        WHERE ps.player_id = :1
        ORDER BY ps.session_date DESC
    """, (player_id,))

    sessions = []
    for row in cursor.fetchall():
        session_id, session_date, angle, posture_score, jump_height, keypoints_clob = row
        keypoints = json.loads(keypoints_clob.read()) if keypoints_clob else []
        sessions.append({
            "session_id": session_id,
            "session_date": session_date,
            "angle": angle,
            "posture_score": posture_score,
            "jump_height": jump_height,
            "keypoints": keypoints
        })

    cursor.close()
    conn.close()
    return sessions
