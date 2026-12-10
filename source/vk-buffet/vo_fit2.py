import numpy as np, json, subprocess, wave, sys
SR=44100; D='vo/yv'; E=json.load(open('anim/edit.json')); S=E['starts']; T=E['total']
# (line index, preferred start)
order=[(0,.25),(4,S[1]+.35),(3,S[2]+.3),(1,S[3]+.25),(2,S[4]+.25),(5,S[5]+.3),(6,S[5]+2.75),(7,S[6]+.45),(8,S[7]+.25),(9,S[8]+.6)]
lim={0:1,1:1.08,2:1.15,3:1.1,4:1.08,5:1.15,6:1.05,7:1.12,8:1.12,9:1.06}
place=[]; t_end=0
for n,(i,pf) in enumerate(order):
    a=np.load(f"{D}/s{i:02d}.npy"); L=len(a)/SR
    st=max(pf,t_end+.12); nxt=order[n+1][1] if n+1<len(order) else T-.25; room=nxt-.08-st
    k=min(lim[i],max(1.0,L/room)) if room>0 else lim[i]
    if k>1.001:
        w=wave.open('/tmp/claude-0/s/816992714596/scratchpad/vo/t.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype('<i2').tobytes());w.close()
        subprocess.run(['ffmpeg','-v','error','-y','-i','vo/t.wav','-af',f'atempo={k:.3f}','vo/t2.wav'],check=True)
        w=wave.open('vo/t2.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    np.save(f"{D}/p{i:02d}.npy",a); L2=len(a)/SR; t_end=st+L2; place.append((i,round(st,2),round(L2,2),round(k,3),round(t_end,2)))
json.dump(place,open(f"{D}/place.json","w")); [print(p) for p in place]
