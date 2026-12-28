"""よけ方を計算する: 弾に当たらず、できるだけ弾の近くを通る道を選ぶ"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from danmaku import *
PADS=[0,128,64,32,16,160,96,144,80]
def plan(pat,dur,box,px,py,gap=0,hold=(None,None)):
    m=Model(pat,dur,box,px,py,gap); F=[]
    while m.dur>0: F.append(m.bullets())
    n=len(F); BL,BR,BT,BB=box; bad=[]; near=[]
    for f in F:
        B=set();G={}
        for x,y in f:
            for dx in range(-9,10):
                for dy in range(-9,10):
                    q=(x+dx,y+dy)
                    if not(BL<=q[0]<=BR and BT<=q[1]<=BB):continue
                    d=max(abs(dx),abs(dy))
                    if d<=3:B.add(q)
                    else:G[q]=max(G.get(q,0),10-d)
        bad.append(B);near.append(G)
    # 後ろから「生き残れる場所」を求め、前から点数の高い道を選ぶ
    pos=[(x,y) for x in range(BL,BR+1) for y in range(BT,BB+1)]
    ok=[None]*(n+1); ok[n]=set(pos)
    for i in range(n-1,-1,-1):
        s=set()
        for q in pos:
            for p in PADS:
                r=step(q[0],q[1],p,i&255,box)
                if r in ok[i+1] and r not in bad[i]: s.add(q);break
        ok[i]=s
    if (px,py) not in ok[0]:return None
    beam={(px,py,0):(0,None)}; hist=[]
    cx,cy=(BL+BR)//2,(BT+BB)//2
    for i in range(n):
        nb={}
        for (x,y,lp),(sc,_) in beam.items():
            for p in PADS:
                r=step(x,y,p,i&255,box)
                if r in bad[i] or r not in ok[i+1]:continue
                v=sc+near[i].get(r,0)*0.6-(0.9 if p!=lp else 0)-(abs(r[0]-cx)+abs(r[1]-cy))*0.02-(0.15 if p else 0)
                k=(r[0],r[1],p)
                if k not in nb or nb[k][0]<v:nb[k]=(v,(x,y,lp))
        top=dict(sorted(nb.items(),key=lambda t:-t[1][0])[:500]); hist.append(top); beam=top
    k=max(beam,key=lambda t:beam[t][0]); out=[];pp=[]
    for i in range(n-1,-1,-1): out.append(k[2]);pp.append(k[:2]);k=hist[i][k][1]
    return out[::-1],pp[::-1],max(len(f) for f in F),sum(map(len,F))/n
R=[(0,6,(0x4C,0xAC,0xA0,0xE0),0x7C,0xC0,0),(1,7,(0x4C,0xAC,0xA0,0xE0),0x7C,0xC0,0),(2,8,(0x80,0xAC,0xA0,0xE0),0x94,0xC0,0)]
if __name__=='__main__':
    import json; i=int(sys.argv[1]); r=plan(*R[i]); 
    if r is None: print(i,'よけられない'); sys.exit()
    o,pp,mx,av=r; print(i,'よけられた %dフレーム 弾 最大%d 平均%.1f 向きの変更%d'%(len(o),mx,av,sum(a!=b for a,b in zip(o,o[1:])))); json.dump(dict(pad=o,pos=pp),open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../out/dodge%d.json'%i,'w'))
