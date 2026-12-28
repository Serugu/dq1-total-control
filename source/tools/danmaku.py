"""弾幕ゲームの本体(6502)と、まったく同じ動きのモデル"""
import sys,math; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from asm6502 import asm
N=40; SIN=[round(92*math.sin(2*math.pi*i/32)) for i in range(40)]
S=dict(PX=0x20,PY=0x21,T=0x22,PAT=0x24,DUR=0x25,SP=0x26,ANG=0x27,HIT=0x28,INV=0x29,BL=0x2A,BR=0x2B,BT=0x2C,BB=0x2D,SX=0x2E,SY=0x2F,TMP=0x30,OPP=0x31,ROT=0x32,CNT=0x33,GAP=0x34,SIDE=0x35,
 XL=0x100,XH=0x128,YL=0x150,YH=0x178,UL=0x1A0,UH=0x680,VL=0x6A8,VH=0x6D0,PAD=0x47,WAIT=0xAB9B,JOY=0xB8C3,PLAY=0xF431,O=0x200)
SRC='''
game: STA PAT
 LDA #0
 STA T
 STA SP
 STA INV
 STA ANG
 STA SIDE
 LDX #39
 LDA #$F0
gi: STA YH,X
 DEX
 BPL gi
loop: JSR WAIT
 JSR JOY
 LDA T
 AND #1
 TAX
mv: LDA PAD
 BPL m1
 LDA PX
 CMP BR
 BCS m1
 INC PX
m1: LDA PAD
 AND #$40
 BEQ m2
 LDA BL
 CMP PX
 BCS m2
 DEC PX
m2: LDA PAD
 AND #$20
 BEQ m3
 LDA PY
 CMP BB
 BCS m3
 INC PY
m3: LDA PAD
 AND #$10
 BEQ m4
 LDA BT
 CMP PY
 BCS m4
 DEC PY
m4: DEX
 BPL mv
 LDA PY
 STA O+88
 LDA #$F4
 STA O+89
 LDA #2
 STA O+90
 LDA PX
 STA O+91
 LDA DUR
 CMP #1
 BEQ nosp
 LDA PAT
 BEQ col
 CMP #1
 BEQ spi
 LDA T
 AND #31
 BNE nosp
 LDA #14
 STA CNT
 INC ANG
rg: JSR cent
 JSR shot
 LDA ANG
 CLC
 ADC #2
 STA ANG
 DEC CNT
 BPL rg
 BMI nosp
spi: LDA T
 AND #3
 BNE nosp
 JSR cent
 JSR shot
 LDA ANG
 CLC
 ADC #16
 JSR shot
 LDA ANG
 CLC
 ADC #5
 STA ANG
nosp: JMP upd
col: LDA T
 AND #31
 BNE nosp
 LDA GAP
 CLC
 ADC #3
 CMP #7
 BCC g1
 SBC #7
g1: STA GAP
 LDA SIDE
 EOR #16
 STA SIDE
 LDA #8
 STA CNT
cl: LDA CNT
 SEC
 SBC GAP
 CMP #2
 BCC cn
 LDA CNT
 ASL A
 ASL A
 ASL A
 ADC BT
 STA SY
 LDX #12
 LDA SIDE
 BEQ c1
 LDX #$F0
c1: STX SX
 JSR shot
cn: DEC CNT
 BPL cl
upd: LDA ROT
 CLC
 ADC #44
 BCS r0
 CMP #252
 BCC r1
r0: SBC #160
r1: STA ROT
 TAY
 LDX #39
 BNE b
kill: LDA #$F0
 STA YH,X
off: LDA #$F0
 STA O,Y
nx: TYA
 CLC
 ADC #4
 CMP #252
 BCC n1
 LDA #92
n1: TAY
 DEX
 BPL b
 JMP af
b: LDA YH,X
 CMP #$F0
 BCS off
 CLC
 LDA XL,X
 ADC UL,X
 STA XL,X
 LDA XH,X
 ADC UH,X
 STA XH,X
 CLC
 LDA YL,X
 ADC VL,X
 STA YL,X
 LDA YH,X
 ADC VH,X
 STA YH,X
 CMP #$E8
 BCS kill
 LDA XH,X
 CMP #8
 BCC kill
 CMP #$F8
 BCS kill
 SEC
 SBC PX
 CLC
 ADC #3
 CMP #7
 BCS no
 LDA YH,X
 SEC
 SBC PY
 CLC
 ADC #3
 CMP #7
 BCS no
 LDA INV
 BNE no
 INC HIT
 LDA #60
 STA INV
no: LDA YH,X
 STA O,Y
 LDA #$36
 STA O+1,Y
 LDA #3
 STA O+2,Y
 LDA XH,X
 STA O+3,Y
 JMP nx
af: LDA INV
 BEQ n2
 DEC INV
n2: INC T
 LDA T
 AND #7
 BNE n4
 LDY #1
 LDA T
 AND #$20
 BEQ n3
 LDY #$FF
n3: STY TMP
 LDX #84
bo: LDA O,X
 CLC
 ADC TMP
 STA O,X
 DEX
 DEX
 DEX
 DEX
 BPL bo
n4: LDA T
 AND #63
 BNE lp
 DEC DUR
 BNE lp
 LDX #88
 LDA #$F0
cu: STA O,X
 INX
 INX
 INX
 INX
 BNE cu
 RTS
lp: JMP loop
cent: LDA #$80
 STA SX
 LDA #$70
 STA SY
 LDA ANG
 RTS
shot: LDX SIDE
 LDX PAT
 BNE s0
 LDA SIDE
s0: AND #31
 TAY
 LDX SP
 LDA SIN,Y
 ASL A
 STA VL,X
 LDA #0
 ADC #$FF
 EOR #$FF
 STA VH,X
 ASL VL,X
 LDA VH,X
 ROL A
 STA VH,X
 LDA SIN+8,Y
 ASL A
 STA UL,X
 LDA #0
 ADC #$FF
 EOR #$FF
 STA UH,X
 ASL UL,X
 LDA UH,X
 ROL A
 STA UH,X
 LDA #0
 STA XL,X
 STA YL,X
 LDA SX
 STA XH,X
 LDA SY
 STA YH,X
 INX
 CPX #40
 BCC s1
 LDX #0
s1: STX SP
 RTS
SIN: .byte '''+','.join(str(v) for v in SIN)
def build():
    c,sym=asm(SRC,0x400,S); assert len(c)<=0x280,len(c); return c,sym
