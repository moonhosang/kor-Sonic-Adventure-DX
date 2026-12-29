"""원본 게임 파일(backup/)과 번역으로 설치기에 넣을 work/payload.bin을 만든다. python -X utf8 tools/build.py
payload에는 파일마다 원본/결과 해시와 바뀌는 바이트만 들어가며 원본 내용은 들어가지 않는다."""
import os,re,sys,json,struct,hashlib,zlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
T=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,T);W=T+'/../work/';BK=T+'/../backup/'
import images
EXE='Sonic Adventure DX.exe'
HAN=[bytes([a,b]).decode('euc-kr') for a in range(0xB0,0xC9) for b in range(0xA1,0xFF)]
BASE=5828       # 일본어판도 쓰지 않는 글꼴 칸(첫 바이트 A0~AF)
ADVANCE=21      # 전각 글자 간격(원래 24)
def slot(n):t=n%188;return bytes([0x81+n//188,t+(0x40 if t<63 else 0x41)])
CODE={c:slot(BASE+i) for i,c in enumerate(HAN)}
def enc(s):
    s=re.sub(r'\{(\d+)\}',lambda m:chr(int(m[1])),s).replace('|','\n')
    return b''.join(CODE.get(c) or (c.encode() if ord(c)<128 else c.encode('cp932')) for c in s)
KO={int(a):enc(b) for a,b in(l.rstrip('\n').split('\t') for l in open(W+'ko.tsv',encoding='utf-8'))}
REF=json.load(open(W+'refs.json'))
rd=lambda p:open(BK+p,'rb').read()
def exe():
    d=rd(EXE);b=bytearray(d);b+=b'\0'*(-len(b)%512);raw=len(b);u=lambda o:struct.unpack_from('<I',b,o)[0]
    pe=u(0x3c);n=struct.unpack_from('<H',b,pe+6)[0];tab=pe+24+struct.unpack_from('<H',b,pe+20)[0];S=[struct.unpack_from('<4I',b,tab+40*i+8) for i in range(n)];img=u(pe+80)
    def v2o(v):
        for vs,va,rs,ro in S:
            if va<=v-0x400000<va+rs:return v-0x400000-va+ro
        raise Exception(hex(v))
    blob=bytearray();at={}
    for p,k in REF['exe']:
        s=KO[k]
        if s not in at:at[s]=0x400000+img+len(blob);blob+=s+b'\0'*(4-len(s)%4)
        struct.pack_into('<I',b,v2o(p),at[s])
    o=v2o(0x4c26ae);assert b[o:o+5]==b'\xb8\x18\0\0\0';b[o+1]=ADVANCE
    o=v2o(0x463858);assert b[o-2:o+2]==b'\x85\xd2\x74\x0d';b[o:o+2]=b'\x90\x90'  # 차오 가든 글자도 항상 2바이트로 읽게 한다
    size=len(blob);blob+=b'\0'*(-len(blob)%512);h=tab+40*n;assert not any(b[h:h+40])
    b[h:h+40]=struct.pack('<8s6I2HI',b'.kor',size,img,len(blob),raw,0,0,0,0,0x40000040)
    struct.pack_into('<H',b,pe+6,n+1);struct.pack_into('<I',b,pe+80,img+(size+4095&~4095));return bytes(b+blob)
def message(f,refs):
    o=rd('system/'+f);b=bytearray(o);be=f.startswith(('CHAO','MSG'));F='>I' if be else '<I';base=0 if be else 0xcb46000 if f.startswith('SS_') else 0xcb4a000
    pos={p:struct.unpack_from(F,o,p)[0]-base for p,n in refs};num={pos[p]:n for p,n in refs};vs=sorted(pos.values());lo=vs[0];hi=o.index(b'\0',vs[-1])+1
    b[lo:hi]=b'\0'*(hi-lo);cur=lo;at={};new={};al=1 if be else 4
    for v in sorted(num):
        k=KO[num[v]] if num[v] else o[v:o.index(b'\0',v)]
        if k not in at:
            n=len(k)+1
            if cur+n<=hi:at[k]=cur;b[cur:cur+len(k)]=k;cur+=(n+al-1)//al*al
            else:at[k]=len(b);b+=k+b'\0'*(al-len(k)%al)
        new[v]=at[k]
    for p in pos:struct.pack_into(F,b,p,new[pos[p]]+base)
    return bytes(b)
def fonts():
    f=ImageFont.truetype(images.FONT,22);f.set_variation_by_axes([700]);a=bytearray(rd('system/FONTDATA0.BIN'));s=bytearray(rd('system/SOC_fontdata0.bin'))
    for i,c in enumerate(HAN):
        g=Image.new('L',(24,24));ImageDraw.Draw(g).text((1,20),c,255,font=f,anchor='ls');v=np.array(g).astype(int);n=BASE+i
        a[n*88+16:n*88+88]=np.packbits(v>110).tobytes();s[n*1152:n*1152+1152]=((v>>4)<<12|0xfff).astype('<u2').tobytes()
    return {'system/FONTDATA0.BIN':bytes(a),'system/SOC_fontdata0.bin':bytes(s)}
def launcher():
    t=rd('test_translation.xml').decode('utf-8-sig');e=[]
    for l in open(W+'launcher.txt',encoding='utf-8'):
        k,v=l.rstrip('\n').split('=');m=re.search(rf'text_id="{k}">.*?<english>([^<]*)</english>',t,re.S);o=len(t[:m.start(1)].encode())+3;e.append((o,len(m[1].encode()),v.encode()))
    return e
def edits(a,b):
    """길이가 같거나 뒤로 늘어난 파일의 바뀐 구간"""
    n=min(len(a),len(b));x=np.nonzero(np.frombuffer(a[:n],'u1')!=np.frombuffer(b[:n],'u1'))[0];e=[]
    if len(x):
        c=np.nonzero(np.diff(x)>12)[0];st=np.r_[x[0],x[c+1]];en=np.r_[x[c],x[-1]]+1;e=[(int(p),int(q-p),b[p:q]) for p,q in zip(st,en)]
    assert len(b)>=len(a)
    return e+([(n,0,b[n:])] if len(b)>n else [])
def apply(a,e):
    o=[];p=0
    for s,n,x in e:o+=[a[p:s],x];p=s+n
    return b''.join(o+[a[p:]])
if __name__=='__main__':
    out={EXE:exe(),**fonts()}
    for f,r in REF['bin'].items():out['system/'+f]=message(f,r)
    out.update({'system/'+k:v for k,v in images.parallel()[0].items()})
    L={f:(rd(f),edits(rd(f),b)) for f,b in out.items()};X='Data/StringData/test_translation.xml';L[X]=(rd('test_translation.xml'),launcher())
    p=[struct.pack('<i',len(L))];big=[]
    for f,(a,e) in L.items():
        b=apply(a,e);assert f==X or b==out[f];n=f.encode();p+=[struct.pack('<i',len(n)),n,hashlib.sha1(a).digest(),hashlib.sha1(b).digest(),struct.pack('<ii',len(b),len(e))]
        for s,d,x in e:p+=[struct.pack('<iii',s,d,len(x)),x]
        if len(b)>len(a) and f!=EXE:big.append((f,len(b)-len(a)))
    p=b''.join(p);z=zlib.compressobj(9,zlib.DEFLATED,-15);q=z.compress(p)+z.flush();open(W+'payload.bin','wb').write(q)
    print(len(L),'파일, payload',len(p),'->',len(q),'커진 파일',big)
