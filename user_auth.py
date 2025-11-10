from db_connect import get_connection
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, email, password):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO USERS (username, email, password_hash)
            VALUES (:1, :2, :3)
        """, (username, email, hash_password(password)))
        conn.commit()
        return True
    except Exception as e:
        print("Registration error:", e)
        return False
    finally:
        cursor.close()
        conn.close()

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, password_hash FROM USERS WHERE username=:1
    """, (username,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row and row[1] == hash_password(password):
        return row[0]
    return None
