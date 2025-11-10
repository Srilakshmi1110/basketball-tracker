import streamlit as st
import os
from user_auth import register_user, login_user
from db_queries import Player_Session
from analyze import process_media
from db_connect import get_connection

st.set_page_config(page_title="🏀 AI Basketball Tracker", layout="wide")

# Session management
if "user_id" not in st.session_state:
    st.session_state.user_id = None

# --- LOGIN PAGE ---
def login_page():
    st.title("🏀 Basketball Performance Tracker")
    menu = ["Login", "Register"]
    choice = st.sidebar.radio("Menu", menu)

    if choice == "Login":
        st.subheader("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user_id = login_user(username, password)
            if user_id:
                st.session_state.user_id = user_id
                st.success("✅ Login successful!")
                st.experimental_rerun()
            else:
                st.error("❌ Invalid credentials.")

    elif choice == "Register":
        st.subheader("Create an Account")
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Register"):
            if register_user(username, email, password):
                st.success("✅ Account created! You can log in now.")
            else:
                st.error("❌ Registration failed (maybe username/email already exists).")

# --- MAIN DASHBOARD ---
def main_app():
    st.sidebar.title("Dashboard")
    menu = ["Upload Video", "View Sessions", "Logout"]
    choice = st.sidebar.radio("Select", menu)

    if choice == "Upload Video":
        st.header("🎥 Upload Player Video")
        player_name = st.text_input("Enter Player Name")
        uploaded_video = st.file_uploader("Upload Basketball Video", type=["mp4", "avi", "mov"])

        if uploaded_video and st.button("Process Video"):
            video_path = os.path.join("media", uploaded_video.name)
            with open(video_path, "wb") as f:
                f.write(uploaded_video.read())
            st.info("Processing video... please wait ⏳")
            frames_processed = process_media(video_path, player_name, st.session_state.user_id)
            st.success(f"✅ Video processed! Total frames: {frames_processed}")

    elif choice == "View Sessions":
        st.header("📊 Player Sessions & Metrics")
        player_name = st.text_input("Enter Player Name to View Sessions")
        if st.button("Show"):
            sessions = Player_Session(st.session_state.user_id, player_name)
            if sessions:
                st.dataframe(sessions)
            else:
                st.warning("No sessions found for this player.")

    elif choice == "Logout":
        st.session_state.user_id = None
        st.success("Logged out successfully!")
        st.experimental_rerun()

# --- APP ENTRY ---
if st.session_state.user_id:
    main_app()
else:
    login_page()
