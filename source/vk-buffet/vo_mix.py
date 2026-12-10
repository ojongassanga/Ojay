import numpy as np, wave, json, sys
SR=44100; D=sys.argv[1]
w=wave.open('sound.wav'); bed=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(float)/32768; N=len(bed)
vo=np.zeros(N)
for i,st,L,k,e in json.load(open(f"{D}/place.json")):
    a=np.load(f"{D}/p{i:02d}.npy"); j=int(st*SR); a=a[:N-j]
    f=np.ones(len(a)); n=int(.01*SR); f[:n]=np.linspace(0,1,n); f[-n:]=np.linspace(1,0,n)
    vo[j:j+len(a)]+=a*f
# voice: high-pass, gentle compression, level
y=np.zeros(N); prev=0; px=0; al=np.exp(-2*np.pi*90/SR)
for i in range(N): prev=al*(prev+vo[i]-px); px=vo[i]; y[i]=prev
y=y/np.max(np.abs(y)); y=np.tanh(y*1.8)/np.tanh(1.8)
# ducking envelope
win=int(.02*SR); env=np.repeat([np.sqrt((y[i:i+win]**2).mean()) for i in range(0,N,win)],win)[:N]
act=(env>0.02).astype(float)
sm=np.zeros(N); c=0; at=np.exp(-1/(.06*SR)); rl=np.exp(-1/(.35*SR))
for i in range(N): a_=at if act[i]>c else rl; c=a_*c+(1-a_)*act[i]; sm[i]=c
g=10**(-9*sm/20)
mix=bed*g[:,None]+np.stack([y,y],1)*0.62
mix=mix/np.max(np.abs(mix))*0.95
o=wave.open('mix_vo.wav','wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix*32767).astype('<i2').tobytes()); o.close(); print('mixed')
