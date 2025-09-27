from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse
import yt_dlp
import os

app = FastAPI()
DOWNLOADS_DIR = "/tmp"
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

def download_mp3(youtube_url: str):
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(youtube_url, download=True)
        filename = ydl.prepare_filename(info)
        mp3_file = os.path.splitext(filename)[0] + ".mp3"
        return mp3_file

# ✅ Root route so your Space URL works
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h2>YouTube → MP3 Downloader API</h2>
    <p>POST a JSON body to <code>/download_audio</code> with:</p>
    <pre>{"url": "https://www.youtube.com/watch?v=xxxx"}</pre>
    """

@app.post("/download_audio")
def download_audio(request: dict):
    url = request["url"]
    mp3_file = download_mp3(url)
    return FileResponse(mp3_file, media_type="audio/mpeg", filename=os.path.basename(mp3_file))
