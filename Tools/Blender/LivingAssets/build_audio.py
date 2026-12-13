"""Generate an original 48 kHz sample bank for the Strančice living-world assets."""
import hashlib
import json
from pathlib import Path
import wave

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/"Assets/Source/LivingWorld/Audio"
RATE=48000
RNG=np.random.default_rng(907422)


def time(seconds): return np.arange(round(seconds*RATE))/RATE


def noise(t,low,high):
    f=np.fft.rfftfreq(len(t),1/RATE)
    cutoff=(1-np.exp(-(f/max(1,low))**2))*np.exp(-(f/high)**2)
    signal=np.fft.irfft(np.fft.rfft(RNG.standard_normal(len(t)))*cutoff,n=len(t))
    return signal/max(1e-8,signal.std())


def beat(t,rpm,harmonics,drive=.4):
    fundamental=np.broadcast_to(np.asarray(rpm)/60,len(t))
    phase=np.cumsum(fundamental)*(2*np.pi/RATE)
    value=np.zeros_like(t)
    for k,g in enumerate(harmonics,1):
        value+=g*np.sin(phase*k+np.pi*.32*k)
    value+=.13*np.sin(phase*2+.44*np.sin(phase*.5))
    return np.tanh(value*(.7+drive))


def envelope(t,attack,decay=0):
    a=1-np.exp(-np.maximum(t,0)/attack)
    return np.where(t>=0,a*np.exp(-np.maximum(t,0)/decay) if decay else a,0)


def impulse(t,start,frequencies,ring):
    a=np.maximum(t-start,0)
    return (t>=start)*sum(np.sin(2*np.pi*f*a)*np.exp(-a/ring*(1+.17*i))/(1+i*.7)
                         for i,f in enumerate(frequencies))


