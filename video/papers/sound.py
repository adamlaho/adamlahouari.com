"""Music and effects made from scratch, cut to the shots, under the voice."""
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
T = json.load(open('v/pilot/t.json')); sr = 48000; n = int(T['total']*sr); t = np.arange(n)/sr; rng = np.random.default_rng(1); L = np.zeros((n, 2)); sh = {s['name']: s['t0'] for s in T['shots']}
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
start, drop, win = cap('But a new'), sh['A'], cap('9 out of 9'); k = 0; x = 0.
while x < T['total']-1.2:
    ch = (good if x >= win-.1 else prog)[k//8 % 4]; b = k*bt/2; x = b
    if k % 8 == 0:
        q = np.arange(int(4.3*bt*sr))/sr; pad = sum(np.sin(2*np.pi*hz(m)*q*(1+dt)+m)*(1/(i+1.5)) for i, m in enumerate(ch) for dt in (-.0016, .0019)); put(lp(pad, 1500)*np.minimum(1, q/.5)*np.minimum(1, (q[-1]-q)/.5), b, .055); 
        sub = np.sin(2*np.pi*hz(ch[0]-12)*q)*np.minimum(1, q/.04)*np.exp(-q*.6); put(sub, b, .16 if b > start else .07)
    if b > start: put(pluck(ch[1+(k*3) % 3]+12*(k % 4 == 3)), b, .05, [-.5, .4, -.2, .5][k % 4])
    if b > drop and not (cap('Ranking')-.2 < b < sh['end']-.1):
        if k % 2 == 0: put(kick(), b, .34)
        put(hat(), b+bt/4*(k % 2), .035, .3)
    k += 1
for s in T['shots'][1:]: put(whoosh(), s['t0']-.6, .20, rng.uniform(-.4, .4))
for a, g in ((cap('vanished'), .75), (cap('But a new'), .5), (sh['A'], .45), (sh['B'], .4), (cap('Less than'), .5), (win, .7), (sh['end'], .4)): put(boom(), a-.02, g)
# pellets scattering
for i in range(70): put(pluck(rng.integers(84, 104), .12), cap('vanished')+.05+rng.exponential(.45), .018, rng.uniform(-.8, .8))
ir = rng.normal(0, 1, (int(1.4*sr), 2))*np.exp(-np.arange(int(1.4*sr))/sr*3.6)[:, None]; wet = np.stack([fftconvolve(L[:, c], ir[:, c])[:n] for c in (0, 1)], 1); L += wet*.010
v, vs = sf.read('v/pilot/voice.wav'); v = np.interp(t, np.arange(len(v))/vs, v); e = lp(np.abs(v), 6); duck = 1-.5*np.clip(e/.05, 0, 1); M = L*duck[:, None]*.42+np.stack([v, v], 1)*.95
M *= np.minimum(1, (T['total']-t)/.9)[:, None]; M = np.tanh(M*1.05); M *= .93/np.abs(M).max(); sf.write('v/pilot/mix.wav', M, sr); print('voice/music rms', np.sqrt((v[v != 0]**2).mean()), np.sqrt(((L*duck[:, None]*.8)**2).mean()))
