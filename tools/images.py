"""그림 글자를 한국어로 다시 그린다. build() -> {파일 이름: 새 바이트}"""
import os,re,io,struct,sys
import numpy as np
from collections import Counter
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pvr import pvm,image,order
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
FONT='C:/Windows/Fonts/NotoSansKR-VF.ttf';_f={}
def font(n):
    if n not in _f:
        f=ImageFont.truetype(FONT,n);f.set_variation_by_axes([700]);_f[n]=f
    return _f[n]
def label(m):
    """8방향 연결 덩어리"""
    h,w=m.shape;seen=np.zeros_like(m);r=[]
    for y,x in zip(*np.nonzero(m)):
        if seen[y,x]:continue
        st=[(y,x)];seen[y,x]=1;P=[]
        while st:
            a,b=st.pop();P.append((a,b))
            for c in range(max(a-1,0),min(a+2,h)):
                for d in range(max(b-1,0),min(b+2,w)):
                    if m[c,d] and not seen[c,d]:seen[c,d]=1;st.append((c,d))
        ys=[p[0] for p in P];xs=[p[1] for p in P];r.append((min(xs),min(ys),max(xs)+1,max(ys)+1,len(P)))
    return r
def keys(m):
    """버튼 그림의 x 범위. 'A / D'처럼 빗금으로 이어진 것은 하나로 본다"""
    k=sorted((a,c) for a,b,c,d,n in label(m) if d-b>=19 and c-a>=16 and n/((c-a)*(d-b))>.55)
    o=[]
    for a,c in k:
        if o and a-o[-1][1]<=30 and not(c-a>30):o[-1][1]=c
        else:o.append([a,c])
    return o
def draw(size,parts,fs,fill,edge,x,cy,shear=0,ew=1):
    """parts: 글자/그림 목록을 x부터 그린 RGBA와 너비"""
    im=Image.new('RGBA',size,(0,0,0,0) if edge is None else edge+(0,));q=x;f=font(fs)
    S=4 if fs<30 else 2;F=font(fs*S)
    for p in parts:
        if isinstance(p,str):
            w=int(F.getlength(p)/S+.99);L=Image.new('L',(size[0]*S,size[1]*S));d=ImageDraw.Draw(L)
            d.text((q*S,cy*S+F.size*.37),p,255,font=F,anchor='ls')
            if shear:L=L.transform(L.size,Image.AFFINE,(1,shear,-shear*cy*S,0,1,0),Image.BILINEAR)
            m=L.resize(size,Image.BOX)
            if edge is not None:
                o=L.filter(ImageFilter.MaxFilter(2*ew*S+1)).resize(size,Image.BOX);im.paste(edge+(255,),(0,0),o) if 0 else im.alpha_composite(Image.merge('RGBA',[Image.new('L',size,v) for v in edge]+[o]))
            im.alpha_composite(Image.merge('RGBA',[Image.new('L',size,v) for v in fill]+[m]));q+=w
        else:im.alpha_composite(p,(min(q,size[0]-p.width),0));q+=p.width
    return im,q-x
