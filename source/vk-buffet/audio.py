import numpy as np, wave, math
import json as _j
_E=_j.load(open('edit.json'));_PL=_j.load(open('plan.json'))
SR=44100; DUR=_E['total']; N=int(SR*DUR)
L=np.zeros(N); Rt=np.zeros(N)
rng=np.random.default_rng(5)

KF=[[0,0],[1.0,.8],[1.6,.95],[1.95,1.25],[3.5,2.5],[4.6,2.95],[5.2,3.45],[7.4,4.75],[7.85,5.1],[9.3,6.25],[10.2,6.29],[11.85,7.6],[13.1,7.97],[15.6,9.62],[17.0,9.78],[19.0,11.4],[20.0,11.48],[21.3,12.5],[22.3,12.78],[22.95,13.25],[23.8,13.95],[28.0,15.0]]
def _mk():
    x=[k[0] for k in KF]; y=[k[1] for k in KF]; n=len(x); d=[(y[i+1]-y[i])/(x[i+1]-x[i]) for i in range(n-1)]
    m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2/(1/d[i-1]+1/d[i]) for i in range(1,n-1)]+[d[-1]]
    def f(X):
        i=0
        while i<n-2 and X>x[i+1]: i+=1
        h=x[i+1]-x[i]; q=(X-x[i])/h; q2=q*q; q3=q2*q
        return (2*q3-3*q2+1)*y[i]+(q3-2*q2+q)*h*m[i]+(-2*q3+3*q2)*y[i+1]+(q3-q2)*h*m[i+1]
    return f
WARP=_mk(); _TO=np.linspace(0,28,28001); _TA=np.array([WARP(v) for v in _TO])
def O(a): return float(np.interp(a,_TA,_TO))
def NT(a):
    for k,p in enumerate(_PL):
        if p['a']<=a<p['b'] or (k==len(_PL)-1 and a>=p['a']): return _E['starts'][k]+(O(a)-p['oa'])*p.get('st',1)
    return O(a)
def put(sig,t,g=1.0,pan=0.0,raw=False):
    if not raw: t=NT(t)
    i=int(t*SR)
    if i>=N: return
    if i<0: sig=sig[-i:]; i=0
    s=sig[:N-i]*g
    l=math.cos((pan+1)*math.pi/4); r=math.sin((pan+1)*math.pi/4)
    L[i:i+len(s)]+=s*l*1.414; Rt[i:i+len(s)]+=s*r*1.414

def tt(d): return np.arange(int(d*SR))/SR
def env(d,a=0.003,dec=1.0):
    t=tt(d); return np.minimum(1,t/a)*np.exp(-t/dec)
def hz(n): return 440*2**((n-69)/12)
def onepole_lp(x,fc):
    a=math.exp(-2*math.pi*fc/SR); y=np.zeros_like(x); prev=0.0
    for i in range(len(x)): prev=(1-a)*x[i]+a*prev; y[i]=prev
    return y
def hp(x): return np.diff(np.concatenate([[0],x]))
def bp_sweep(x,f0,f1,q=2.0):
    y=np.zeros_like(x); x1=x2=y1=y2=0.0; n=len(x)
    for i in range(n):
        f=f0*(f1/f0)**(i/max(1,n-1)); w=2*math.pi*f/SR; al=math.sin(w)/(2*q); c=math.cos(w); a0=1+al
        b0=al/a0; b2=-al/a0; a1=-2*c/a0; a2=(1-al)/a0
        v=b0*x[i]+b2*x2-a1*y1-a2*y2; x2=x1; x1=x[i]; y2=y1; y1=v; y[i]=v
    return y

# ---------- instruments ----------
def glock(f,d=1.4,g=1.0):
    t=tt(d); s=np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)+.15*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*8)
    return s*env(d,.002,.55)*g
def musicbox(f,d=1.2):
    t=tt(d); return (np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*f*4*t)*np.exp(-t*6))*env(d,.002,.45)
