# Video Communication Analyzer


A simple Python project that accepts a public video URL, extracts audio, transcribes the speech using OpenAI Whisper, and analyzes the transcript with OpenAI to produce:


- **Clarity Score (0-100%)** — speaker fluency & clarity
- **Communication Focus** — one-sentence summary of the main topic


## Quickstart (local)


1. Clone repository or download files.
2. Create a virtual environment and activate it.


```bash
python -m venv venv
source venv/bin/activate # macOS / Linux
venv\Scripts\activate # Windows
pip install -r requirements.txt

3. Set environment variable OPENAI_API_KEY with your OpenAI key.

export OPENAI_API_KEY="sk-..."
# Windows PowerShell
$env:OPENAI_API_KEY = "your-api-key"

4. Run the Streamlit app

streamlit run app.py

5. Open http://localhost:8501 and paste a public video URL (YouTube or direct MP4).