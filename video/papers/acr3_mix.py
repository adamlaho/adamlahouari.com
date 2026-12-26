"""Voice + effects tied to what moves on screen + a quiet background (no beat, no melody). All made from scratch."""
import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
D = 'v/acr3/'; T = json.load(open(D+'t.json')); sr = 48000; n = int(T['total']*sr); t = np.arange(n)/sr; rng = np.random.default_rng(4); FX = np.zeros((n, 2)); sh = {s['name']: s['t0'] for s in T['shots']}
cap = lambda w: next(c['t0'] for c in T['caps'] if c['s'].startswith(w))
f_ = lambda x, f, k='low', o=2: sosfilt(butter(o, f, k, fs=sr, output='sos'), x)
Q = lambda d: np.arange(int(d*sr))/sr
def put(x, at, g, pan=0):
    i = int(at*sr)
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), n-i)
    if m > 0: th = (pan+1)*np.pi/4; FX[i:i+m, 0] += g*1.41*np.cos(th)*x[:m]; FX[i:i+m, 1] += g*1.41*np.sin(th)*x[:m]
def modal(f, r, d, dur):
    q = Q(dur); x = sum(a*np.sin(2*np.pi*f*k*q+i)*np.exp(-q/(d/(1+.7*i))) for i, (k, a) in enumerate(r)); return x*np.minimum(1, q/.0015)
def clack():  # small ceramic tile put down
    x = modal(rng.uniform(780, 1150), ((1, 1), (2.32, .55), (4.25, .3), (6.6, .12)), .035, .22); c = f_(rng.normal(0, 1, len(x)), 2500, 'high')*np.exp(-Q(.22)*420); return x+.5*c
def pop(f=420): q = Q(.16); return np.sin(2*np.pi*(f*q+f*1.1*q**2/.16))*np.exp(-q*34)*np.minimum(1, q/.003)
def thud(): q = Q(.7); return np.sin(2*np.pi*(52*q+6*(1-np.exp(-q*30))))*np.exp(-q*7.5)+.35*f_(rng.normal(0, 1, len(q)), 900)*np.exp(-q*32)
def whoosh(d=.55, hi=2400): q = np.linspace(0, 1, int(d*sr)); x = rng.normal(0, 1, len(q)); return f_(f_(x, 350, 'high'), hi)*np.sin(np.pi*q**1.5)**2
def glass(f=880, d=.5): return modal(f, ((1, 1), (2.0, .35), (2.76, .25), (5.4, .1)), d, 1.8)
def tick(f=1900): return modal(f, ((1, 1), (2.7, .3)), .012, .08)
# --- effects, scene by scene
for w, g in (('Same mol', .5), ('Different', .55), ('Can we choose', .6)): put(thud(), cap(w)-.03, g); put(whoosh(.35), cap(w)-.30, .12)
for s in T['shots'][1:]: put(whoosh(.5, 1900), s['t0']-.3, .10, rng.uniform(-.4, .4))
for a, k in (('viii', 0), ('snap', 1), ('rank', 2), ('two', 3)): put(tick(1500+180*k), sh[a]+.35, .10, -.45+.3*k)          # red line moves on
a, b = cap('Lay')-.1, cap('and you')+.2
for i in range(6):
    for k in range(8): put(clack(), a+i*(b-a)/6+.22+k*.115+rng.uniform(-.02, .02), .10*(1 if k < 5 else .6), (-.5 if i % 2 == 0 else .5)+rng.uniform(-.15, .15))
