"""Front views of the THANK GOD I'M FLY. tees from the owner's single-shirt photos (horned M on label and tag): source-images/fly/front.
Back views still come from scripts/cutouts_fly.py. Both are scaled to the same shoulder-to-hem length so the shirt keeps its size when it turns.
Usage: python3 scripts/cutouts_fly_front.py   (needs numpy, scipy, opencv-python-headless)"""
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d
SRC='source-images/fly/front/fly-%s.jpg';OUT='public/garments/fly-%s-%s.png';K=4
def comp(m):
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'));m=(l==1+s[1:,4].argmax()).astype('uint8');c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o=np.zeros_like(m);cv2.drawContours(o,c,-1,1,-1)
    r=(slice(150,300),slice(470,570));o[r]=cv2.morphologyEx(cv2.copyMakeBorder(o[r],30,30,30,30,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))[30:-30,30:-30]  # tag string
    return cv2.morphologyEx(o,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
def mask(im,c):
    f=cv2.GaussianBlur(im.astype('float32'),(0,0),.8)
    if c=='red': return comp(f[...,2]-f[...,1]>70)
    if c=='white': return comp((f.min(2)>120)&(f[...,0]-f[...,2]>8))
    # black on dark stone: fit the white shirt's outline (same layout) to the visible edge
    m=mask(cv2.imread(SRC%'white'),'white');g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('float32'),(0,0),1.2);h,w=g.shape
    ct=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float);D=np.zeros_like(ct)
    u,v=(ct[:,0]-ct[:,0].mean())/500,(ct[:,1]-ct[:,1].mean())/500;B=np.stack([u**a*v**b for a in range(5) for b in range(5-a)],1)
    for W in(16,12,9,6,4):
        q=ct+D;s=np.c_[gaussian_filter1d(q[:,0],4,mode='wrap'),gaussian_filter1d(q[:,1],4,mode='wrap')];t=np.roll(s,-4,0)-np.roll(s,4,0);n=np.c_[t[:,1],-t[:,0]];n/=np.hypot(*n.T)[:,None]+1e-9
        if cv2.contourArea(ct.astype('float32'),True)<0: n=-n
        R=np.arange(-W,W+.1,.5);smp=lambda d:gaussian_filter1d(cv2.remap(g,(s[:,0]+n[:,0]*d).astype('float32')[None],(s[:,1]+n[:,1]*d).astype('float32')[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0],7,mode='wrap')
        P={d:smp(d) for d in np.arange(-W-6,W+6.1,.5)};sc=np.array([sum(P[d+e] for e in(1,2,3,4,5))-sum(P[d-e] for e in(1,2,3,4,5)) for d in R]);d=R[sc.argmax(0)];ok=(np.abs(d)<W)&(sc.max(0)>60);A=np.c_[B*n[:,:1],B*n[:,1:]];wt=ok.astype(float)
        for _ in range(15): k=np.linalg.lstsq(A*wt[:,None],d*wt,rcond=1e-4)[0];r=np.abs(A@k-d);wt=ok/(1+r**2)
        D+=np.c_[B@k[:15],B@k[15:]]
    print('  black outline residual px',round(float(np.median(r[ok])),2));o=np.zeros((h,w),'uint8');cv2.fillPoly(o,[np.round((ct+D)*16).astype('int32')],1,shift=4);return o
def soft(m,tight): b=cv2.GaussianBlur(cv2.resize(m.astype('float32'),None,fx=K,fy=K,interpolation=cv2.INTER_LINEAR),(0,0),5);b=cv2.erode((b>.5).astype('uint8'),np.ones((3,3)),iterations=tight).astype('float32');return cv2.resize(b,None,fx=1/K,fy=1/K,interpolation=cv2.INTER_AREA)
def fit(p,s):
    f=p.astype('float32');f[...,:3]*=f[...,3:]/255;r=cv2.resize(f,(round(p.shape[1]*s),round(p.shape[0]*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);a=np.clip(r[...,3:],0,255);r=np.dstack([np.clip(r[...,:3]/np.maximum(a/255,1e-3),0,255),a]);o=np.zeros((1240,800,4),'uint8');x=(800-r.shape[1])//2;o[43:43+r.shape[0],x:x+r.shape[1]]=np.round(r);return o
_b=cv2.imread(OUT%('white','back-tight'),-1);BACK_WHITE=np.median(_b[_b[...,3]>250][:,:3],0)  # the back view's own white
Z=[cv2.IMWRITE_PNG_COMPRESSION,9]
for c in('red','white','black'):
    im=cv2.imread(SRC%c);m=mask(im,c);a=soft(m,{'red':4,'white':4,'black':8}[c]);y,x=np.where(a>.02);b=slice(y.min(),y.max()+1),slice(x.min(),x.max()+1);rgb=im.astype('float32')
    if c=='white': # the photo has a strong lilac cast; bring the cloth back to the same white as the back view
        t=rgb[(m>0)&(im.min(2)>170)];rgb=np.clip(rgb*(1+(BACK_WHITE/np.median(t,0)-1)*.95),0,255)
    A=np.dstack([rgb[b],np.clip(a[b]*255,0,255)]).round().astype('uint8');s=800*.96/A.shape[1]
    cv2.imwrite(OUT%(c,'front-m'),fit(A,s),Z);cv2.imwrite((OUT%(c,'front-m')).replace('.png','-tight.png'),cv2.resize(A,(1000,round(A.shape[0]*1000/A.shape[1])),interpolation=cv2.INTER_AREA),Z);print(c,A.shape,'median',np.median(im[m>0],0))
    bk=cv2.imread(OUT%(c,'back-tight'),-1);cv2.imwrite(OUT%(c,'back-m'),fit(bk,A.shape[0]*s/bk.shape[0]),Z)  # rail canvas, same length as the front
