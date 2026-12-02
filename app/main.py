from pathlib import Path
from urllib.parse import urlparse
import ipaddress, re, threading, uuid
import yt_dlp
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .processor import DOWNLOADS, OUTPUTS, process_video

ROOT=Path(__file__).resolve().parent.parent
STATIC=Path(__file__).parent/"static"
MAX_UPLOAD=1024*1024*1024
JOBS={}; LOCK=threading.Lock()
app=FastAPI(title="ClipForge AI")
app.mount("/clips",StaticFiles(directory=str(OUTPUTS)),name="clips")
app.mount("/static",StaticFiles(directory=str(STATIC)),name="static")

def set_job(job,**values):
    with LOCK: JOBS[job].update(values)

def run_job(job,source):
    try:
        def update(status,message): set_job(job,status=status,message=message)
        clips=process_video(source,job,update)
        set_job(job,status="completed",message="Your clips are ready.",clips=clips)
    except Exception as e: set_job(job,status="failed",message=str(e)[:500])
    finally:
        if source.exists() and source.parent==DOWNLOADS: source.unlink(missing_ok=True)

def validate_url(value):
    p=urlparse(value.strip())
    if p.scheme not in ("http","https") or not p.hostname: raise HTTPException(400,"Enter a valid public video URL.")
    host=p.hostname.lower()
    if host in ("localhost","localhost.localdomain") or host.endswith(".local"): raise HTTPException(400,"Private URLs are not allowed.")
    try:
        ip=ipaddress.ip_address(host)
        if not ip.is_global: raise HTTPException(400,"Private URLs are not allowed.")
    except ValueError: pass
    if not re.match(r"^[a-zA-Z0-9.-]+$",host): raise HTTPException(400,"Invalid URL host.")
    return value.strip()

@app.get("/")
def home(): return FileResponse(STATIC/"index.html")

@app.get("/health")
def health(): return {"ok":True,"service":"ClipForge AI"}

@app.post("/api/jobs/upload")
async def upload(background:BackgroundTasks,file:UploadFile=File(...)):
    ext=Path(file.filename or "").suffix.lower()
    if ext not in {".mp4",".mov",".mkv",".webm",".m4v"}: raise HTTPException(400,"Upload MP4, MOV, MKV or WebM.")
    job=uuid.uuid4().hex[:12]; target=DOWNLOADS/f"{job}{ext}"; size=0
    try:
        with target.open("wb") as out:
            while chunk:=await file.read(1024*1024):
                size+=len(chunk)
                if size>MAX_UPLOAD: raise HTTPException(413,"Upload limit is 1 GB.")
                out.write(chunk)
    except Exception:
        target.unlink(missing_ok=True); raise
    finally: await file.close()
    JOBS[job]={"id":job,"status":"queued","message":"Upload complete. Starting editor…","clips":[]}
    background.add_task(run_job,job,target)
    return {"id":job}

@app.post("/api/jobs/url")
def url_job(background:BackgroundTasks,url:str=Form(...)):
    url=validate_url(url); job=uuid.uuid4().hex[:12]
    JOBS[job]={"id":job,"status":"downloading","message":"Downloading source…","clips":[]}
    background.add_task(download_job,job,url)
    return {"id":job}

def download_job(job,url):
    try:
        opts={"outtmpl":str(DOWNLOADS/f"{job}.%(ext)s"),"format":"best[height<=1080]/best","merge_output_format":"mp4","noplaylist":True,"max_filesize":MAX_UPLOAD,"quiet":True}
        with yt_dlp.YoutubeDL(opts) as ydl:
            info=ydl.extract_info(url,download=True); source=Path(ydl.prepare_filename(info))
        if not source.exists():
            matches=list(DOWNLOADS.glob(job+".*"))
            if not matches: raise RuntimeError("Downloaded file not found.")
            source=matches[0]
        run_job(job,source)
    except Exception as e: set_job(job,status="failed",message=("Download failed: "+str(e))[:500])

@app.get("/api/jobs/{job}")
def status(job):
    if job not in JOBS: raise HTTPException(404,"Job not found; jobs reset when server restarts.")
    return JOBS[job]
