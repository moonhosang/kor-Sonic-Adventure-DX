import struct
from PIL import Image
def morton(n):
    r=0
    for i in range(12):r|=(n>>i&1)<<2*i
    return r
def order(w,h):
    m=min(w,h);T=[morton(i) for i in range(m)]
    return [(T[y%m]|T[x%m]<<1)+(max(x,y)//m if w!=h else 0)*m*m for y in range(h) for x in range(w)]
def parse(b,o=0):
    """PVRT 하나 -> 정보"""
    assert b[o:o+4]==b'PVRT';n=struct.unpack_from('<I',b,o+4)[0];pf,df=b[o+8],b[o+9];w,h=struct.unpack_from('<HH',b,o+12)
    return dict(o=o,n=n,pf=pf,df=df,w=w,h=h,d=o+16)
def px(v,pf):
    if pf==0:return((v>>10&31)*255//31,(v>>5&31)*255//31,(v&31)*255//31,255*(v>>15))
    if pf==1:return((v>>11)*255//31,(v>>5&63)*255//63,(v&31)*255//31,255)
    return((v>>8&15)*17,(v>>4&15)*17,(v&15)*17,(v>>12)*17)
def image(b,t):
    w,h=t['w'],t['h'];d=t['d']
    if t['df'] in(1,2,0xd):
        if t['df']==2:d=t['o']+8+t['n']-w*h*2
        idx=order(w,h)
    elif t['df']==9:idx=range(w*h)
    elif t['df'] in(3,4):
        cb=struct.unpack_from('<1024H',b,d);off=d+2048+(0 if t['df']==3 else (w//2*(h//2)-1)//3+1)
        O=order(w//2,h//2);im=Image.new('RGBA',(w,h));P=im.load()
        for y in range(h):
            for x in range(w):P[x,y]=px(cb[b[off+O[y//2*(w//2)+x//2]]*4+(x&1)*2+(y&1)],t['pf'])
        return im
    else:return None
    v=struct.unpack_from(f'<{w*h}H',b,d);L={};im=Image.new('RGBA',(w,h))
    im.putdata([L.get(k) or L.setdefault(k,px(k,t['pf'])) for k in(v[i] for i in idx)]);return im
def pvm(b):
    if b[:4]!=b'PVMH':
        i=b.find(b'PVRT');return [('',parse(b,i))]
    hs,fl,n=struct.unpack_from('<IHH',b,4);q=12;names=[]
    rec=2+(28 if fl&8 else 0)+(2 if fl&4 else 0)+(2 if fl&2 else 0)+(4 if fl&1 else 0)
    for i in range(n):names.append(b[q+2:q+30].split(b'\0')[0].decode('latin1') if fl&8 else str(i));q+=rec
    r=[];p=8+hs
    for i in range(n):
        p=b.find(b'PVRT',p)
        if p<0:break
        t=parse(b,p);r.append((names[i],t));p+=8+t['n']
    return r
