"""Make PCM24 assets from three openly licensed Freesound field recordings."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from urllib.request import urlretrieve

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

ROOT=Path(__file__).resolve().parents[3]
RATE=48000
TRACKS={
    "Ambience":("627062","13875907","KaleidacousticsAudio","2022-04-07",
                "Vielsalm, Belgium, X/Y stereo countryside recording"),
    "Asphalt":("856942","9079786","artemditkovsky","2026-06-04","field recording, asphalt steps"),
    "Gravel":("521588","9395330","Fission9","2020-06-06","four local gravel steps, recording date"),
}


def get(cache, name, channels):
    ref,user,author,date,description=TRACKS[name]
    url=f"https://cdn.freesound.org/previews/{ref[:3]}/{ref}_{user}-hq.mp3"
    path=cache/f"{name}.mp3"
    if not path.exists():
        urlretrieve(url,path)
    process=subprocess.run(["ffmpeg","-v","error","-i",str(path),"-ar",str(RATE),"-ac",
                            str(channels),"-f","f32le","-"], check=True,capture_output=True)
    data=np.frombuffer(process.stdout,dtype="<f4").reshape(-1,channels).astype(float)
    data=sosfiltfilt(butter(3,55,fs=RATE,btype="highpass",output="sos"),data,axis=0)
    return data,{"id":ref,"author":author,"date_from_source":date,"source":description,
                 "page":f"https://freesound.org/people/{author}/sounds/{ref}/","format_acquired":"HQ MP3 preview",
                 "download":url,"sha256":sha256(path.read_bytes()).hexdigest(),"license":"CC0-1.0",
                 "downloaded":"2026-12-11","revision":"visual-1",
                 "attribution":f"{author}, Freesound #{ref}, CC0"}


def emit(path, wave, peak_db):
    max_sample=float(np.abs(wave).max())
    if max_sample<.0005:
        raise ValueError(f"{path}: silent output")
    wave=wave*10**(peak_db/20)/max_sample
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(RATE),"-ac",str(wave.shape[1]),"-i","-",
                    "-c:a","pcm_s24le",str(path)],input=wave.astype("<f4").tobytes(),check=True)
    return {"file":path.name,"seconds":round(len(wave)/RATE,6),"channels":wave.shape[1],"hz":RATE,
            "bits":24,"peak_dbfs":peak_db,
            "first_last_delta":round(float(np.max(np.abs(wave[0]-wave[-1]))),7)}


def ambience(cache,out):
    signal,source=get(cache,"Ambience",2)
    span=int(16.0*RATE)
    fade=int(1.75*RATE)
    data=signal[14*RATE:14*RATE+span+fade]
    theta=np.linspace(0,np.pi/2,fade)[:,None]
    mix=data[-fade:]*np.cos(theta)+data[:fade]*np.sin(theta)
    loop=np.concatenate((data[fade:span],mix))
    # Start near the blend seam on a low-discontinuity adjacent sample pair.
    candidates = np.max(np.abs(np.diff(loop[:int(.12*RATE)],axis=0)),axis=1)
    offset = int(np.argmin(candidates))+1
    loop = np.roll(loop,-offset,axis=0)
    rec=emit(out/"AMB_Centrum_Day_Loop.wav",loop,-9)
    rec.update({"loop":[0,16.0],"splice_seconds":1.75,"representation":"reference rural ambience, non-local",
                "distance_m":None,"loop_rotation_samples":offset,
                "changes":"55 Hz high-pass, 14 s in source, equal-power seam, normalized peak, nearby low-delta phase"})
    return {"source":source,"files":[rec]}


def steps(cache,out,name):
    signal,source=get(cache,name,1)
    window=int(.013*RATE)
    peak=np.array([np.sqrt(np.mean(signal[i:i+window,0]**2)) for i in range(0,len(signal),window)])
    indices,_=find_peaks(peak,distance=round(.25*RATE/window),prominence=np.max(peak)*.058)
    chosen=sorted(sorted(indices,key=lambda i:peak[i],reverse=True)[:4])
    if len(chosen)<4:
        raise ValueError(f"{name}: fewer than four clean footstep peaks")
    entries=[]
    for i,peak_ix in enumerate(chosen,1):
        low=max(0,peak_ix*window-int(.09*RATE))
        data=signal[low:low+int(.37*RATE)].copy()
        n=len(data)
        data[:240]*=np.linspace(0.,1.,240)[:,None]
        data[-int(.06*RATE):]*=np.linspace(1.,0.,int(.06*RATE))[:,None]
        rec=emit(out/f"FOOT_{name}_{i:02}.wav",data,-4)
        rec.update({"distance_m":[.3,1.5],"loop":None,"source_start_s":round(low/RATE,4),
                    "changes":"mono downmix, 55 Hz high-pass, transient selection and edge fades"})
        entries.append(rec)
    return {"source":source,"files":entries}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--output",type=Path,default=ROOT/"Assets/Source/Audio")
    args=p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    args.output.mkdir(parents=True,exist_ok=True)
    catalog=[ambience(args.cache,args.output),
             *(steps(args.cache,args.output,n) for n in ("Asphalt","Gravel"))]
    (args.output/"audio.json").write_text(json.dumps(catalog,indent=2)+"\n",encoding="utf-8")