put(pop(300), b+.25, .22)
put(pop(330), cap('nobody'), .25)
for k in range(24): put(clack(), cap('We grew')-.25+.25+k*1.3/24+rng.uniform(-.015, .015), .13, rng.uniform(-.7, .7))                 # Form VIII is built
put(glass(784, .5), cap('and solved'), .14); put(glass(1175, .5), cap('and solved')+.09, .10, .3)
put(pop(360), sh['bridge']+.12, .2)
z = cap('uses geo')
for k in range(4): put(whoosh(.42, 1500), z-3.62+k*.905+.02, .10, (-1)**k*.4)                                                                 # tiles turn, then lock
for k in range(4): put(clack(), z+.02+k*.03, .22, -.3+.2*k)
for i in range(15): put(pop(380+14*i), cap('15 cr')-.35+i*.05, .075, (i % 3-1)*.5)
for i in range(7): put(clack(), cap('The 7')+i*.13, .2, (i % 3-1)*.4)
put(whoosh(.6), cap('close in')-.15, .18); put(glass(988, .6), cap('close in')+.5, .12); put(glass(1480, .6), cap('close in')+.6, .08, .3)
for i in range(6): put(pop(330+20*i), sh['rank']+.1+i*.03, .05, (i % 2-.5))
put(pop(300), cap('from our Mol')-.1, .24, -.1); put(pop(400), cap('powered')-.1, .24, .1)
a, b = cap('We sim'), cap('and compare')+1.2; q = Q(b-a); u = q/q[-1]; ph = np.cumsum(rng.normal(0, 1, len(q))); 
r = f_(f_(rng.normal(0, 1, len(q)), 500, 'high'), 1500)*(.55+.45*np.sin(2*np.pi*(5*q+5*q*u)))*(.25+.75*u)*np.minimum(1, q/.4)*np.minimum(1, (q[-1]-q)/.4); put(r, a, .13)     # shaking grows with temperature
put(np.sin(2*np.pi*np.cumsum(110+110*u)/sr)*np.minimum(1, q/.5)*np.minimum(1, (q[-1]-q)/.5), a, .035)
put(whoosh(1.0, 1300), sh['plot']+.0, .10); put(tick(1200), cap('When it is cold')+.02, .12, -.3); put(tick(1500), cap('When it is warm')-.05, .12, .4); put(tick(1350), cap('And at room')-.05, .12)
put(pop(420), cap('are within')-.05, .2); put(thud(), cap('It is almost')-.05, .2)
put(pop(330), cap('we add')+.02, .26); put(glass(1175, .35), cap('anthracene'), .10, .4)
for k, g in ((0, .2), (.35, .2)): put(clack(), cap('With 5')+.62+k, g*1.6, -.3 if k == 0 else .3); put(whoosh(.5), cap('With 5')+.1+k, .08)
put(whoosh(.55), cap('it favors')+.8, .16); put(thud(), cap('it favors')+1.25, .22)
a = cap('than in')-.1; q = Q(.9); put(np.sin(2*np.pi*np.cumsum(180+260*np.linspace(0, 1, len(q))**.6)/sr)*np.sin(np.pi*np.linspace(0, 1, len(q)))**.7, a, .06); put(tick(1200), a+.85, .14)
for i in range(18): put(pop(400+10*i), cap('We tried')-.9+i*.04, .055, (i % 6-2.5)*.25)
for i in range(7): put(tick(800-20*i), cap('and 7')+i*.05, .13, (i-3)*.2)
put(thud(), cap('The paper')-.08, .42); [put(glass(f, .9), cap('The paper')+j*.07, .08, (j-1)*.4) for j, f in enumerate((587, 880, 1175))]
ir = rng.normal(0, 1, (int(.9*sr), 2))*np.exp(-np.arange(int(.9*sr))/sr*6)[:, None]; ir /= np.sqrt((ir**2).sum(0)); wet = np.stack([fftconvolve(FX[:, c], ir[:, c])[:n] for c in (0, 1)], 1); FX = FX+.22*wet
# --- background: soft air and one held open fifth that breathes
bg = np.zeros((n, 2))
for c in (0, 1):
    for i, (f, g) in enumerate(((73.42, .7), (110, .6), (146.83, .5), (220, .28), (293.66, .16), (440, .07))):
        w = .55+.45*np.sin(2*np.pi*t/(11+3.1*i)+i*1.7+c*.9); det = 1+(.0012 if c else -.0012); bg[:, c] += g*w*np.sin(2*np.pi*f*det*t+i+c)
    nz = rng.normal(0, 1, n); bg[:, c] += .9*f_(f_(nz, 250, 'high'), 900)*(.6+.4*np.sin(2*np.pi*t/9+c*2))
bg = f_(bg.T, 1400).T; bg /= np.sqrt((bg**2).mean()); bg *= (np.minimum(1, t/2.0)*np.minimum(1, (T['total']-t)/2.2))[:, None]
# --- voice: remove rumble, even out the level a little
v, vs = sf.read(D+'voice.wav'); v = resample_poly(v, 2, 1)[:n]; v = np.pad(v, (0, n-len(v))); v = sosfiltfilt(butter(2, 75, 'high', fs=sr, output='sos'), v)
e = np.sqrt(np.maximum(1e-9, sosfiltfilt(butter(1, 5, fs=sr, output='sos'), v**2))); act = e > .02; ref = np.sqrt((v[act]**2).mean()); v = v*np.clip((np.maximum(e, .03)/ref)**-.3, .7, 1.5); ref = np.sqrt((v[act]**2).mean())
sp = np.clip(sosfiltfilt(butter(1, 2.5, fs=sr, output='sos'), act.astype(float)), 0, 1)[:, None]
db = lambda x: 10**(x/20)
B = bg*ref*db(-25)*(1+.6*(1-sp)); F = FX*ref*7*(1-.35*sp); M = np.stack([v, v], 1)+B+F; M *= .7/np.abs(M).max(); sf.write(D+'raw.wav', M, sr, subtype='FLOAT')
r = lambda x: 20*np.log10(np.sqrt((x**2).mean())/ref); print('background vs voice dB', round(r(B[act]), 1), '| effects while speaking', round(r(F[act]), 1), '| loudest effect peak vs voice peak', round(20*np.log10(np.abs(F).max()/np.abs(v).max()), 1))
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', D+'raw.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(o[o.rindex('I:')+2:].split()[0])
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', D+'raw.wav', '-af', f'volume={-15.5-I}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=60:level=0,aresample=48000', '-c:a', 'pcm_s16le', D+'mix.wav'], check=True); print('raw LUFS', I)