def width(parts,fs):return sum(int(font(fs*4).getlength(p)/4+.99) if isinstance(p,str) else p.width for p in parts)
def redraw(i,text):
    """투명 바탕 또는 단색 바탕의 글자를 바꾼다"""
    w,h=i.size;a=np.array(i);sh=.2 if text[0]=='/' else 0
    if text[0]=='/':text=text[1:]
    if text[0]=='@':
        r,text=text[1:].split(';');b=tuple(map(int,r.split(',')));o=i.copy();M=Image.fromarray(((a[...,:3].max(2)<120)&(a[...,3]>200)).astype('uint8')*255);Z=Image.new('L',i.size);Z.paste(M.crop((b[0]-6,b[1]-1,b[2]+6,b[3]+5)),(b[0]-6,b[1]-1));o.paste((255,255,255,255),(0,0),Z.filter(ImageFilter.MaxFilter(5)));L=text.split('|');n=len(L)
        for k,s in enumerate(L):
            fs=14;t,_=draw(i.size,[s],fs,(0,0,0),None,round((b[0]+b[2]-width([s],fs))/2),b[1]+(b[3]-b[1])*(k+.5)/n);o.alpha_composite(t)
        return o
    col=None
    if text[0]=='#':c,text=text[1:].split(';',1);col=[tuple(bytes.fromhex(x)) for x in c.split(',')]
    box=text[0]=='!'
    if box:
        text=text[2:];bg=Counter(map(tuple,a[a[...,3]>200].tolist())).most_common(1)[0][0]
        rb=np.array([np.median(r[r[:,3]>200],0) if (r[:,3]>200).sum()>w*.3 else bg for r in a]).astype(int) if '{K' not in text else np.array([bg]*h)
        m=(np.abs(a[...,:3].astype(int)-rb[:,None,:3]).sum(2)>(60 if '{K' not in text else 90))&(a[...,3]>200);x0=np.nonzero(a[...,3].max(0)>200)[0]
        m[:3]=m[-5:]=False;m[:,:int(x0[0])+3]=m[:,int(x0[-1])-2:]=False
    else:m=a[...,3]>60
    ys,xs=np.nonzero(m);bb=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    op=a[m];lum=op[:,:3].max(1);fill=tuple(int(v) for v in np.median(op[lum>=max(lum.max()*.8,1)],0)[:3])
    edge=(0,0,0) if (not box and (lum<70).mean()>.12) else None
    if col:fill,edge=col
    K=keys(m) if '{K' in text else []
    g=re.search(r'\{K(\d)\}',text)
    if g:K=[K[int(g[1])-1]];text=text.replace(g[0],'{K}')
    if (min(fill)>140 or box) and not col:fill=(255,255,255)
    assert text.count('{K}')==len(K),(text,K)
    parts=[];k=0
    for s in re.split(r'(\{K\})',text):
        if s=='{K}':
            c=i.crop((K[k][0],0,K[k][1],h));k+=1;parts.append(c)
        elif s:parts.append(s)
    lines=text.split('|');n=len(lines);ink=bb[3]-bb[1]
    if n==1:
        mid=(bb[1]+bb[3])/2
        tx=[y for y in ys] ;fs=int(min(h*.98,max(ink/(n)*1.18,11)));fs=min(fs,24 if h==32 else 40 if h==64 else 16)
        if K:fs=20 if w==512 else 21;mid=16
        elif text[0]=='■' and h==32 or (w==512 and h==32 and not sh):fs=21;mid=17
        lim=w-4 if not box else int(x0[-1]-x0[0])-8
        while width(parts,fs)>lim and fs>10:fs-=1
        tw=width(parts,fs);c=(bb[0]+bb[2])/2;cen=abs(c-w/2)<w*.05 and not K and h!=32 or (box and not K)
        x=round(((w if not box else x0[0]+x0[-1])-tw)/2) if cen else min(max(int(bb[0]),1),w-tw-1)
        if box and K:x=int(x0[0])+max(4,(lim+8-tw)//2)
        mid=min(max(mid,fs*.47),h-fs*.47)
        t,_=draw(i.size,parts,fs,fill,edge,x,mid,sh)
    else:
        t=Image.new('RGBA',i.size,(255,255,255,0))
        for k,s in enumerate(lines):
            fs=int(h/n*.82);u,_=draw(i.size,[s],fs,fill,edge,round((w-width([s],fs))/2),h*(k+.5)/n);t.alpha_composite(u)
    if box:
        o=i.copy();p=o.load();M=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(5));M.paste(0,(0,0,w,2))
        AL=Image.fromarray(((a[...,3]>200)*255).astype('uint8'));B=np.zeros((h,w,4),'uint8');B[:]=rb[:,None];o.paste(Image.fromarray(B),(0,0),ImageChops.multiply(M,AL));o.alpha_composite(t);o.putalpha(i.getchannel('A'));return o
    b=np.array(t);b[b[...,3]==0,:3]=fill if edge is None else edge;return Image.fromarray(b)