class Model:
    """1フレームずつ、6502と同じ計算をする"""
    def __init__(s,pat,dur,box,px,py,gap=0,rot=92): s.pat=pat;s.dur=dur;s.BL,s.BR,s.BT,s.BB=box;s.px=px;s.py=py;s.t=0;s.sp=0;s.ang=0;s.side=0;s.gap=gap;s.b=[None]*N;s.inv=0;s.hit=0
    def shot(s,sx,sy,a):
        a&=31; s.b[s.sp]=[sx<<8,sy<<8,(SIN[a+8]*4),(SIN[a]*4)]; s.sp=(s.sp+1)%N
    def spawn(s):
        if s.dur==1:return
        if s.pat==0:
            if s.t&31:return
            s.gap=s.gap+3
            if s.gap>=7:s.gap-=7
            s.side^=16
            for c in range(8,-1,-1):
                if (c-s.gap)&255<2:continue
                s.shot(0xF0 if s.side else 12,(c*8+s.BT)&255,s.side)
        elif s.pat==1:
            if s.t&3:return
            s.shot(0x80,0x70,s.ang);s.shot(0x80,0x70,s.ang+16);s.ang=(s.ang+5)&255
        else:
            if s.t&31:return
            s.ang=(s.ang+1)&255
            for _ in range(15):s.shot(0x80,0x70,s.ang);s.ang=(s.ang+2)&255
    def bullets(s):
        """このフレームの弾を進める(自機には関係しない)"""
        s.spawn(); o=[]
        for i in range(N-1,-1,-1):
            b=s.b[i]
            if b is None:continue
            b[0]=(b[0]+b[2])&0xFFFF;b[1]=(b[1]+b[3])&0xFFFF;x,y=b[0]>>8,b[1]>>8
            if y>=0xE8 or x<8 or x>=0xF8:s.b[i]=None;continue
            o.append((x,y))
        s.t=(s.t+1)&255
        if s.t&63==0:s.dur-=1
        return o
def step(px,py,pad,t,box):
    BL,BR,BT,BB=box
    for _ in range(1+(t&1)):
        if pad&128 and px<BR:px+=1
        if pad&64 and px>BL:px-=1
        if pad&32 and py<BB:py+=1
        if pad&16 and py>BT:py-=1
    return px,py
if __name__=='__main__':
    c,sym=build(); print('本体',len(c),'バイト 終わり $%04X'%(0x400+len(c)))
