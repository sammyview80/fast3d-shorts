"""Finds faults in the finished film that an eye can miss: hard cuts, frozen frames, brightness swings, dark or burnt frames, a bad loop. Makes contact sheets."""
import sys
import cv2, numpy as np
from .film import load, shots, end
def run(path):
    F=load(); S=shots(); N=end(); CUBE={k for s,n in zip(S,S[1:]) if s['join']=='cube' for k in range(n['start'],n['start']+s['overlap'])}
    c=cv2.VideoCapture(path); y=[];T=[];i=0
    while True:
        ok,f=c.read()
        if not ok: break
        y.append(cv2.cvtColor(cv2.resize(f,(90,160),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32))
        if i%24==12: T.append(cv2.putText(cv2.resize(f,(200,356),interpolation=cv2.INTER_AREA),f"{i/24:.1f}",(5,20),0,.55,(0,255,0),2))
        i+=1
    y=np.array(y); assert len(y)>8,'cannot read the film'
    m=y.mean((1,2)); b=round(160*F.CAPTION_Y if hasattr(F,'CAPTION_Y') else 124.8); p=np.delete(y,slice(b-7,b+7),1)   # the caption band would look like cuts and hide freezes
    d=np.abs(np.diff(p,axis=0)).mean((1,2)); bad=0
    def say(name,L):
        nonlocal bad; bad+=bool(L); print(('PROBLEM ' if L else 'ok      ')+name,L or '')
    def runs(k): k=sorted(k); g=np.split(np.array(k,int),np.where(np.diff(k)>1)[0]+1) if k else []; return [(int(a[0]),int(a[-1])) for a in g]
    say(f'frame count {len(y)} of {N}',[] if len(y)==N else [len(y)-N])
    # a cut is one change far above those just before and after it; a fast move or a dissolve spreads over several frames
    near=lambda k: max(d[max(0,k-2):k].max(initial=0),d[k+1:k+3].max(initial=0))
    say('hard cuts (frame, change)',[(k+1,round(float(v),1)) for k,v in enumerate(d) if v>8 and v>2.2*near(k)])
    # film grain differs in every frame but does not grow with time, a slow drift does: compare 4 frames apart on a coarse grid
    q=np.array([cv2.resize(a,(18,29),interpolation=cv2.INTER_AREA) for a in p]); e=np.abs(q[4:]-q[:-4]).mean((1,2))
    say('frozen for 5 frames or more (from, to)',[(a,b+4) for a,b in runs(np.where(e<.25)[0].tolist())])
    if F.LOOP:   # last frame to first frame must look like any other step from one frame to the next
        g=float(np.abs(p[0]-p[-1]).mean()); say(f'loop: last to first frame changes by {g:.1f}, a normal step by {np.median(d):.1f}',[round(g,1)] if g>max(8,2.5*np.percentile(d,90)) else [])
    sw=[];ref=m[0];dr=0
    for k,v in enumerate(m):
        if k in CUBE: continue   # the black round the cube is meant
        if v-ref>=20 and dr!=1: sw.append(k);dr=1
        elif ref-v>=20 and dr!=-1: sw.append(k);dr=-1
        ref=(max if dr==1 else min)(ref,v) if dr else ref
    w=[a for a in sw if sum(a<=b<a+24 for b in sw)>2]
    say('strobing: more than 2 brightness swings of 20 or more in a second (from frame)',w); print('        all swings at frames',sw)
    say('dark frames, mean below 70 (from, to)',runs([k for k,v in enumerate(m) if v<70 and k not in CUBE]))
    say('too bright frames, mean above 190 (from, to)',runs([k for k,v in enumerate(m) if v>190]))
    for s in S: a=m[s['start']:s['start']+s['frames']]; print('        take',s['id'],'brightness %.0f to %.0f'%(a.min(),a.max()),'' if 90<=a.mean()<=170 else 'mean %.0f is outside 90 to 170'%a.mean()) if len(a) else None
    for n in range(0,len(T),40):
        t=T[n:n+40]; t+=[np.zeros_like(T[0])]*(-len(t)%10); cv2.imwrite(f"out/film_{n//40}.jpg",np.vstack([np.hstack(t[a:a+10]) for a in range(0,len(t),10)]))
    print('CHECK',f'{bad} PROBLEMS' if bad else 'PASSED'); sys.exit(bad>0)
