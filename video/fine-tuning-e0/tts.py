import json, numpy as np, soundfile as sf, re
from kokoro_onnx import Kokoro
k=Kokoro('k.onnx','v.bin')
# (scene, spoken, caption)
L=[
(0,"Same AI model. Same training data.","Same AI model.\nSame training data."),
(0,"One simulation holds. The other falls apart.","One simulation holds.\nThe other falls apart."),
(0,"The difference? A single setting.","The difference?\nA single setting."),
(1,"It is called E zero: the energy of one atom, all alone.","It is called E₀: the energy\nof one atom, all alone."),
(1,"The model starts from there, and learns the bonds on top.","The model starts from there,\nand learns the bonds on top."),
(2,"The shortcut is to take an average from your data.","The shortcut: take an average\nfrom your data."),
(2,"But in the data, the atoms are already bonded. So the bonds leak into E zero.","But those atoms are already bonded.\nSo the bonds leak into E₀."),
(2,"For carbon, the average is wrong by seven electron volts. That is about two carbon carbon bonds.","For carbon it is wrong by 7 eV:\nabout two C–C bonds."),
(3,"A new study from the MACE developers tested this on ice.","A new study from the MACE\ndevelopers tested this on ice."),
(3,"With the average, all three fine-tuning methods broke the crystal, at only one hundred kelvin.","With the average, all three methods\nbroke the crystal, at only 100 K."),
(3,"With E zero corrected using the model itself, all three held.","With E₀ corrected using the\nmodel itself, all three held."),
(4,"And a second trap. Good errors do not mean a safe model.","Second trap: good errors do\nnot mean a safe model."),
(4,"At high pressure, simple fine-tuning gave thirty-four percent of impossible structures. Before, it was ten.","Simple fine-tuning: 34% impossible\nstructures. Before it: 10%."),
(4,"Replaying some of the old training data brings it back to about ten.","Replaying old training data\nbrings it back to about 10%."),
(5,"Now, the doubts. Only one type of model was tested, by a team that builds it.","The doubts. Only one type of model,\ntested by a team that builds it."),
(5,"Stable only means that the ice did not break. Not that it melts when it should.","Stable means the ice did not break.\nNot that it melts when it should."),
(5,"And no crystal of a drug-like molecule was tried.","And no crystal of a drug-like\nmolecule was tried."),
(6,"So, before you blame the method, check your E zero.","Before you blame the method,\ncheck your E₀."),
]
sr=24000; out=[]; t=0.35; segs=[]; prev=0; buf=[np.zeros(int(sr*t),np.float32)]
for sc,say,cap in L:
    if sc!=prev: g=.45; buf.append(np.zeros(int(sr*g),np.float32)); t+=g; prev=sc
    a,_=k.create(say.replace('E zero','E-zero'),voice='am_michael',speed=1.17,lang='en-us')
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-600):nz[-1]+1500].astype(np.float32)
    d=len(a)/sr; segs.append(dict(scene=sc,cap=cap,t0=round(t,3),t1=round(t+d,3))); buf+= [a,np.zeros(int(sr*.16),np.float32)]; t+=d+.16
buf.append(np.zeros(int(sr*2.2),np.float32)); a=np.concatenate(buf); a=a/np.abs(a).max()*.89; sf.write('voice.wav',a,sr)
json.dump(dict(total=len(a)/sr,segs=segs),open('t.json','w'),ensure_ascii=False,indent=0); print(len(a)/sr); [print(s['scene'],s['t0'],s['t1'],s['cap'].replace('\n',' ')) for s in segs]
