"""Generate original, royalty-free procedural underscore and simple story SFX."""
import argparse, json, math, random, wave
from pathlib import Path

RATE=44100
def tone(t, freq, duration, amp=0.12, decay=3.0):
    if t < 0 or t >= duration: return 0.0
    env=math.exp(-decay*t/max(duration,0.01))
    return amp*env*(math.sin(2*math.pi*freq*t)+0.22*math.sin(2*math.pi*freq*2.01*t))
def write_wav(path, samples):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        data=bytearray()
        for x in samples:
            v=max(-1,min(1,x))
            q=int(v*32767); data.extend(q.to_bytes(2,"little",signed=True)*2)
        w.writeframes(data)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--manifest",required=True); ap.add_argument("--music",required=True); ap.add_argument("--sfx",required=True)
    a=ap.parse_args(); data=json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    shots=data["shots"]; total=sum(float(s["duration_seconds"]) for s in shots)
    n=int(total*RATE); music=[]; sfx=[0.0]*n
    # Original mellow, playful Indonesian slice-of-life underscore.
    scale=[261.63,293.66,329.63,392.00,440.00,523.25]
    chord_roots=[130.81,146.83,164.81,196.00]
    for i in range(n):
        t=i/RATE; beat=t%2.0
        root=chord_roots[int(t//8)%len(chord_roots)]
        pad=0.018*(math.sin(2*math.pi*root*t)+math.sin(2*math.pi*root*1.5*t)*0.5)
        note=scale[int((t*1.5)%len(scale))]
        pluck=tone(beat,note,0.34,0.045,5.0) if beat<0.34 else 0
        pulse=0.012*math.sin(2*math.pi*root*2*t)*(0.5+0.5*math.sin(2*math.pi*0.25*t))
        music.append(pad+pluck+pulse)
    cursor=0.0
    for shot in shots:
        sid=shot["id"]; dur=float(shot["duration_seconds"]); start=int(cursor*RATE)
        cues=[]
        if "ep001_sh010" in sid: cues=[("alarm",0.8)]
        elif "ep001_sh070" in sid: cues=[("steps",0.3),("steps",1.0),("steps",1.7),("steps",2.4)]
        elif "ep001_sh100" in sid: cues=[("notification",1.2)]
        elif "ep002_sh020" in sid: cues=[("search",1.0),("search",3.0)]
        elif "ep002_sh050" in sid: cues=[("coin",1.0)]
        for kind,at in cues:
            base=start+int(at*RATE)
            for k in range(int(0.7*RATE)):
                t=k/RATE; idx=base+k
                if idx>=n: break
                if kind=="alarm":
                    val=0.10*(math.sin(2*math.pi*880*t)+math.sin(2*math.pi*1046.5*t))*math.exp(-2*t)
                elif kind=="notification":
                    val=tone(t,880,0.22,0.12,8)+tone(t,1320,0.3,0.08,7)
                elif kind=="steps":
                    val=0.13*math.sin(2*math.pi*(75+20*math.sin(t*30))*t)*math.exp(-24*t)
                elif kind=="coin":
                    val=tone(t,1568,0.42,0.16,5)+tone(t,2093,0.25,0.06,8)
                else:
                    val=0.035*math.sin(2*math.pi*(170+90*math.sin(2*math.pi*7*t))*t)*math.exp(-5*t)
                sfx[idx]+=val
        cursor+=dur
    write_wav(a.music,music); write_wav(a.sfx,sfx)
    print(f"Generated original music and SFX ({total:.2f}s)")
if __name__=="__main__": main()
