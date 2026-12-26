"""Music and effects made from scratch, cut to the shots, under the voice."""
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
T = json.load(open('v/acr2/t.json')); sr = 48000; n = int(T['total']*sr); t = np.arange(n)/sr; rng = np.random.default_rng(1); L = np.zeros((n, 2)); sh = {s['name']: s['t0'] for s in T['shots']}
cap = lambda w, a=0: next(c['t0'] for c in T['caps'] if c['s'].startswith(w) and c['t0'] >= a)
lp = lambda x, f: sosfilt(butter(2, f, fs=sr, output='sos'), x); hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=sr, output='sos'), x)
def put(x, at, g=1, pan=0):
    i = int(at*sr); 
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), n-i)
    if m > 0: L[i:i+m, 0] += g*x[:m]*(1-max(0, pan)); L[i:i+m, 1] += g*x[:m]*(1+min(0, pan))
env = lambda d, a=.005: (lambda q: np.minimum(1, q/a)*np.exp(-q/d))
hz = lambda m: 440*2**((m-69)/12)
def kick(): q = np.arange(int(.38*sr))/sr; return np.sin(2*np.pi*(46*q+9*(1-np.exp(-q*28))))*np.exp(-q*9)
def hat(): q = np.arange(int(.05*sr))/sr; return hp(rng.normal(0, 1, len(q)), 8000)*np.exp(-q*90)
def pluck(m, d=.5): q = np.arange(int(1.3*sr))/sr; f = hz(m); x = sum(np.sin(2*np.pi*f*k*q+k)/k**1.7*np.exp(-q*(2.2+k*1.6)/d) for k in range(1, 7)); return x*np.minimum(1, q/.004)
def boom(): q = np.arange(int(1.8*sr))/sr; return np.sin(2*np.pi*(34*q+7*(1-np.exp(-q*16))))*np.exp(-q*2.4)+.35*lp(rng.normal(0, 1, len(q)), 700)*np.exp(-q*9)
def whoosh(d=.7): q = np.linspace(0, 1, int(d*sr)); x = rng.normal(0, 1, len(q)); return (lp(hp(x, 300), 2600)*q**3*(1-q)**.25)*1.7
# chords, one per 4 beats at 104 bpm: tense at first, open at the answer
bt = 60/104; prog = [(45, 57, 60, 64), (41, 57, 60, 65), (38, 57, 62, 65), (40, 56, 59, 64)]; good = [(41, 60, 65, 69), (43, 59, 67, 71), (45, 60, 64, 72), (48, 60, 67, 76)]
start, drop, win = sh['one'], sh['walls'], 0; k = 0; x = 0.
while x < T['total']-1.2:
    ch = (good if x >= win-.1 else prog)[k//8 % 4]; b = k*bt/2; x = b
    if k % 8 == 0:
        q = np.arange(int(4.3*bt*sr))/sr; pad = sum(np.sin(2*np.pi*hz(m)*q*(1+dt)+m)*(1/(i+1.5)) for i, m in enumerate(ch) for dt in (-.0016, .0019)); put(lp(pad, 1500)*np.minimum(1, q/.5)*np.minimum(1, (q[-1]-q)/.5), b, .055); 
        sub = np.sin(2*np.pi*hz(ch[0]-12)*q)*np.minimum(1, q/.04)*np.exp(-q*.6); put(sub, b, .16 if b > start else .07)
    if b > start: put(pluck(ch[1+(k*3) % 3]+12*(k % 4 == 3)), b, .05, [-.5, .4, -.2, .5][k % 4])
    if b > drop and not (sh['reg']-.1 < b < cap('Step 1')-.1) and b < sh['end']+2:
        if k % 4 == 0: put(kick(), b, .22)
        if k % 2: put(hat(), b, .022, .3)
    k += 1
for s in T['shots'][1:]: put(whoosh(.5), s['t0']-.42, .09, rng.uniform(-.4, .4))
tick = lambda f=1700: (lambda q: np.sin(2*np.pi*f*q)*np.exp(-q*70)+.4*np.sin(2*np.pi*f*.5*q)*np.exp(-q*40))(np.arange(int(.12*sr))/sr)
wood = lambda: (lambda q: np.sin(2*np.pi*(420+rng.uniform(-60, 60))*q)*np.exp(-q*48))(np.arange(int(.16*sr))/sr)
for w0 in (cap('Lay'), cap('in different'), cap('and you get')):
    for i in range(14): put(wood(), w0+.05+i*.08, .07, rng.uniform(-.7, .7))
for i in range(22): put(wood(), cap('We grew')+i*.06, .07, rng.uniform(-.7, .7))
for i in range(15): put(tick(1100+35*i), cap('15 cr')-.35+i*.05, .035, (i % 3-1)*.5)
for i in range(18): put(tick(1000+25*i), cap('We tried')-.9+i*.04, .03, (i % 6-2.5)*.25)
for w in ('only geometry', 'and solved', 'The 7', 'And the 8', 'add the bonds', 'add the nei', 'remove', 'Now it', '4 kJ', 'takes 10', 'anthracene', 'and Form II', 'and 7'):
    c_ = cap(w); [put(pluck(x, .7), c_-.02+j*.05, .10, (j-1)*.4) for j, x in enumerate((72, 76, 79))]
put(boom(), sh['end']-.02, .3)
ir = rng.normal(0, 1, (int(1.4*sr), 2))*np.exp(-np.arange(int(1.4*sr))/sr*3.6)[:, None]; wet = np.stack([fftconvolve(L[:, c], ir[:, c])[:n] for c in (0, 1)], 1); L += wet*.010
v, vs = sf.read('v/acr2/voice.wav'); v = np.interp(t, np.arange(len(v))/vs, v); e = lp(np.abs(v), 6); duck = 1-.5*np.clip(e/.05, 0, 1); M = L*duck[:, None]*.55+np.stack([v, v], 1)*.95
M *= np.minimum(1, (T['total']-t)/.9)[:, None]; M = np.tanh(M*1.05); M *= .93/np.abs(M).max(); sf.write('v/acr2/mix.wav', M, sr); print('voice/music rms', np.sqrt((v[v != 0]**2).mean()), np.sqrt(((L*duck[:, None]*.8)**2).mean()))