def taper(signal,ms=24):
    out=signal.copy()
    n=min(round(RATE*ms/1000),len(out)//3)
    fade=.5-.5*np.cos(np.linspace(0,np.pi,n))
    fade=fade[:,None] if signal.ndim>1 else fade
    out[:n]*=fade
    out[-n:]*=fade[::-1]
    return out


def periodic(signal,ms=35):
    # Overlap exact edge samples to avoid a waveform discontinuity on import.
    n=round(RATE*ms/1000)
    phase=np.linspace(0,np.pi,n)
    mix=(.5-.5*np.cos(phase))
    if signal.ndim>1: mix=mix[:,None]
    signal=signal.copy()
    signal[:n]=signal[-n:]*(1-mix)+signal[:n]*mix
    result=signal[:-n].copy()
    tail=min(32,len(result))
    step=.5-.5*np.cos(np.linspace(0,np.pi,tail))
    if result.ndim>1: step=step[:,None]
    result[-tail:]+=(result[0]-result[-1])*step
    return result


def motor_bank(add):
    t=time(3.0)
    key=impulse(t,.19,(480,1430,2210),.039)
    crank=noise(t,120,1270)*.20*envelope(t-.33,.015,.27)
    ignition=.29*(t>.38)*(t<.96)*beat(t,260+580*np.clip((t-.35)/.56,0,1),[.48,.65,.42,.29,.12],.8)
    idle=.33*envelope(t-.61,.115)*beat(t,870-24*np.exp(-t)*np.sin(13*t),[.11,.75,.19,.27,.11])
    add("Car_Start",key*.23+crank+ignition+idle,"vehicle","one_shot")
    t=time(3.635)
    idle=beat(t,845+12*np.cos(2*np.pi*t/t[-1]),[.077,.69,.172,.216,.12,.11],.33)
    add("Car_Idle",idle*.6+noise(t,42,780)*.036,"vehicle","loop")
    t=time(6.6)
    u=t/t[-1]
    shifts=.78*np.maximum.reduce([np.exp(-((t-at)/.105)**2) for at in (2.12,4.73)])
    rpm=np.interp(t,[0,2.1,2.28,4.72,4.87,6.6],[1050,3550,2110,4400,3000,5350])
    signal=beat(t,rpm,[.08,.72,.24,.31,.16,.085,.12,.09],.65)
    signal*=.37+.53*u-.30*shifts
    signal+=noise(t,150,3100)*(.035+.066*u)
    add("Car_Acceleration",signal,"vehicle","one_shot")
    t=time(2.4)
    brake=envelope(t-.11,.045,.58)
    add("Car_Brake",brake*(noise(t,180,3680)*.14+impulse(t,.18,(1160,1740,760),.19)*.14)
        +noise(t,44,330)*envelope(t-.10,.14,.67)*.17,"vehicle","one_shot")
    t=time(4.035)
    add("Car_Asphalt_Roll",noise(t,54,2130)*(.42+.026*np.cos(2*np.pi*t/t[-1]))
        +noise(t,29,116)*.18,"vehicle","loop")
    t=time(6.2)
    phase=t-3.1
    speed=17.3
    radial=speed*phase/np.sqrt(phase*phase+.20)
    rpm=2190*343/(343+radial)
    pan=np.tanh(phase*1.14)*.46
    level=2.3/(2.3+np.sqrt(.06+phase*phase)*2.1)
    mid=(level**2)*(beat(t,rpm,[.13,.63,.24,.17,.12],.5)*.51+noise(t,80,2090)*.19)
    add("Car_Pass",np.stack((mid*np.sqrt(.5-pan),mid*np.sqrt(.5+pan)),1),"transport","one_shot")
    t=time(6.8)
    rpm=np.interp(t,[0,.9,2.27,2.52,4.46,4.64,6.8],[660,676,1810,920,2320,1430,1860])
    air=noise(t,82,1300)*.11+noise(t,24,120)*.27
    diesel=beat(t,rpm,[.36,.27,.85,.25,.23,.15,.082],.8)
    add("Bus_Pull_Away",diesel*.53+air*(.4+.6*t/t[-1]),"transport","one_shot")
    t=time(7.6)
    slew=(1+np.tanh((3.7-t)*.9))*.5
    wheel=noise(t,65,2830)*.22
    rail=noise(t,280,4200)*.072
    rail*=1+.34*np.cos(2*np.pi*(3.4*t+.13*t*t))
    whine=.19*np.sin(2*np.pi*(334*t+11.5*t*t))*envelope(t,.16)
    pass_shape=.16+.72*np.exp(-((t-3.65)/1.70)**2)
    body=pass_shape*(wheel+rail+whine*(.61+.28*slew))
    stereo=noise(t,120,1770)*.051*pass_shape*np.tanh(t-3.5)
    add("Vltava_Pass",np.stack((body+stereo,body-stereo),1),"transport","one_shot")


def events(add):
    t=time(1.38)
    open_sound=.28*impulse(t,.127,(540,1290,2190),.054)+.14*impulse(t,.27,(315,700),.13)
    open_sound+=noise(t,445,3540)*envelope(t-.18,.023,.24)*.082
    add("Door_Open",open_sound,"vehicle","one_shot")
    t=time(1.00)
    close=.74*impulse(t,.22,(62,112,166,327,644),.077)+.19*impulse(t,.236,(790,1432,2310),.03)
    close+=noise(t,130,4900)*envelope(t-.217,.003,.055)*.22
    add("Door_Close",close,"vehicle","one_shot")
    for title,amplitude in (("Body_Impact_Soft",.62),("Body_Impact_Hard",1.0)):
        t=time(1.62)
        thud=impulse(t,.128,(57,103,127,253,377,678),.14)
        ring=sum(.38*impulse(t,d,(410,667,1321,2035),.07) for d in (.16,.258,.319,.481))
        crunch=noise(t,166,6600)*envelope(t-.128,.002,.135)*amplitude*.86
        add(title,thud*.75+ring+crunch,"vehicle","one_shot")
    t=time(5.035)
    phase=(2*np.pi/RATE)*np.cumsum(1050+260*np.sin(2*np.pi*t/2.5))
    horn=.64*np.sin(phase)+.17*np.sin(phase*3)+.072*np.sin(phase*5)
    add("Police_Siren_Wail",horn*(.89+.10*np.cos(2*np.pi*t/2.5)),"vehicle","loop")
    for surface,(lo,hi) in {"Asphalt":(145,4600),"Gravel":(190,6500),"Grass":(104,2280)}.items():
        for variant in (1,2,3):
            t=time(.68)
            heel=impulse(t,.09,(115+12*variant,195,362),.034)*.20
            scuff=noise(t,lo,hi)
            steps=envelope(t-.087,.006,.056)+.50*envelope(t-.224,.012,.042)
            if surface=="Gravel":
                for k in RNG.uniform(.093,.24,15):
                    heel+=.08*impulse(t,k,(800,1423,3680),.021)
            add(f"Step_{surface}_{variant:02d}",heel+steps*scuff*.28,"steps","one_shot")


def ambience(add):
    t=time(8.035)
    def stereo(a,b): return np.stack((a+.18*b,a-.18*b),1)
    t0=t/t[-1]
    gust=.47+.18*np.sin(2*np.pi*t0+.33)+.09*np.cos(2*np.pi*3*t0)
    wind=noise(t,24,390)*gust*.67+noise(t,89,990)*.13
    add("Wind_Verge",stereo(wind,noise(t,45,710)*.27),"ambience","loop")
    rain=noise(t,180,4900)*(.33+.034*np.sin(2*np.pi*t0))+.09*noise(t,41,390)
    drops=sum(noise(t,1300,5200)*envelope(t-f,.002,.017)*.24 for f in RNG.uniform(.045,t[-1]-.045,22))
    add("Rain_Steady",stereo(rain+drops,noise(t,441,3850)*.31),"ambience","loop")
    t=time(7.3)
    thunder=impulse(t,.40,(33,42,52,71,91,113),1.25)*.37
    thunder+=noise(t,13,394)*envelope(t-.408,.06,2.0)*.67
    thunder+=noise(t,30,530)*envelope(t-1.6,.33,1.14)*.22
    add("Thunder_Distant",np.stack((thunder,thunder+noise(t,19,225)*envelope(t-.41,.12,1.42)*.085),1),
        "ambience","one_shot")
    for title,day in (("Village_Day",True),("Village_Night",False)):
        t=time(8.035)
        distant=noise(t,31 if day else 22,510 if day else 280)
        base=.02*distant+.014*noise(t,140,1300)
        bird=np.zeros_like(t)
        starts=(.68,1.32,2.72,4.38,4.81,6.48) if day else (.4,1.2,2.8,3.8,4.9,6.3,7.1)
        for k,at in enumerate(starts):
            x=np.maximum(t-at,0)
            q=np.minimum(x,.36)
            f=(2160+190*k) if day else (2680+120*(k%3))
            ph=2*np.pi*(f*q+317*q*q)
            ring=sin2np(np.clip(q/.36,0,1))
            bird+=.042*(t>at)*(x<.36)*ring*np.sin(ph)*(1. if day else .55+.45*np.cos(2*np.pi*19*x))
        add(title,stereo(base+bird,noise(t,322,2400)*.024),"ambience","loop")


def sin2np(t): return np.sin(np.pi*t)**2


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    records=[]
    def add(id,samples,group,mode):
        samples=periodic(samples) if mode=="loop" else taper(samples)
        # One-shot peaks stay between -12 and -5 dBFS depending on purpose.
        peak={"vehicle":.56,"transport":.57,"steps":.48,"ambience":.40}[group]
        samples=samples/max(abs(samples).max(),1e-6)*peak
        raw=np.int16(np.rint(samples*32767))
        channels=1 if raw.ndim==1 else raw.shape[1]
        path=OUT/(id+".wav")
        with wave.open(str(path),"wb") as file:
            file.setparams((channels,2,RATE,len(raw),"NONE","not compressed"))
            file.writeframes(raw.astype("<i2").tobytes())
        with wave.open(str(path),"rb") as file:
            assert file.getparams()[:4]==(channels,2,RATE,len(raw))
        jump=float(np.max(np.abs(samples[0]-samples[-1])))
        assert np.isfinite(samples).all() and (mode!="loop" or jump<.052),(id,jump)
        records.append(dict(file=path.name,type=group,playback=mode,channels=channels,hz=RATE,pcm_bits=16,
            duration_s=round(len(raw)/RATE,4),peak_dbfs=round(20*np.log10(peak),3),join_delta=round(jump,6),
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),source="original procedural audio"))
    motor_bank(add)
    events(add)
    ambience(add)
    (OUT/"audio.json").write_text(json.dumps({"author":"Strancice Open World","sample_bank":"original synthesis",
          "ambience_is_simulated":True,"files":records},indent=2)+"\n")
    print("PASS",len(records),"48 kHz PCM WAV clips",flush=True)


if __name__=="__main__":
    main()
