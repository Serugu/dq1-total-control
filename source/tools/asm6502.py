"""小さな6502アセンブラ(使う命令だけ)"""
import re
OP={'LDA':dict(i=0xA9,z=0xA5,zx=0xB5,a=0xAD,ax=0xBD,ay=0xB9,iy=0xB1),'STA':dict(z=0x85,zx=0x95,a=0x8D,ax=0x9D,ay=0x99,iy=0x91),'LDX':dict(i=0xA2,z=0xA6),'LDY':dict(i=0xA0,z=0xA4),'STX':dict(z=0x86),'STY':dict(z=0x84),
'ADC':dict(i=0x69,z=0x65,ax=0x7D),'SBC':dict(i=0xE9,z=0xE5),'AND':dict(i=0x29,z=0x25),'ORA':dict(i=0x09,z=0x05),'EOR':dict(i=0x49,z=0x45),'CMP':dict(i=0xC9,z=0xC5),'CPX':dict(i=0xE0),'CPY':dict(i=0xC0),'INC':dict(z=0xE6,ax=0xFE),'DEC':dict(z=0xC6,ax=0xDE),
'ASL':dict(n=0x0A,z=0x06,ax=0x1E),'LSR':dict(n=0x4A,z=0x46),'ROL':dict(n=0x2A,ax=0x3E),'ROR':dict(n=0x6A),'JMP':dict(a=0x4C),'JSR':dict(a=0x20)}
IM=dict(CLC=0x18,SEC=0x38,TAX=0xAA,TAY=0xA8,TXA=0x8A,TYA=0x98,INX=0xE8,INY=0xC8,DEX=0xCA,DEY=0x88,RTS=0x60,PHA=0x48,PLA=0x68)
BR=dict(BNE=0xD0,BEQ=0xF0,BCC=0x90,BCS=0xB0,BPL=0x10,BMI=0x30)
def asm(src,org,sym):
    sym=dict(sym); L=[]
    for l in src.splitlines():
        l=l.split(';')[0].strip()
        while True:
            m=re.match(r'(\w+):\s*(.*)',l)
            if not m:break
            L.append(('l',m.group(1)));l=m.group(2)
        if l:L.append(('c',l))
    def ev(e,final):
        e=e.strip();lo=e[0] in'<>' and e[0]
        if lo:e=e[1:]
        e=re.sub(r'\$([0-9A-Fa-f]+)',r'0x\1',e)
        try:v=eval(e,{},sym)
        except NameError:
            if final:raise
            v=0x1234
        return v&255 if lo=='<' else v>>8 if lo=='>' else v
    def one(l,pc,f):
        p=l.split(None,1);o=p[0].upper();a=p[1].strip() if len(p)>1 else ''
        if o=='.BYTE':return [ev(x,f)&255 for x in a.split(',')]
        if o in IM:return [IM[o]]
        if o in BR:
            d=ev(a,f)-(pc+2)
            if f:assert -128<=d<128,(l,d)
            return [BR[o],d&255]
        t=OP[o]
        if a in('','A'):return [t['n']]
        if a[0]=='#':return [t['i'],ev(a[1:],f)&255]
        m=re.match(r'\((.+)\),[yY]$',a)
        if m:return [t['iy'],ev(m.group(1),f)]
        m=re.match(r'(.+),([xyXY])$',a);k=''
        if m:a,k=m.group(1),m.group(2).lower()
        v=ev(a,f)
        if v<256 and 'z'+k in t:return [t['z'+k],v]
        return [t['a'+k],v&255,v>>8]
    for ps in(0,1):
        pc=org;out=[]
        for k,l in L:
            if k=='l':sym[l]=pc
            else:b=one(l,pc,ps);out+=b;pc+=len(b)
        if ps==0:                                   # 番地が決まるまでくり返す
            for _ in range(3):
                pc=org
                for k,l in L:
                    if k=='l':sym[l]=pc
                    else:pc+=len(one(l,pc,0))
    return bytes(out),sym
