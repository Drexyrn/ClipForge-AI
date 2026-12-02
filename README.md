# ClipForge AI — Automatic Viral Clip Editor

A self-hosted, iPhone-friendly video clipping MVP for GitHub Codespaces.

## What works in this release
- Upload MP4, MOV, MKV, WebM or M4V videos (1 GB maximum).
- Download a public source URL through yt-dlp where the source permits it.
- Transcribe speech locally with faster-whisper (no paid API key).
- Rank candidate moments using transcript hooks, emotional words and emphatic punctuation.
- Render up to five 35-second vertical 9:16 MP4 clips with burned-in subtitles and normalized audio.
- Download the finished clips from the mobile-friendly dashboard.

**Honest scope:** this first release is an automatic transcript-based highlight editor, not a trained virality predictor. It does not yet perform visual scene understanding, face tracking, background separation, advanced motion graphics, or CapCut project export. It centre-crops video. Those are future phases. It does not auto-publish to social accounts.

## Launch on iPhone with Codespaces
1. Open [ClipForge AI on GitHub](https://github.com/Drexyrn/ClipForge-AI).
2. Tap **Code → Codespaces → Create codespace on main** (or [open the Codespaces creation page](https://github.com/codespaces/new?repo=Drexyrn/ClipForge-AI)).
3. Wait for the dev container to install FFmpeg and Python packages.
4. In the Codespaces terminal, run:
   `uvicorn app.main:app --host 0.0.0.0 --port 8000`
5. Open the **Ports** tab, make port **8000** public/private as you prefer, then tap its forwarded HTTPS URL.

If automatic setup does not run:
```bash
sudo apt-get update && sudo apt-get install -y ffmpeg
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The first transcription downloads the Whisper model. Default: `base`. For a faster but less accurate test, run `WHISPER_MODEL=tiny uvicorn app.main:app --host 0.0.0.0 --port 8000`.

## Processing notes
- Keep the Codespace running while processing. CPU transcription can take a while, especially on long footage.
- Job state is currently in memory and resets when the server restarts; generated files are stored under the ignored `clips/` directory.
- URL support depends on yt-dlp and the source website. Only download and edit content you own or are authorized to use.
- Nothing is published to social accounts. No secrets or paid API credentials are required.
