from pathlib import Path
import json, os, re, subprocess
from faster_whisper import WhisperModel

ROOT=Path(__file__).resolve().parent.parent
DOWNLOADS=ROOT/"downloads"; OUTPUTS=ROOT/"clips"
DOWNLOADS.mkdir(exist_ok=True); OUTPUTS.mkdir(exist_ok=True)

HOOKS={"wait","what","why","how","impossible","crazy","insane","finally","never","literally","bro","no way","wow","unbelievable","worst","best","fail","failed","win","won","clutch","plot twist","actually","guess what","help"}
EMOTION={"angry","scared","funny","hilarious","shocked","surprised","love","hate","terrible","wild","bruh","damn","panic","laughing","screaming"}

def cmd(args):
    return subprocess.run(args,check=True,capture_output=True,text=True).stdout.strip()

def duration(path):
    return float(cmd(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)]))

def transcribe(path):
    model=WhisperModel(os.getenv("WHISPER_MODEL","base"),device="cpu",compute_type="int8")
    segments,_=model.transcribe(str(path),vad_filter=True)
    rows=[]
    for s in segments:
        t=s.text.strip()
        if t: rows.append({"start":float(s.start),"end":float(s.end),"text":t})
    return rows

def score(text):
    t=text.lower(); words=re.findall(r"[a-z']+",t)
    return .2+sum(1.4 for w in HOOKS if w in t)+sum(.9 for w in EMOTION if w in t)+min(t.count("!")*.8,2.4)+min(t.count("?")*.45,1.35)+(.5 if len(words)>=8 else 0)

def select_moments(rows,total,count=5,length=35):
    if not rows: raise RuntimeError("No speech detected. Try a video with clear spoken audio.")
    candidates=[]
    for row in rows:
        center=(row["start"]+row["end"])/2
        start=max(0,min(center-length/2,max(0,total-length))); end=min(total,start+length)
        near=[r for r in rows if r["end"]>=start and r["start"]<=end]
        if near:
            text=" ".join(r["text"] for r in near)
            candidates.append({"start":start,"end":end,"text":text,"score":sum(score(r["text"]) for r in near)/len(near)+min(len(near)/12,1.5)})
    candidates.sort(key=lambda x:x["score"],reverse=True); chosen=[]
    for c in candidates:
        if all(c["end"]<=x["start"] or c["start"]>=x["end"] for x in chosen): chosen.append(c)
        if len(chosen)>=count: break
    if not chosen: raise RuntimeError("No suitable moments found.")
    return sorted(chosen,key=lambda x:x["start"])

def srt_time(seconds):
    ms=int(max(0,seconds)*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def render(source,moment,rows,job,index):
    out=OUTPUTS/f"{job}_clip_{index}.mp4"; srt=OUTPUTS/f"{job}_clip_{index}.srt"
    lines=[]; n=1
    for r in rows:
        a=max(r["start"],moment["start"]); b=min(r["end"],moment["end"])
        if b>a:
            lines += [str(n),f"{srt_time(a-moment['start'])} --> {srt_time(b-moment['start'])}",r["text"].replace("-->","→"),""]; n+=1
    srt.write_text("\n".join(lines),encoding="utf-8")
    vf=f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,subtitles='{srt.as_posix()}':force_style='FontName=Arial,FontSize=18,Bold=1,Outline=2,Shadow=1,Alignment=2,MarginV=150'"
    cmd(["ffmpeg","-y","-ss",str(moment["start"]),"-i",str(source),"-t",str(moment["end"]-moment["start"]),"-vf",vf,"-af","loudnorm=I=-16:TP=-1.5:LRA=11","-c:v","libx264","-preset","veryfast","-crf","23","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)])
    return {"filename":out.name,"url":f"/clips/{out.name}","start":round(moment["start"],2),"end":round(moment["end"],2),"score":round(moment["score"],2),"caption":moment["text"][:250]}

def process_video(source,job,update):
    update("transcribing","Transcribing audio and finding moments…")
    total=duration(source); rows=transcribe(source)
    update("ranking","Ranking standout moments…")
    moments=select_moments(rows,total)
    clips=[]
    for i,m in enumerate(moments,1):
        update("rendering",f"Rendering vertical clip {i} of {len(moments)}…")
        clips.append(render(source,m,rows,job,i))
    (OUTPUTS/f"{job}_transcript.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
    return clips
