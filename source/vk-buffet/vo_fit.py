import numpy as np, wave, json, subprocess, sys
D=sys.argv[1]; SR=44100
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    if w.getnchannels()==2: a=a.reshape(-1,2).mean(1)
    return a
def shrink(a,maxp=.32):
    win=int(.02*SR); n=len(a)//win; r=np.array([np.sqrt((a[i*win:(i+1)*win]**2).mean()) for i in range(n)])
    sil=r<10**(-40/20); out=[]; i=0
    while i<n:
        j=i
        while j<n and sil[j]==sil[i]: j+=1
        seg=a[i*win:j*win]
        if sil[i] and (j-i)*win>maxp*SR and i>0 and j<n: seg=seg[:int(maxp*SR)]
        out.append(seg); i=j
    out.append(a[n*win:]); return np.concatenate(out)
pref=[0.25,2.0,5.0,7.9,10.3,13.15,15.75,17.4,20.15,23.15]
lim =[1.0,1.08,1.12,1.08,1.08,1.15,1.05,1.1,1.12,1.08]
nxt=pref[1:]+[27.8]
place=[]; t_end=0
for i in range(10):
    a=shrink(rd(f"{D}/{i:02d}.wav")); L=len(a)/SR
    st=max(pref[i],t_end+.12); room=nxt[i]-.1-st
    k=min(lim[i],max(1.0,L/room)) if room>0 else lim[i]
    np.save(f"{D}/s{i:02d}.npy",a)
    if k>1.001:
        wave_out=f"{D}/f{i:02d}.wav"; tmp=f"{D}/tmp.wav"
        w=wave.open(tmp,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes());w.close()
        subprocess.run(["ffmpeg","-v","error","-y","-i",tmp,"-af",f"atempo={k:.3f}",wave_out],check=True)
        a=rd(wave_out)
    L2=len(a)/SR; t_end=st+L2; place.append((i,round(st,2),round(L2,2),round(k,3),round(t_end,2)))
    np.save(f"{D}/p{i:02d}.npy",a)
json.dump(place,open(f"{D}/place.json","w")); [print(p) for p in place]
