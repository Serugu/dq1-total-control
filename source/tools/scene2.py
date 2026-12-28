import sys,json; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from play import *; import danmaku as dm; from dodge import R as RD
p=Play(); OA=rd('cap_oam.bin'); lord=[OA[i:i+4] for i in range(0,256,4) if OA[i]<0xEF]; GM=[]
code,sym=dm.build(); up=[(0x400,bytes(code))]                       # 待ち時間に少しずつ送る
def hold(n):
    while n>12 and up:
        a,b=up[0]; k=min(len(b),n-4,250); p.ram(a,*b[:k]); n-=k+4
        if k==len(b):up.pop(0)
        else:up[0]=(a+k,b[k:])
    p.idle(n)
def type2(x,y,t,snd=0x90):                          # 2文字ずつ打つ
    t=t.replace('　',' ')
    for i in range(0,len(t),2):
        c=[p.tile(ch) if ch!=' ' else (0x5F,None) for ch in t[i:i+2]]
        if all(k[0]==0x5F for k in c):continue
        p.put(x+i,y,[k[0] for k in c])
        if any(k[1] for k in c): p.put(x+i,y-1,[k[1] or 0x5F for k in c])
        if snd and i%4==0: p.snd(snd)
def say(L,en,h,x=8,y=22,snd=0x90,clr=None):
    p.mark('SUB '+en)
    for i,l in enumerate(L): type2(x,y+2*i,l,snd)
    hold(h); p.mark('OFF')
def box(L=0,y=21):
    for r in range(y,y+2*L): p.fill(9,r,14,0x5F)
def rnd(i):
    pat,dur,b,px,py,gap=RD[i]; d=json.load(open(O+'dodge%d.json'%i)); p.ram(0x20,px,py); p.ram(0x24,pat,dur); p.ram(0x28,0); p.ram(0x2A,*b); p.ram(0x32,92); p.ram(0x34,gap)
    p.call(0x400,pat); GM.append((len(p.q),bytes(d['pad']).hex())); p.mark('ACT 弾幕%d'%(i+1))
p.mark('ACT 静止'); p.call(0xF431,0); hold(30)
for k in range(4): p.pal(0x11+4*k,0x0F,0x0F,0x0F)
p.call(0xB268)
for y in range(10,18): p.fill(12,y,10,0x5F)
for i in range(0,len(lord),11): p.ram(0x200+i*4,*b''.join(lord[i:i+11]))
P1=[(0x03,0x21,0x0F),(0x26,0x21,0x0C),(0x30,0x15,0x0C),(0x30,0x15,0x26)]
def lp(k):
    for i,c in enumerate(P1): p.pal(0x11+4*i,*[0x0F if v==0x0F or v-16*k<0 else v-16*k for v in c])
p.mark('ACT 竜王あらわる')
for k in(2,1,0): lp(k);p.idle(4)
hold(10); p.fill(7,21,18,0x5F); p.fill(7,22,18,0x5F); p.fill(7,24,18,0x5F); p.fill(7,26,18,0x5F); p.fill(7,28,18,0x5F)
say(["ついに すべての","メもりを","しょうあくしたな。"],"At last. You have seized every last byte of memory.",120)
# 画面を消して、箱を出す
p.snd(0x8F)
for a in(0x2000,0x20F0,0x21E0,0x22D0): p.raw(4,a>>8,a&255,0xF0,0x5F)
p.raw(4,0x23,0xC0,64,0); p.ram(5,0); p.sx=0
p.put(8,19,[0x59]);p.fill(9,19,14,0x3D);p.put(23,19,[0x5A])
for r in range(20,29): p.put(8,r,[0x3C]);p.put(23,r,[0x5B])
p.put(8,29,[0x5C]);p.fill(9,29,14,0x5D);p.put(23,29,[0x5E]); p.put(9,18,[0x63,0x65,7,6])
say(["はんぶん","よこせ!"],"Give me half!",45,10,22); 
box(2)
p.mark('SUB Loading the bullets... (yes, through the controller)'); type2(10,22,"だんまくを"); type2(10,24,"よみこみちゅう"); k=0
while up: hold(44); p.put(10+k,26,[0x4F]); k+=1
p.snd(0x86); p.idle(25); p.mark('OFF'); p.fill(9,25,14,0x5F); p.fill(9,26,14,0x5F)
p.call(0xF431,0x0F); box(2); rnd(0)
say(["ちょこまかと!"],"Hold still!",40,10,24); box(1,23); rnd(1)
say(["ならば はんぶん","もらっていく!"],"Then I'll just take half!",45,10,22)
p.snd(0x87)
for y in range(20,29): p.fill(9,y,6,0)
for y in range(20,29): p.put(15,y,[0x5B])
for y in(21,22,24): p.fill(16,y,7,0x5F)
rnd(2)
p.call(0xF431,0)
for y in range(20,29): p.fill(9,y,14,0x5F)
say(["…なぜ","あたらぬ。"],"...Why won't you get hit?",70,10,22); box(2)
for i,t in enumerate(("たたかう","じゅもん","にげる","わける")): type2(12,21+2*i,t,None)
p.put(10,21,[0x56]); p.mark('SUB Fight / Spell / Run / Share'); p.idle(30)
for i in range(3): p.put(10,21+2*i,[0x5F]); p.put(10,23+2*i,[0x56]); p.snd(0x85); p.idle(9)
p.idle(18); p.snd(0x86); p.idle(12); p.mark('OFF'); box(4,20)
say(["ああああは","メもりを はんぶん","わけてあげた。"],"Aaaa shared half of the memory.",55,10,22); box(3)
p.snd(0x92); say(["1024ばいと…!","だいじに する!"],"1,024 bytes...! I'll treasure them!",70,10,22); box(2)
p.snd(0x81)
for k in(1,2): lp(k);p.idle(5)
p.call(0xB268); p.idle(10)
p.snd(0x93); say(["けいけんち 0","ゴールド 0","ともだち 1"],"0 EXP. 0 gold. 1 friend.",130,10,22); p.mark('END')
c,lab=engine(); s1=bytes([0xA2,0xFF,0xE8,0x20,0x9B,0xAB,0x20,0xC3,0xB8,0xA5,0x47,0x9D,0x10,0x07,0xE0,len(c)-1,0xD0,0xF0,0x4C,0x10,0x07])
g=sum(len(h)//2 for _,h in GM); open(O+'scene.txt','w').write('S1 %s\nS2 %s\nGOT %04X\nJOYAT %04X\n'%(s1.hex(),c.hex(),lab['got'],sym['loop']+6)); open(O+'scene.bin','wb').write(bytes(p.q)); open(O+'scene.ev','w',encoding='utf-8').write('\n'.join('%d\t%s'%e for e in p.ev)); open(O+'scene.gm','w').write('\n'.join('%d %s'%x for x in GM)+'\n')
print('本体 %dバイト 指示 %d + 弾幕 %dフレーム 約%.0f秒'%(len(code),len(p.q),g,(len(p.q)+g)/60.1))
