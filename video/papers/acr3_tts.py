import json, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
# shot, spoken, caption words (| = new caption group), pause after
L = [('mic', "Same molecule.", "Same molecule.", .5), ('mic', "Different crystals.", "Different crystals.", .45), ('mic', "Can we choose which one we get?", "Can we choose|which one we get?", .4),
 ('one', "It is called acridine. It is small and flat, like a tile.", "It is called acridine.|It is small and flat,|like a tile.", .25),
 ('walls', "Lay the tiles in different ways, and you get different crystals.", "Lay the tiles|in different ways,|and you get|different crystals.", .5),
 ('viii', "For form eight, nobody had solved the structure. So we started in the lab. We grew a crystal, and solved it with X-rays.", "For Form VIII,|nobody had solved|the structure.|So we started in the lab.|We grew a crystal,|and solved it|with X-rays.", .4),
 ('bridge', "Now seven structures are known. And with theory, we can learn more about them.", "Now 7 structures|are known.|And with theory,|we can learn more|about them.", .4),
 ('snap', "First, could there be other crystals? Our method uses geometry. It does not compute any energy.", "First, could there be|other crystals?|Our method|uses geometry.|It does not compute|any energy.", .2),
 ('cards', "It proposed fifteen crystals. The seven known structures were all there. And one of the others, close in energy, could be a new form.", "It proposed|15 crystals.|The 7 known structures|were all there.|And one of the others,|close in energy,|could be a new form.", .4),
 ('rank', "Then, which one is the most stable?", "Then, which one|is the most stable?", .4),
 ('tools', "We use a model from our Mol Cryst database, powered by our A M L P code.", "We use a model|from our MolCryst database,|powered by our AMLP code.", .5),
 ('heat', "We simulate each form at different temperatures, and compare their free energies.", "We simulate each form|at different temperatures,|and compare|their free energies.", .3),
 ('plot', "At room temperature, our simulations find that form three is the most stable. The six forms we computed are within four kilojoules per mole, which is normal for crystals of the same molecule.", "At room temperature,|our simulations find that|Form III is|the most stable.|The 6 forms we computed|are within 4 kJ/mol,|which is normal for crystals|of the same molecule.", .45),
 ('two', "So, can we choose which one grows? Back in the lab, we add a molecule that is almost the same as acridine: anthracene.", "So, can we choose|which one grows?|Back in the lab,|we add a molecule|that is almost the same|as acridine:|anthracene.", .3),
 ('guest', "With five percent, it favors form two. Here is form two, grown with anthracene, under the microscope.", "With 5%,|it favors Form II.|Here is Form II,|grown with anthracene,|under the microscope.", .4),
 ('why', "And theory helps us understand why. Anthracene costs less energy in form two than in most of the other forms.", "And theory helps us|understand why.|Anthracene costs|less energy in Form II|than in most|of the other forms.", .5),
 ('limit', "It does not always work. We tried eighteen additives, and seven had no effect.", "It does not always work.|We tried 18 additives,|and 7 had no effect.", .3),
 ('end', "Experiments and theory, working together. The paper is out now, in Crystal Growth and Design.", "Experiments and theory,|working together.|The paper is out now,|in Crystal Growth|& Design.", .3)]
k = Kokoro('/home/claude/vid/k.onnx', '/home/claude/vid/v.bin'); sr = 24000; t = .12; buf = [np.zeros(int(sr*t), np.float32)]; caps = []; shots = {}
for n, (s, say, cap, gap) in enumerate(L):
    a, _ = k.create(say, voice='af_heart', speed=1.08, lang='en-us'); nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0]-300):nz[-1]+900].astype(np.float32); d = len(a)/sr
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
