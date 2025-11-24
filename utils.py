import os
import requests
from pytube import YouTube
from moviepy.video.io.VideoFileClip import VideoFileClip
from openai import OpenAI

# Load API key using new OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def download_video_to_file(url: str, out_path: str) -> str:
    """
    Download a video from YouTube (via pytube) or a direct .mp4 link.
    Saves it to out_path and returns the path.
    """

    url = url.strip()

    # If direct MP4 link → download via requests
    if url.endswith(".mp4"):
        r = requests.get(url, stream=True, timeout=30)
        r.raise_for_status()

        with open(out_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return out_path

    # Otherwise assume YouTube link → pytube
    yt = YouTube(url)
    stream = (
        yt.streams
        .filter(progressive=True, file_extension="mp4")
        .order_by("resolution")
        .desc()
        .first()
    )

    if not stream:
        raise RuntimeError("No downloadable mp4 streams found for this YouTube video.")

    stream.download(filename=out_path)
    return out_path


def extract_audio_from_video(video_path: str, out_audio_path: str) -> str:
    """
    Extract audio from a video and save as WAV using moviepy.
    """

    clip = VideoFileClip(video_path)
    clip.audio.write_audiofile(
        out_audio_path,
        fps=16000,       # Recommended for Whisper
        nbytes=2,
        codec="pcm_s16le"
    )

    clip.close()
    return out_audio_path


def transcribe_audio_openai(audio_path: str) -> str:
    """
    Transcribe audio using OpenAI Whisper (v1 API).
    """

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY not set.")

    with open(audio_path, "rb") as f:
        transcription = client.audio.transcriptions.create(
            model="whisper-1",
            file=f
        )

    return transcription.text


def analyze_transcript(transcript: str):
    """
    Analyze transcript using GPT (OpenAI v1 API).
    Returns:
        clarity_score (float),
        focus_sentence (str)
    """

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY not set.")

    prompt = (
        "You are an assistant that evaluates a speaker's clarity and summarizes "
        "the main focus of their speech.\n\n"
        f"Transcript:\n{transcript}\n\n"
        "Reply ONLY in JSON format:\n"
        "{ 'clarity': <0-100>, 'focus': '<one sentence>' }"
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        max_tokens=200,
        temperature=0.0
    )

    content = response.choices[0].message.content

    import json
    try:
        data = json.loads(content)
        clarity = float(data.get("clarity", 0))
        focus = data.get("focus", "")
        return clarity, focus

    except Exception:
        # Fallback extraction if JSON parsing fails
        clarity = 0
        focus = content.split(".")[0]
        return clarity, focus
