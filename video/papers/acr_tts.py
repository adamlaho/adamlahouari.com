import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
# shot, spoken, caption words (| = new caption group), pause after
L = [('hook', "One small molecule. Eight different crystals.", "One small molecule.|Eight different crystals.", .3),
 ('one', "This is acridine. In a crystal, it can pack in many ways.", "This is acridine.|In a crystal,|it can pack|in many ways.", .2),
 ('II', "This is form two.", "This is Form II.", .15),
 ('IV', "This is form four.", "This is Form IV.", .15),
 ('VIII', "And form eight. It was already known, but nobody had its structure. We grew a crystal, and solved it.", "And Form VIII.|It was already known,|but nobody had|its structure.|We grew a crystal,|and solved it.", .3),
 ('tie', "Which one is the most stable? At room temperature, six of them are within four kilojoules per mole. Almost a tie.", "Which one|is the most stable?|At room temperature,|six of them are within|4 kJ/mol.|Almost a tie.", .3),
 ('add', "So a small push can change the result. We added five percent of another molecule. With anthracene, form two appears.", "So a small push|can change the result.|We added 5%|of another molecule.|With anthracene,|Form II appears.", .3),
 ('limit', "But it is not magic. We tried eighteen additives, and seven did nothing.", "But it is not magic.|We tried 18 additives,|and 7 did nothing.", .3),
 ('end', "The paper is out now, in Crystal Growth and Design.", "The paper is out now,|in Crystal Growth|& Design.", .2)]
k = Kokoro('/home/claude/vid/k.onnx', '/home/claude/vid/v.bin'); sr = 24000; t = .12; buf = [np.zeros(int(sr*t), np.float32)]; caps = []; shots = {}
for n, (s, say, cap, gap) in enumerate(L):
    a, _ = k.create(say, voice='am_michael', speed=1.16, lang='en-us'); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0]-300):nz[-1]+900].astype(np.float32); d = len(a)/sr
    # sentence breaks are the long silences: use them to place the groups that follow
    G = cap.split('|'); w = np.array([len(g)+(5 if g[-1] in '.?,' else 1) for g in G], float); 
    e = np.convolve(np.abs(a), np.ones(480)/480, 'same'); q = e < .012; runs = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j-i > sr*.07 and i > 0 and j < len(q)-200: runs.append((j/sr, (j-i)/sr))
            i = j
        else: i += 1
    st = np.r_[0, np.cumsum(w)[:-1]]/w.sum()*d
    for z in range(1, len(G)):
        if G[z-1][-1] in '.?,' and runs:
            c = min(runs, key=lambda r: abs(r[0]-st[z])-r[1]); 
            if abs(c[0]-st[z]) < .45: st[z:] = c[0]+(st[z:]-st[z])*(d-c[0])/(d-st[z])
    for z, g in enumerate(G): caps.append(dict(s=g, t0=round(t+st[z], 3), t1=round(t+(st[z+1] if z+1 < len(G) else d+gap*.7), 3)))
    if s not in shots: shots[s] = t-(.1 if n else .12)
    buf += [a, np.zeros(int(sr*gap), np.float32)]; t += d+gap
buf.append(np.zeros(int(sr*1.6), np.float32)); a = np.concatenate(buf); a *= .89/np.abs(a).max(); T = len(a)/sr; os.makedirs('v/acr', exist_ok=True); sf.write('v/acr/voice.wav', a, sr)
names = list(shots); sh = [dict(name=s, t0=round(shots[s], 3), t1=round(shots[names[i+1]] if i+1 < len(names) else T, 3)) for i, s in enumerate(names)]
json.dump(dict(total=T, shots=sh, caps=caps), open('v/acr/t.json', 'w'), indent=0, ensure_ascii=False); print(round(T, 1), [(s['name'], round(s['t1']-s['t0'], 1)) for s in sh]); [print(c['t0'], c['s']) for c in caps]
