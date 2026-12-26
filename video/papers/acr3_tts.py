import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
# shot, spoken, caption words (| = new caption group), pause after
L = [('mic', "All these crystals are made of the same molecule.", "All these crystals|are made of|the same molecule.", .25),
 ('one', "It is called acridine. It is small and flat, like a tile.", "It is called acridine.|It is small and flat,|like a tile.", .25),
 ('walls', "Lay the tiles in different ways, and you get different crystals.", "Lay the tiles|in different ways,|and you get|different crystals.", .5),
 ('viii', "For form eight, nobody had solved the structure. We grew a crystal, and solved it.", "For Form VIII,|nobody had solved|the structure.|We grew a crystal,|and solved it.", .4),
 ('snap', "First question: can we predict these crystals? Our method uses geometry. It does not compute any energy.", "First question:|can we predict|these crystals?|Our method|uses geometry.|It does not compute|any energy.", .2),
 ('cards', "It proposed fifteen crystals. The seven known structures were all there. And among the others, one has an energy close to the known forms. It could be a new form.", "It proposed|15 crystals.|The 7 known structures|were all there.|And among the others,|one has an energy|close to the known forms.|It could be|a new form.", .4),
 ('rank', "Second question: which crystal is the most stable?", "Second question:|which crystal|is the most stable?", .3),
 ('tools', "We use a model from our Mol Cryst database, powered by our A M L P code.", "We use a model|from our MolCryst database,|powered by our AMLP code.", .5),
 ('heat', "We simulate them at different temperatures, and we compare their free energies.", "We simulate them|at different temperatures,|and we compare|their free energies.", .3),
 ('plot', "When it is cold, form two is the most stable. When it is warm, form three is the most stable. And at room temperature, the six forms we computed are within four kilojoules per mole.", "When it is cold,|Form II is|the most stable.|When it is warm,|Form III is|the most stable.|And at room temperature,|the 6 forms we computed|are within 4 kJ/mol.", .5),
 ('two', "Last question: can we choose which crystal grows? Take a tile that is almost the same: anthracene.", "Last question:|can we choose|which crystal grows?|Take a tile that is|almost the same:|anthracene.", .2),
 ('guest', "Mix in five percent, and it favors form two.", "Mix in 5%,|and it favors Form II.", 2.6),
 ('limit', "It does not always work. We tried eighteen additives, and seven had no effect.", "It does not always work.|We tried 18 additives,|and 7 had no effect.", .3),
 ('end', "The paper is out now, in Crystal Growth and Design.", "The paper is out now,|in Crystal Growth|& Design.", .3)]
k = Kokoro('/home/claude/vid/k.onnx', '/home/claude/vid/v.bin'); sr = 24000; t = .12; buf = [np.zeros(int(sr*t), np.float32)]; caps = []; shots = {}
for n, (s, say, cap, gap) in enumerate(L):
    a, _ = k.create(say, voice='am_michael', speed=1.14, lang='en-us'); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0]-300):nz[-1]+900].astype(np.float32); d = len(a)/sr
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
buf.append(np.zeros(int(sr*1.6), np.float32)); a = np.concatenate(buf); a *= .89/np.abs(a).max(); T = len(a)/sr; os.makedirs('v/acr3', exist_ok=True); sf.write('v/acr3/voice.wav', a, sr)
names = list(shots); sh = [dict(name=s, t0=round(shots[s], 3), t1=round(shots[names[i+1]] if i+1 < len(names) else T, 3)) for i, s in enumerate(names)]
json.dump(dict(total=T, shots=sh, caps=caps), open('v/acr3/t.json', 'w'), indent=0, ensure_ascii=False); print(round(T, 1), [(s['name'], round(s['t1']-s['t0'], 1)) for s in sh]); [print(c['t0'], c['s']) for c in caps]
