"""竜王の劇: 指示係のプログラムと、コントローラーから送る指示の列を作る"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); import payload as pl
O=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/../out/'; rd=lambda n:open(O+n,'rb').read()
ORG=0x0710
def engine():
    c=[];lab={};fx=[]
    e=lambda *x:c.extend(x)
    def L(n):lab[n]=ORG+len(c)
    def br(o,n):fx.append((len(c)+1,n,1));e(o,0)
    def ab(o,n):fx.append((len(c)+1,n,2));e(o,0,0)
    P,N,I=0x1A,0x1C,0x1D
    e(0xA2,0xFF,0x9A,0xD8,0x58)
    L('main');ab(0x20,'getb');br(0xF0,'main');e(0xC9,2);br(0xF0,'ppu');e(0xC9,3);br(0xF0,'call');e(0xC9,4);br(0xF0,'fill')
    ab(0x20,'getb');e(0x85,P);ab(0x20,'getb');e(0x85,P+1);ab(0x20,'getb');e(0x85,N,0xA9,0,0x85,I)
    L('rl');ab(0x20,'getb');e(0xA4,I,0x91,P,0xE6,I,0xC6,N);br(0xD0,'rl');br(0xF0,'main')
    L('ppu');ab(0x20,'dst');L('pl');ab(0x20,'getb');e(0x85,8,0x20,0xA4,0xAB,0xC6,N);br(0xD0,'pl');br(0xF0,'main')
    L('fill');ab(0x20,'dst');ab(0x20,'getb');e(0x85,I);L('fl');e(0xA5,I,0x85,8,0x20,0xA4,0xAB,0xA5,N,0x29,31,0xC9,1);br(0xD0,'fk');e(0x20,0x9B,0xAB);L('fk');e(0xC6,N);br(0xD0,'fl');br(0xF0,'main')
    L('call');ab(0x20,'getb');ab(0x8D,'j+');ab(0x20,'getb');ab(0x8D,'j++');ab(0x20,'getb');L('j');e(0x20,0,0);ab(0x4C,'main')
    L('dst');ab(0x20,'getb');e(0x85,0x0B);ab(0x20,'getb');e(0x85,0x0A);ab(0x20,'getb');e(0x85,N,0x60)
    L('getb');e(0x20,0x9B,0xAB,0x20,0xC3,0xB8,0xA5,0x47);L('got');e(0x60)
    lab['j+']=lab['j']+1;lab['j++']=lab['j']+2
    for p,n,k in fx:
        if k==2:c[p]=lab[n]&255;c[p+1]=lab[n]>>8
        else:
            d=lab[n]-(ORG+p+1);assert -128<=d<128,(n,d);c[p]=d&255
    return bytes(c),lab
class Play:
    def __init__(s): s.q=[]; s.ev=[]; s.sx=8; s.n=0
    def raw(s,*b): s.q+=list(b); s.n+=len(b)
    def idle(s,n): s.q+=[0]*n; s.n+=n
    def mark(s,t): s.ev.append((s.n,t))
    def ram(s,a,*d): s.raw(1,a&255,a>>8,len(d),*d)
    def call(s,a,v=0): s.raw(3,a&255,a>>8,v)
    def addr(s,x,y): X=(s.sx+x)&63; return 0x2000+(X>>5)*0x400+(X&31)+32*y
    def put(s,x,y,t):
        t=list(t)
        while t:                                            # 画面の継ぎ目で分ける
            k=min(len(t),32-((s.sx+x)&31)); a=s.addr(x,y); s.raw(2,a>>8,a&255,k,*t[:k]); t=t[k:]; x+=k
    def fill(s,x,y,n,v):
        while n: k=min(n,32-((s.sx+x)&31)); a=s.addr(x,y); s.raw(4,a>>8,a&255,k,v); n-=k; x+=k
    def pal(s,a,*c): s.raw(2,0x3F,a,len(c),*c)
    def snd(s,n): s.call(0xF431,n)
    def tile(s,ch):
        if ch=='　':ch=' '
        if ch=='…':return 0x6C,None
        if ch in pl.D:return pl.T[pl.D[ch]],0x51
        if ch in pl.P:return pl.T[pl.P[ch]],0x52
        x={'ボ':(0x49,0x51),'ポ':(0x49,0x52),'ジ':(0x48,0x51),'ベ':(0x26,0x51),'ペ':(0x26,0x52),'ヘ':(0x26,None),'リ':(0x31,None),'H':(0x63,None),'M':(0x64,None),'P':(0x65,None),'G':(0x66,None),'E':(0x67,None)}
        return x[ch] if ch in x else (pl.T[ch],None)
    def type(s,x,y,txt,gap=0,snd=0x90):
        for i,ch in enumerate(txt):
            if ch!=' ':
                t,d=s.tile(ch); s.put(x+i,y,[t])
                if d:s.put(x+i,y-1,[d])
                if snd and i%2==0:s.snd(snd)
            if gap:s.idle(gap)
    def clear(s):
        for y in range(21,29): s.fill(7,y,18,0x5F)
    def frame(s,x,y,w,h):
        s.put(x,y,[0x59]);s.fill(x+1,y,w-2,0x3D);s.put(x+w-1,y,[0x5A])
        for r in range(y+1,y+h-1): s.put(x,r,[0x3C]);s.fill(x+1,r,w-2,0x5F);s.put(x+w-1,r,[0x5B])
        s.put(x,y+h-1,[0x5C]);s.fill(x+1,y+h-1,w-2,0x5D);s.put(x+w-1,y+h-1,[0x5E])
    def say(s,lines,en,hold=None,clear=True):
        if clear:s.clear()
        s.mark('SUB '+en)
        for i,l in enumerate(lines): s.type(8,22+2*i,l)
        s.idle(hold or 110+len(en)); s.mark('OFF')
