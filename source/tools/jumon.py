"""初代ドラクエ(FC日本版) ふっかつのじゅもんの作成と読み取り。
使い方: python jumon.py 名前(4文字以内) 経験値 お金 装備(16進) 鍵 薬草 持ち物4バイト(16進8桁) [乱数0-7]"""
import sys
T="あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわがぎぐげござじずぜぞだぢづでどばびぶべぼ"
assert len(T)==64
# 名前に使う文字のタイル番号(ひらがな)
H="あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんっゃゅょ"
TILE={c:0x0A+i for i,c in enumerate(H)}; TILE['　']=TILE[' ']=0x3F      # 空白はじゅもんの中では3F
def crc(d):
    c=0
    for b in d:
        for _ in range(8):
            f=((c>>8)^b)&0x80; c=(c<<1)&0xFFFF; b=(b<<1)&0xFF
            if f:c^=0x1021
    return c&0xFF
def encode(name,exp,gold,equip=0,keys=0,herbs=0,inv=(0,0,0,0),rnd=0,golem=0,green=0,neck=0,scale=0,ring=0):
    n=[(TILE[c] if isinstance(c,str) else c) for c in (list(name)+[' ']*4)[:4]]
    d=[exp&255,n[2]|neck<<6|(rnd>>1&1)<<7,inv[1],gold&255,n[0]<<2|golem<<1|(rnd&1),inv[3],n[3]|green<<6|(rnd>>2&1)<<7,equip,gold>>8,keys<<4|herbs,inv[2],exp>>8,n[1]<<1|scale<<7|ring,inv[0]]
    b=[crc(d)]+d; bits=sum(v<<(8*i) for i,v in enumerate(b)); p=0; o=[]
    for i in range(20): p=(p+(bits>>(6*i)&63)+4)&63; o.append(p)
    return o
def text(o): s=''.join(T[v] for v in o); return s[:5]+' '+s[5:12]+' '+s[12:17]+' '+s[17:]
def decode(o):
    p=0;bits=0
    for i,v in enumerate(o): bits|=((v-p-4)&63)<<(6*i);p=v
    b=[bits>>(8*i)&255 for i in range(15)]; return b,crc(b[1:])==b[0]
if __name__=='__main__':
    a=sys.argv; inv=bytes.fromhex(a[7]); o=encode(a[1],int(a[2]),int(a[3]),int(a[4],16),int(a[5]),int(a[6]),inv,int(a[8]) if len(a)>8 else 0)
    assert int(a[5])<=6 and int(a[6])<=6 and all(v&15!=15 and v>>4!=15 for v in inv),'ゲームの検査で弾かれる値'
    b,ok=decode(o); print(text(o)); print('IDX',' '.join(map(str,o))); print('検査',ok,bytes(b).hex(' '))
