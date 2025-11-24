import os
import tempfile
import streamlit as st
from utils import (
    download_video_to_file,
    extract_audio_from_video,
    transcribe_audio_openai,
    analyze_transcript
)

# Streamlit Page Config
st.set_page_config(page_title="Video Communication Analyzer", layout="centered")
st.title("🎥 Video Communication Analyzer")
st.write(
    "Paste a public video URL (YouTube or direct .mp4). "
    "The app will extract audio, transcribe speech, and provide communication insights."
)

# Read API Key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    st.warning("⚠️ OPENAI_API_KEY not found. Please set it in environment variables or Streamlit Secrets.")

# Input field
video_url = st.text_input("Video URL", placeholder="https://www.youtube.com/watch?v=...")

# Button Action
if st.button("Analyze"):

    if not video_url:
        st.error("Please enter a video URL.")
    else:
        # Step 1: Download Video
        with st.spinner("Downloading video..."):
            try:
                tmp_video = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
                video_path = download_video_to_file(video_url, tmp_video.name)
            except Exception as e:
                st.error(f"Failed to download video: {e}")
                st.stop()

        # Step 2: Extract Audio
        with st.spinner("Extracting audio..."):
            try:
                tmp_audio = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                audio_path = extract_audio_from_video(video_path, tmp_audio.name)
            except Exception as e:
                st.error(f"Failed to extract audio: {e}")
                st.stop()

        # Step 3: Transcribe Audio
        with st.spinner("Transcribing audio (this may take a moment)..."):
            try:
                transcript = transcribe_audio_openai(audio_path)
            except Exception as e:
                st.error(f"Transcription failed: {e}")
                st.stop()

        # Step 4: Analyze Transcript
        with st.spinner("Analyzing transcript..."):
            try:
                clarity_score, focus_sentence = analyze_transcript(transcript)
            except Exception as e:
                st.error(f"Analysis failed: {e}")
                st.stop()

        # Display Results
        st.subheader("Results")
        st.metric("Clarity Score", f"{clarity_score:.1f}%")
        st.write("**Communication Focus:**", focus_sentence)

        # Optional: Show transcript
        with st.expander("View Full Transcript"):
            st.write(transcript)

        st.success("Analysis complete! 🎉")
