"""Assemble rendered DIMAS shot PNG sequences into an MP4 with SRT subtitles.

Requires FFmpeg/ffprobe on PATH. Render full sequences first with blender/assemble_shots.py.
Usage:
  python scripts/assemble_episode.py --manifest episodes/EP001_edit.json --output build/EP001.mp4
"""
import argparse, json, os, subprocess, sys

def run(command):
    print("+", " ".join(command))
    subprocess.run(command, check=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--render-dir",default=None)
    p.add_argument("--keep-temp",action="store_true")
    args=p.parse_args()
    with open(args.manifest,encoding="utf-8") as f: data=json.load(f)
    fps=int(data.get("fps",24))
    base=os.path.dirname(os.path.abspath(args.manifest))
    render_dir=args.render_dir or data.get("render_directory","renders/EP001")
    if not os.path.isabs(render_dir): render_dir=os.path.abspath(os.path.join(base,"..",render_dir))
    out=os.path.abspath(args.output)
    os.makedirs(os.path.dirname(out),exist_ok=True)
    tmp=os.path.join(os.path.dirname(out),"_"+data["episode_id"]+"_assembly")
    os.makedirs(tmp,exist_ok=True)
    concat=os.path.join(tmp,"frames.txt")
    srt=os.path.join(tmp,data["episode_id"]+".srt")
    lines=[]; subs=[]; cursor=0.0
    def stamp(seconds):
        ms=int(round(seconds*1000)); h=ms//3600000; ms%=3600000; m=ms//60000; ms%=60000; sec=ms//1000; ms%=1000
        return "%02d:%02d:%02d,%03d"%(h,m,sec,ms)
    for shot in data["shots"]:
        shot_dir=os.path.join(render_dir,shot["id"])
        count=max(1,int(round(float(shot["duration_seconds"])*fps)))
        for frame in range(1,count+1):
            image=os.path.join(shot_dir,"frame_%04d.png"%frame)
            if not os.path.isfile(image):
                raise FileNotFoundError("Missing rendered frame: "+image)
            lines.append("file '%s'"%image.replace("'","'\\''"))
            lines.append("duration %.8f"%(1.0/fps))
        start=cursor; end=cursor+float(shot["duration_seconds"])
        text=shot.get("subtitle","").strip()
        if text: subs.append("%d\n%s --> %s\n%s\n"%(len(subs)+1,stamp(start),stamp(end),text))
        cursor=end
    if not data["shots"]: raise ValueError("Manifest has no shots")
    # Repeat last frame so concat demuxer honors its final duration.
    last=os.path.join(render_dir,data["shots"][-1]["id"],"frame_%04d.png"%max(1,int(round(float(data["shots"][-1]["duration_seconds"])*fps))))
    lines.append("file '%s'"%last.replace("'","'\\''"))
    with open(concat,"w",encoding="utf-8") as f: f.write("\n".join(lines)+"\n")
    with open(srt,"w",encoding="utf-8") as f: f.write("\n".join(subs))
    cmd=["ffmpeg","-y","-f","concat","-safe","0","-i",concat]
    audio=[]
    for key in ("voiceover_file","music_file"):
        path=data.get(key)
        if path:
            full=path if os.path.isabs(path) else os.path.abspath(os.path.join(base,"..",path))
            if not os.path.isfile(full): raise FileNotFoundError("Missing audio file: "+full)
            cmd += ["-i",full]; audio.append(full)
    cmd += ["-vf","subtitles="+srt.replace("\\","/").replace(":","\\:"),"-r",str(fps),"-c:v","libx264","-pix_fmt","yuv420p","-t",str(cursor)]
    if len(audio) == 2:
        cmd += ["-filter_complex","[1:a]volume=1.0[vo];[2:a]volume=0.18[mu];[vo][mu]amix=inputs=2:duration=longest:dropout_transition=2[aout]","-map","0:v","-map","[aout]","-c:a","aac"]
    elif len(audio) == 1:
        cmd += ["-map","0:v","-map","1:a","-c:a","aac"]
    else:
        cmd += ["-an"]
    cmd += [out]
    run(cmd)
    print("MP4:",out)
    print("SRT:",srt)
    if not args.keep_temp:
        print("Temporary concat and subtitle files retained at:",tmp)

if __name__=="__main__":
    main()