def mission(i,text,name=''):
    w,h=i.size;o=i.copy();sc=w/256;y0,y1=int(h*.50),int(h*.58)
    if name in 'G_EME G_FIN G_HOT G_RED G_WIN K_NOHINT'.split():y0,y1=int(h*.40),int(h*.47)
    c=[i.getpixel((int(w*.1),y)) for y in range(h)];yb=h-1
    while c[yb][3]<200 or max(c[yb][:3])>90:yb-=1
    while max(c[yb][:3])<170:yb-=1
    g=Image.new('L',i.size);d=ImageDraw.Draw(g);n=len(text.split('|'))
    if n==1 and name!='BIG_FROG':y0,y1=int(h*.60),int(h*.70)
    for y in range(y0,yb+1):d.line((int(w*.075),y,int(w*.925),y),min(255,(y-y0)*255//(y1-y0)))
    o.paste((255,255,255,255),(0,0),g);L=text.split('|');fs=int(24*sc)
    for k,s in enumerate(L):
        P=[p for p in re.split(r'(<[^>]*>)',s) if p];W=lambda f:sum(font(f*2).getlength(p.strip('<>'))/2 for p in P);f=fs
        while W(f)>w*.84:f-=1
        x=(w-W(f))/2;cy=h*(.757+(k-(n-1)/2)*.195) if n==2 else h*.79
        for p in P:
            t,_=draw(i.size,[p.strip('<>')],f,(225,0,0) if p[0]=='<' else (0,0,0),(255,255,255),x,cy,ew=2);o.alpha_composite(t);x+=font(f*2).getlength(p.strip('<>'))/2
    o.putalpha(i.getchannel('A'));return o
def encode(b,t,im,old):
    """바뀐 화소만 원래 형식으로 되쓴다"""
    a=np.array(im).astype(int);z=np.array(old).astype(int);r,g,bl,al=[a[...,k] for k in range(4)]
    v={0:((al>127)<<15)|(r*31+127)//255<<10|(g*31+127)//255<<5|(bl*31+127)//255,1:(r*31+127)//255<<11|(g*63+127)//255<<5|(bl*31+127)//255,2:(al+8)//17<<12|(r+8)//17<<8|(g+8)//17<<4|(bl+8)//17}[t['pf']]
    idx=order(t['w'],t['h']) if t['df']==1 else range(t['w']*t['h'])
    for p,q,c in zip(idx,v.flat,(a!=z).any(2).flat):
        if c:struct.pack_into('<H',b,t['d']+2*p,int(q))
def rows(i,text):
    a=np.array(i);h,w=a.shape[:2];on=a[:,4,3]>0;R=[];s=None
    for y in range(h+1):
        v=y<h and on[y]
        if v and s is None:s=y
        if not v and s is not None:R.append((s,y));s=None
    T=text.split(';')
    if len(R)<len(T):raise Exception(('행',R,len(T)))
    o=i.copy()
    for (y0,y1),s in zip(R,T):
        if not s:continue
        right=np.nonzero(a[(y0+y1)//2,:,3])[0].max()+1;bg=tuple(int(v) for v in a[y0+3,4]);o.paste(bg,(0,y0+1,int(right),y1-1));L=s.split('|');H=y1-y0
        for k,l in enumerate(L):
            fs=int(min(H*.62,H/len(L)*.62 if len(L)>1 else 99,30))
            while width([l],fs)>right*.96:fs-=1
            t,_=draw(i.size,[l],fs,(255,255,255),None,round((right-width([l],fs))/2),y0+H*(k+.5)/len(L)+(0 if len(L)==1 else (.5-k)*H*.06));o.alpha_composite(t)
        A=o.crop((0,y0,int(right),y1));A.putalpha(A.getchannel('A'));o.paste(A,(0,y0))
    return o
def buttons(i,left,right):
    a=np.array(i);h,w=a.shape[:2];o=i.copy();X=w//2-int(w*.02)
    for x0,x1,T in((0,X,left),(X,w,right)):
        on=(a[:,x0:x1,3]>60).any(1);R=[];s=None
        for y in range(h+1):
            v=y<h and on[y]
            if v and s is None:s=y
            if not v and s is not None:R.append([s,y]);s=None
        R=[r for r in R if r[0]>h*.05 and r[1]-r[0]>8];T=T.split(';')
        if x0==0 and len(R)==len(T)+1:R=R[1:]
        assert len(R)==len(T),(R,len(T))
        for (y0,y1),s in zip(R,T):
            xs=np.nonzero((a[y0:y1,x0:x1,3]>60).any(0))[0]+x0;o.paste((0,0,0,0),(int(x0),y0-1,int(x1),y1+1))
            t,_=draw(i.size,[s],33 if w>=1000 else 23,(255,255,255),(0,0,0),int(xs.min())+2,(y0+y1)/2,ew=3 if w>=1000 else 2);o.alpha_composite(t)
    return o
def lines(i,T):
    a=np.array(i);h,w=a.shape[:2];on=(a[...,:3].min(2)<110)&(a[...,3]>200);r=on.any(1);R=[];s=None
    for y in range(h+1):
        v=y<h and r[y]
        if v and s is None:s=y
        if not v and s is not None:
            if R and s-R[-1][1]<4:R[-1][1]=y
            else:R.append([s,y])
            s=None
    T=T.split(';');assert len(R)==len(T),R;o=i.copy();x=int(np.nonzero(on.any(0))[0].min());d=np.diff([q[0] for q in R]).mean();fs=int(d*.62)
    for (y0,y1),s in zip(R,T):
        o.paste((255,255,255,255),(0,max(0,y0-3),w,min(h,y1+3)));t,_=draw(i.size,[s],fs,(0,0,0),None,x,max(y0+d*.26,fs*.5));o.alpha_composite(t)
    return o
def dds(b,new,old):
    """DXT1/DXT5: 바뀐 4x4 블록만 다시 압축. 작은 단계(mipmap)도 갱신"""
    b=bytearray(b);h,w=struct.unpack_from('<II',b,12);mip=max(1,struct.unpack_from('<I',b,28)[0]);p=128;z={b'DXT5':16,b'DXT1':8}[bytes(b[84:88])];F=bytes(b[84:88]).decode()
    for l in range(mip):
        W,H=max(1,w>>l),max(1,h>>l);n=(W+3)//4*((H+3)//4)*z
        if p+n>len(b):break
        x,y=(new,old) if l==0 else (new.resize((W,H),Image.BOX),old.resize((W,H),Image.BOX))
        if W>=4 and H>=4:
            f=io.BytesIO();x.convert('RGBA' if z==16 else 'RGB').save(f,'DDS',pixel_format=F);e=f.getvalue()[128:];d=(np.array(x)!=np.array(y)).any(2);xa,ya=np.array(x),np.array(y);U={}
            for k in range(n//z):
                r,c=divmod(k,(W+3)//4);q=ya[r*4:r*4+4,c*4:c*4+4].reshape(-1,4)
                if (q==q[0]).all():U.setdefault(tuple(q[0]),b[p+k*z:p+k*z+z])
            for k in range(n//z):
                r,c=divmod(k,(W+3)//4)
                if d[r*4:r*4+4,c*4:c*4+4].any():q=xa[r*4:r*4+4,c*4:c*4+4].reshape(-1,4);u=U.get(tuple(q[0])) if (q==q[0]).all() else None;b[p+k*z:p+k*z+z]=u or e[k*z:k*z+z]
        p+=n
    return bytes(b)
def table():
    T={};s=None
    for l in open(os.path.join(ROOT,'work/images.txt'),encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#':continue
        if l[0]=='[':s=T.setdefault(l[1:-1],{})
        else:k,v=l.split('=',1);s[k]=v
    return T
def read(n):return open(os.path.join(ROOT,'backup/system',n),'rb').read()
def part(k):P=[];return build(read,P,k),P
def parallel():
    """네 묶음으로 나눠 동시에 그린다"""
    from multiprocessing import Pool
    out={};prev=[]
    with Pool(4) as p:
        for o,q in p.map(part,range(4)):out.update(o);prev+=q
    return dict(sorted(out.items())),sorted(prev,key=lambda x:x[0])
def build(src,prev=None,share=None):
    """src(이름)->원본 바이트"""
    out={};J=[]
    for f,t in table().items():
        if f=='MISSION':J+=[(f,{k:v}) for k,v in t.items()]
        else:J.append((f,t))
    for f,t in(J if share is None else J[share::4]):
        if f=='MISSION':
            for k,s in t.items():
                n=f'MISSION_{k}_E.PVR';b=bytearray(src(n));r=pvm(b)[0][1];i=image(b,r);m=mission(i,s,k);encode(b,r,m,i);out[n]=bytes(b)
                if prev is not None:prev.append((n,m))
        elif f.endswith('.dds'):
            b=src(f);i=Image.open(io.BytesIO(b)).convert('RGBA');m=rows(i,t['rows']) if 'rows' in t else lines(i,t['lines']) if 'lines' in t else buttons(i,t['left'],t['right']);out[f]=dds(b,m,i)
            if prev is not None:prev.append((f,Image.open(io.BytesIO(out[f])).convert('RGBA')))
        else:
            b=bytearray(src(f));seen=set();D=dict(pvm(b))
            for k in [k for k in t if '+' in k]:
                L=k.split('+')
                if set(L)-set(D):print('없는 이름',f,k);continue
                I=[image(b,D[x]) for x in L];H=max(x.height for x in I);W=sum(x.width for x in I);c=Image.new('RGBA',(W,H));q=0
                for x in I:c.paste(x,(q,0));q+=x.width
                m=redraw(c,t[k]);q=0;seen.add(k)
                for n,x in zip(L,I):encode(b,D[n],m.crop((q,0,q+x.width,x.height)),x);q+=x.width
                if prev is not None:prev.append((f+':'+k,m))
            for n,r in pvm(b):
                if n in t:
                    seen.add(n);i=image(b,r)
                    try:m=redraw(i,t[n])
                    except Exception as x:print('실패',f,n,x);continue
                    encode(b,r,m,i)
                    if prev is not None:prev.append((f+':'+n,m))
            if set(t)-seen:print('없는 이름',f,set(t)-seen)
            out[f]=bytes(b)
    return out
if __name__=='__main__':
    o,P=parallel();print(len(o),'파일')
    for z,sel in(('w1',[x for x in P if ':' in x[0] and not x[0].startswith('TUTO')]),('w2',[x for x in P if x[0].startswith('TUTO')]),('w3',[x for x in P if ':' not in x[0]])):
        im=Image.new('RGB',(1600,5000),(70,90,110));x=y=rh=0
        for n,i in sel:
            if z=='w3':i=i.copy();i.thumbnail((260,260) if n[0]=='M' else (780,780))
            else:i=i.crop(i.getchannel('A').getbbox() or (0,0,1,1))
            if x+i.width>1600:x=0;y+=rh+5;rh=0
            im.paste(i,(x,y),i);x+=i.width+8;rh=max(rh,i.height)
        im.crop((0,0,1600,min(5000,y+rh+4))).save(os.path.join(sys.argv[1],z+'.png'))
