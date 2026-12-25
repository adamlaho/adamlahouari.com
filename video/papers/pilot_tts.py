import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
# shot, spoken, caption words (| = new caption group), pause after
L = [('hook', "In 1998, the capsules of an H I V drug vanished from pharmacies.", "In 1998,|the capsules|of an HIV drug|vanished|from pharmacies.", .22),
 ('hook2', "The molecule was the same. But a new crystal had appeared.", "The molecule|was the same.|But a new crystal|had appeared.", .3),
 ('one', "This is resorcinol, a simple molecule, and the space it fills inside a crystal.", "This is resorcinol,|a simple molecule,|and the space it fills|inside a crystal.", .15),
 ('one', "The red spots are where it holds on to its neighbours.", "The red spots|are where it holds on|to its neighbours.", .25),
 ('A', "Pack it like this, you get one crystal.", "Pack it like this,|you get one crystal.", .12),
 ('B', "Pack it like that, you get another.", "Pack it like that,|you get another.", .25),
 ('gap', "The difference in energy? Less than five kilojoules per mole.", "The difference|in energy?|Less than|5 kJ/mol.", .25),
 ('fly', "A I models can compute it. But the best general one found the stable crystal for only six molecules out of nine.", "AI models|can compute it.|But the best general one|found the stable crystal|for only 6 molecules|out of 9.", .2),
 ('nine', "So we retrained one, on each molecule. Nine out of nine.", "So we retrained one,|on each molecule.|9 out of 9.", .35),
 ('limit', "Ranking all the forms in the right order is still hard.", "Ranking all the forms|in the right order|is still hard.", .2),
 ('end', "But the models are free. And you can run these crystals in your browser.", "But the models are free.|And you can run|these crystals|in your browser.", .1)]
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
buf.append(np.zeros(int(sr*1.6), np.float32)); a = np.concatenate(buf); a *= .89/np.abs(a).max(); T = len(a)/sr; os.makedirs('v/pilot', exist_ok=True); sf.write('v/pilot/voice.wav', a, sr)
names = list(shots); sh = [dict(name=s, t0=round(shots[s], 3), t1=round(shots[names[i+1]] if i+1 < len(names) else T, 3)) for i, s in enumerate(names)]
json.dump(dict(total=T, shots=sh, caps=caps), open('v/pilot/t.json', 'w'), indent=0, ensure_ascii=False); print(round(T, 1), [(s['name'], round(s['t1']-s['t0'], 1)) for s in sh]); [print(c['t0'], c['s']) for c in caps]