def bell(f,d=3.0):
    t=tt(d); s=np.zeros_like(t)
    for m,a,dc in [(.5,.5,1.6),(1,1,1.2),(1.19,.5,.9),(1.56,.4,.7),(2,.45,.6),(2.51,.25,.45),(3,.2,.35),(4.07,.12,.25)]:
        s+=a*np.sin(2*np.pi*f*m*t)*np.exp(-t/dc)
    return s*np.minimum(1,t/.002)*.5
def jingle(d=.18,g=1.0,dens=1.0):
    t=tt(d); s=np.zeros_like(t)
    for _ in range(int(6*dens)):
        f=rng.uniform(4500,9500); off=rng.uniform(0,.03); tt2=np.clip(t-off,0,None)
        s+=np.sin(2*np.pi*f*tt2)*np.exp(-tt2/rng.uniform(.03,.09))*(t>off)
    n=hp(hp(rng.standard_normal(len(t))))*.25*np.exp(-t/.05)
    return (s*.25+n)*g
def shake(d=.6,g=1.0,rate=14):
    out=np.zeros(int(d*SR))
    k=0
    while k/rate<d-.05:
        j=jingle(.15,1.0); i=int(k/rate*SR); e=math.sin(math.pi*k/(rate*d))
        out[i:i+len(j)]+=j[:len(out)-i]*e; k+=1
    return out*g
def whoosh(d=.45,f0=300,f1=3000,g=1.0):
    n=rng.standard_normal(int(d*SR)); y=bp_sweep(n,f0,f1,1.2); t=tt(d)
    e=np.sin(np.pi*np.clip(t/d,0,1))**1.5
    return y*e*g*.9
def xwhoosh(d=.45,f0=300,f1=3000,g=1.0):  # christmas whoosh = whoosh + sleigh shimmer
    s=whoosh(d,f0,f1,g); sh=shake(d,.35*g,18); return s+sh[:len(s)]
def thock(f=170):
    t=tt(.25); fr=f*(1+1.5*np.exp(-t*40)); ph=2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph)*np.exp(-t/.07)+hp(rng.standard_normal(len(t)))*np.exp(-t/.006)*.4
def kick():
    t=tt(.35); fr=50+90*np.exp(-t*35); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.12)
def snap():
    t=tt(.2); return hp(rng.standard_normal(len(t)))*np.exp(-t/.04)*.6
def tick(f=2600):
    t=tt(.06); return np.sin(2*np.pi*f*t)*np.exp(-t/.012)+hp(rng.standard_normal(len(t)))*np.exp(-t/.002)*.3
def click():
    t=tt(.03); return hp(rng.standard_normal(len(t)))*np.exp(-t/.004)
def boing(f=260,d=.5):
    t=tt(d); fr=f*(1+.25*np.sin(2*np.pi*14*t)*np.exp(-t*5)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*env(d,.003,.18)
def drop(f0=900,f1=250,d=.18):
    t=tt(d); fr=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(fr)/SR)*env(d,.002,.08)
def whistle(f0,f1,d):
    t=tt(d); fr=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.sin(np.pi*t/d)*.35
def pageflip():
    n=rng.standard_normal(int(.16*SR)); y=bp_sweep(n,1500,4500,1.0); t=tt(.16); return y*np.sin(np.pi*t/.16)**2*1.2
def gliss(notes,t0,step,g=.5,pan=0.0):
    for i,n in enumerate(notes): put(glock(hz(n),.8),t0+i*step,g,pan)
def cymbal(d=2.5):
    t=tt(d); return hp(hp(rng.standard_normal(len(t))))*np.exp(-t/.8)*np.minimum(1,t/.01)*.35

# ---------- MUSIC: Jingle Bells (public domain), C major, ~124 BPM, final chord on the lock ----------
T0=1.0; BAR=(NT(13.25)-T0)/11; B=BAR/4
def bt(b): return T0+b*B
mel=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),
     (77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(76,1),(74,1),(74,1),(76,1),(74,2),(79,2),
     (77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(79,1),(79,1),(77,1),(74,1),(72,4)]
b=0
for n,d in mel:
    put(glock(hz(n),max(.9,d*B+.7)),bt(b),.32,-.15,raw=True)
    put(musicbox(hz(n+12),1.0),bt(b),.07,.3,raw=True)
    b+=d
C=[60,64,67];F_=[65,69,72];D7=[62,66,69,72];G7=[67,71,74,77]
chords=[C,C,C,C,F_,C,D7,G7,F_,C,G7,C+[72]]
roots=[36,36,36,36,41,36,38,43,41,36,43,36]
for bar,(ch,r) in enumerate(zip(chords,roots)):
    last=bar==11
    st=bt(bar*4); d=4*B if not last else DUR-st
    t=tt(d+.1); pad=np.zeros_like(t)
    for n in ch:
        for det in (-.12,.12):
            ph=(hz(n-12)*(1+det/100))*t; pad+=(2*(ph%1)-1)
    pad=onepole_lp(pad,1400)*np.minimum(1,t/.15)*np.minimum(1,(d+.1-t)/.3)*(1 if not last else np.exp(-t/3.0))
    put(pad,st,.035,raw=True)
    if not last:
        for k,o in enumerate([0,7,12,7]):
            put((np.sin(2*np.pi*hz(r+o)*tt(.45))*env(.45,.004,.2)),bt(bar*4+k),.33,raw=True)
    else:
        put(np.sin(2*np.pi*hz(r)*tt(2.5))*env(2.5,.004,.9),st,.45,raw=True)
for beat in range(44):
    tb=bt(beat)
    if beat%2==0: put(kick(),tb,.5,raw=True)
    else: put(snap(),tb,.2,raw=True)
    for h in (0,.5):
        put(jingle(.16,1.0),tb+h*B,.19 if h==0 else .12,.35,raw=True)
    put(click()*0.5,tb+.75*B,.11,-.4,raw=True)
# intro + outro sparkle
for n,i in zip([72,76,79,84,88],range(5)): put(musicbox(hz(n),1.0),.08+i*.17,.22,-.2+i*.1,raw=True)
put(shake(.8,.35,16),.05,1,.2,raw=True)
put(shake(1.0,.3,16),DUR-1.0,1,-.2,raw=True)
for i,n in enumerate([84,88,91,96]): put(glock(hz(n),1.2),DUR-.9+i*.12,.16,.3,raw=True)

# ---------- AMBIENCE ----------
dc=O(3.05); t=tt(dc); cr=np.zeros_like(t)
idx=rng.choice(len(t),260,replace=False)
for i in idx: cr[i:i+200]+=hp(rng.standard_normal(min(200,len(t)-i)))*rng.uniform(.2,1)*np.exp(-np.arange(min(200,len(t)-i))/30)
rumble=onepole_lp(rng.standard_normal(len(t)),160)*3
bedc=(cr*.5+rumble*.25)*np.minimum(1,t/.2)
d1=_E['starts'][1]+.4; put(bedc[:int(d1*SR)]*np.clip((d1-tt(d1))/.4,0,1)[:len(bedc[:int(d1*SR)])],0,.45,raw=True)
d2=_PL[3]['dur']*_PL[3].get('st',1); s2=_E['starts'][3]; b2=bedc[:int(d2*SR)]; put(b2*np.minimum(1,tt(d2)[:len(b2)]/.3)*np.clip((d2-tt(d2)[:len(b2)])/.4,0,1),s2,.45,raw=True)
ds=O(3.05)-O(1.15); t=tt(ds); sz=hp(rng.standard_normal(len(t)))*(.6+.4*onepole_lp(rng.standard_normal(len(t)),12)*4)
put(sz*np.minimum(1,t/.15)*np.clip((ds-t)/.5,0,1),1.21,.12)

# ---------- SFX timed to the picture ----------
# S1: words punch in
put(bell(hz(84),1.2),.27,.18,-.3); put(jingle(.2),.27,.5,-.3)
put(bell(hz(88),1.2),.52,.18,.3); put(jingle(.2),.52,.5,.3)
put(xwhoosh(.35,400,5000),.92,.6)
# S2: tag drops and swings, text slides
put(drop(1400,500,.2),1.35,.25,-.4)
for k in range(4):
    ts=1.45+k*math.pi/7.5; put(jingle(.2,1.0),ts,.55*math.exp(-(ts-1.45)*2.2),-.5)
put(xwhoosh(.3,500,2500,.6),1.78,.5,-.2); put(xwhoosh(.3,500,2500,.6),2.13,.5,.2)
put(xwhoosh(.4,200,6000),2.78,.7)
# S3: orbit loop
put(boing(330,.5),3.05,.25); put(bell(hz(79),1.5),3.1,.2)
do=NT(5.0)-NT(3.0); oL=shake(do,1.0,20); tt3=O(3.0)+tt(do)[:len(oL)]/_PL[4].get('st',1)
pan_env=np.cos(np.radians((np.interp(tt3,_TO,_TA)-3)*170))
put(oL*.22*(0.6+0.4*pan_env),NT(3.0),1,-.5,raw=True); put(oL*.22*(0.6-0.4*pan_env),NT(3.0),1,.5,raw=True)
ang=lambda t:(t-3)*170+(1-(1-min(1,(t-3)/.4))**3)*-90
for i in range(5):
    prev=None
    for s in np.arange(3.35,4.75,.005):
        a=math.radians(ang(s)+i*72); v=math.sin(a)
        if prev is not None and prev<.995<=v:
            x=math.cos(a); put(whoosh(.28,600,2800,.7),s-.12,.45,x*.8); put(glock(hz([84,86,88,91,93,96][i]),.6),s,.12,x*.8)
        prev=v
# bottle pop + fizz
t=tt(.12); pop=np.sin(2*np.pi*np.cumsum(500*np.exp(-t*12)+150)/SR)*np.exp(-t/.03)+hp(rng.standard_normal(len(t)))*np.exp(-t/.004)

t=tt(1.0); fz=hp(hp(rng.standard_normal(len(t))))*(rng.random(len(t))<.08)*np.exp(-t/.4)

# collapse into logo (reverse whoosh) + reveal
put(whoosh(.32,4000,250),4.74,.7)
put(bell(hz(72),3),5.02,.35); put(cymbal(1.2)[::-1],3.82,.25)
# S4: logo flip, light sweep, pill boing, typing
put(whoosh(.5,300,2200),5.05,.5)
gliss([84,86,88,91,93,96,98,100],5.6,.05,.2,0)
put(boing(220,.6),5.5,.45); put(jingle(.2),5.5,.5)
for i in range(34): put(tick(3200+rng.uniform(-300,300)),5.85+i*.4/34,.12,rng.uniform(-.3,.3))
# cut whooshes
for c in (6.22,7.92,9.72,11.42): put(xwhoosh(.32,300,5000,.9),c,.6)
# S5: letters fall (whistle) and land (thock + glock ping), frame draw gliss, plaque swish
notes=[72,74,76,79,81,84]
for i in range(6):
    t0=6.3+i*.09; land=t0+.22
    put(whistle(1800-i*60,700,.22),t0,.13,(i-2.5)/4)
    put(thock(150+i*8),land,.75,(i-2.5)/4); put(glock(hz(notes[i]+12),.7),land,.2,(i-2.5)/4); put(jingle(.12),land,.25)
gliss([72,76,79,84,88,91,96],6.95,.07,.22,0)
put(xwhoosh(.35,400,2000,.8),7.22,.5)
put(bell(hz(84),1.5),7.5,.18)
# S6: title, plaques, counter, tabs, santa hat, bottle rises, "une bouteille offerte"
put(xwhoosh(.3,500,2500,.6),8.0,.4)
put(whoosh(.4,200,3000),8.03,.55,-.8); put(whoosh(.4,200,3000),8.08,.55,.8)
put(whistle(600,2400,.25),8.35,.2)
last=-1
for s_ in np.arange(8.35,8.91,.002):
    k=1-(1-min(1,(s_-8.35)/.55))**3; v=round(k*10)
    if v!=last: put(tick(2400+v*90),s_,.32); last=v
put(bell(hz(84),2),8.9,.35,-.5); put(bell(hz(88),2),8.93,.35,.5); put(jingle(.2),8.91,.6)
put(shake(.4,.5,18),9.0,1,-.6); put(glock(hz(91),.8),9.02,.25,-.6)
put(whistle(500,1500,.3),9.1,.3); put(xwhoosh(.35,200,2500,.8),9.1,.5)
put(thock(140),9.36,.6)
t=tt(.12); pop=np.sin(2*np.pi*np.cumsum(500*np.exp(-t*12)+150)/SR)*np.exp(-t/.03)+hp(rng.standard_normal(len(t)))*np.exp(-t/.004)
put(pop,9.4,.8)
t=tt(1.2); fz=hp(hp(rng.standard_normal(len(t))))*(rng.random(len(t))<.08)*np.exp(-t/.5); put(fz,9.42,.45)
put(boing(300,.5),9.33,.3); gliss([72,76,79,84,88,91],9.42,.05,.25)
for f,g in ((72,.3),(76,.25),(79,.25)): put(bell(hz(f+12),2.5),9.45,g)
put(shake(.8,.6,18),9.45,1)
# S7: title, "a partir du", calendar pop, page flips, 13 glow
put(xwhoosh(.3,400,2600,.6),9.85,.4)
put(whoosh(.35,300,3000),10.0,.55,-.7); put(jingle(.2),10.2,.45,-.3)
put(boing(280,.4),10.22,.35)
for i in range(4): put(pageflip(),10.45+i*.15,.55,.1); put(tick(1800),10.58+i*.15,.15)
put(bell(hz(79),3),11.05,.4); gliss([88,91,96,100],11.05,.04,.15)
put(jingle(.2),11.3,.35,.3)
# S8: photo reveal, pin falls, lands, bounces, ripple, wave, typing
put(cymbal(1.0)[::-1]*.6,10.6,.35); gliss([79,84,88,91],11.5,.06,.12)
put(whistle(2200,600,.18),11.6,.25)
put(drop(900,220,.2),11.78,.7); put(bell(hz(76),1.5),11.78,.25)
put(drop(700,260,.12),11.96,.35); put(drop(600,300,.08),12.05,.18)
gliss([79,84,88],11.86,.18,.12)
t=tt(.6); lw=onepole_lp(rng.standard_normal(len(t)),900)*np.sin(np.pi*t/.6)**2*3; put(lw,11.7,.6)
for i in range(40): put(tick(2900+rng.uniform(-300,300)),11.95+i*.55/40,.1,rng.uniform(-.3,.3))
# S9: riser into lock, snaps, final lock, CTA, joyeuses fetes
d=NT(13.25)-NT(12.5); t=tt(d); n=bp_sweep(rng.standard_normal(len(t)),300,7000,1.0)*(t/d)**2; put(n,12.5,.8)
sh=shake(d,.5,24); put(sh*(tt(d)[:len(sh)]/d),12.5,1)
gliss([60,64,67,72,76,79,84,88],12.85,.05,.22)
for land in (12.9,12.95,13.0,13.05,13.08,13.1,13.12,13.14,13.15,13.18,13.22):
    put(click(),land,.5,rng.uniform(-.6,.6)); put(jingle(.1),land,.2,rng.uniform(-.6,.6))
for f,g in ((60,.4),(64,.3),(67,.3),(72,.35),(84,.25)): put(bell(hz(f+12),4),13.25,g)
put(cymbal(2.5),13.25,.8); put(shake(1.2,.6,16),13.25,1)
put(boing(330,.4),13.55,.3); put(bell(hz(91),2),13.6,.3)
gliss([84,88,91,96,100,103],13.85,.05,.18,.2)

# ---------- master ----------
mix=np.stack([L,Rt],1)
fade=np.ones(N); fn=int(.5*SR); fade[-fn:]=np.linspace(1,0,fn)
mix*=fade[:,None]
mix=np.tanh(mix/ np.max(np.abs(mix))*1.6)/np.tanh(1.6)*.9
w=wave.open('sound.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
print('ok')
