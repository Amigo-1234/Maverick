"""Cuts the THANK GOD I'M FLY. tees out of the client's front/back photos (source-images/fly).
Same canvases as scripts/cutouts.mjs: 800x1240 for the rail, plus a tight copy for cards.
The front sleeve hides part of the back view's sleeve, so that corner is completed with the same shirt's other sleeve, mirrored.
Usage: python3 scripts/cutouts_fly.py   (needs numpy, opencv-python-headless)"""
import cv2,numpy as np
from scipy.ndimage import gaussian_filter1d,median_filter
SRC='source-images/fly/fly-%s.jpg';OUT='public/garments/fly-%s-%s.png';K=4
CUT={'red':[(665,277),(731.5,345),(635.5,452.5)],'white':[(670,272.5),(741.5,350.5),(639,458)],'black':[(668.5,271),(741.5,345.5),(632.5,454)]}  # notch, sleeve tip, cuff corner
def big(m): return max(range(1,m[1].max()+1),key=lambda i:(m[1]==i).sum())
def comp(m):
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype('uint8'));k=1+s[1:,4].argmax();m=(l==k).astype('uint8')
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);o=np.zeros_like(m);cv2.drawContours(o,c,-1,1,-1);return o
def colour_mask(im,c):
    f=im.astype(float);m=(f[...,2]-f[...,1]>55) if c=='red' else (cv2.GaussianBlur(f,(0,0),.8).min(2)>118)
    return comp(m)
def string_gap(m): # the tag's dark string would otherwise be cut out of the collar
    m=m.copy();r=(slice(118,200),slice(262,330));m[r]=cv2.morphologyEx(cv2.copyMakeBorder(m[r],20,20,20,20,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))[20:-20,20:-20];return m
def both(im,c):
    if c!='black': return string_gap(colour_mask(im,c))
    # black on dark stone: warp the white shirt's outline (same garment, same layout) onto the black one with a smooth fit to the visible edge
    m=string_gap(colour_mask(cv2.imread(SRC%'white'),'white'));g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('float32'),(0,0),1.0);parts=[];N,T,U=CUT['white'];h,w=g.shape
    F=poly(m.shape,[(0,0),(N[0],0),N,T,U,(U[0]+8,h),(0,h)])>.5
    for part in(m*F,m*~F):
        ct=max(cv2.findContours(part.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float);D=np.zeros_like(ct)
        for rnd in range(4):
            q=ct+D;s=np.c_[gaussian_filter1d(q[:,0],3,mode='wrap'),gaussian_filter1d(q[:,1],3,mode='wrap')];t=np.roll(s,-3,0)-np.roll(s,3,0);n=np.c_[t[:,1],-t[:,0]];n/=np.hypot(*n.T)[:,None]+1e-9
            if cv2.contourArea(ct.astype('float32'),True)<0: n=-n
            W=(8,6,4,3)[rnd];R=np.arange(-W,W+.1,.5);smp=lambda d:cv2.remap(g,(s[:,0]+n[:,0]*d).astype('float32')[None],(s[:,1]+n[:,1]*d).astype('float32')[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
            sc=np.array([sum(smp(d+e) for e in(1,2,3,4))-sum(smp(d-e) for e in(1,2,3,4)) for d in R]);sc=gaussian_filter1d(sc,4,axis=1,mode='wrap');d=R[sc.argmax(0)];ok=(np.abs(d)<W)&(sc.max(0)>30)&(s[:,0]>4)&(s[:,0]<w-5)
            u,v=(ct[:,0]-ct[:,0].mean())/300,(ct[:,1]-ct[:,1].mean())/300;Bm=np.stack([u*0+1,u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3],1);A=np.c_[Bm*n[:,:1],Bm*n[:,1:]];wt=ok.astype(float)
            for _ in range(12): k=np.linalg.lstsq(A*wt[:,None],d*wt,rcond=1e-4)[0];r=np.abs(A@k-d);wt=ok/(1+(r/.8)**2)
            D+=np.c_[Bm@k[:10],Bm@k[10:]]
        print('  black outline residual px',round(float(np.median(r[ok])),2));o=np.zeros(g.shape,'uint8');cv2.fillPoly(o,[np.round((ct+D)*16).astype('int32')],1,shift=4);parts.append(o)
    return parts
def soft(m,tight=3):  # antialiased, slightly tightened edge
    b=cv2.GaussianBlur(cv2.resize(m.astype('float32'),None,fx=K,fy=K,interpolation=cv2.INTER_LINEAR),(0,0),3.2);b=cv2.erode((b>.5).astype('uint8'),np.ones((3,3)),iterations=tight).astype('float32');return cv2.resize(b,None,fx=1/K,fy=1/K,interpolation=cv2.INTER_AREA)
def poly(shape,p): o=np.zeros((shape[0]*K,shape[1]*K),'uint8');cv2.fillPoly(o,[np.round((np.array(p))*K).astype('int32')],1);return cv2.resize(o.astype('float32'),(shape[1],shape[0]),interpolation=cv2.INTER_AREA)
def trim(rgb,a):
    y,x=np.where(a>.02);b=slice(y.min(),y.max()+1),slice(x.min(),x.max()+1);return np.dstack([rgb[b],np.clip(a[b]*255,0,255)]).astype('uint8')
def main():
    for c in CUT:
        im=cv2.imread(SRC%c);h,w=im.shape[:2];m=both(im,c);N,T,U=CUT[c];a=soft(m[1],7) if c=='black' else soft(m)
        F=poly(im.shape,[(0,0),(N[0],0),N,T,U,(672 if 0 else U[0]+8,h),(0,h)]);front=soft(m[0],7) if c=='black' else a*F
        # back view: everything the front shirt does not cover, plus the mirrored sleeve behind it
        rest=a*(1-poly(im.shape,[(0,0),N,(N[0]+.01,N[1]),T,U,(U[0]+8,h),(0,h)]))*(np.arange(w)>U[0]+8);e=[np.where(rest[y]>.5)[0] for y in range(520,720,10)];cx=float(np.median([(x[0]+x[-1])/2 for x in e]))
        # the photo crops the outer sleeve tip: extend the shoulder and cuff lines until they meet
        E=60;im2=cv2.copyMakeBorder(im,0,0,0,E,cv2.BORDER_REPLICATE);rest=cv2.copyMakeBorder(rest.astype('float32'),0,0,0,E,cv2.BORDER_CONSTANT,value=0);w2=w+E;xs=np.arange(1235,1272);col=[np.where(rest[:470,x]>.5)[0] for x in xs]
        t=np.polyfit(xs,[q[0] for q in col],1);b=np.polyfit(xs,[q[-1]+1 for q in col],1);X,Y=np.meshgrid(np.arange(w2),np.arange(h));tip=np.clip(Y-(t[0]*X+t[1])+.5,0,1)*np.clip((b[0]*X+b[1])-Y+.5,0,1)*(X>=1270);rest=np.where(X>=1270,tip,rest)
        fold=cv2.GaussianBlur(im2,(0,0),2.5);im2=np.where((X>=w-3)[...,None],np.stack([np.roll(fold[:,w-6],0)]*w2,1),im2)
        M=np.float32([[-1,0,2*cx],[0,1,0]]);mi=cv2.warpAffine(im2,M,(w2,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);ma=cv2.warpAffine((rest*(X>cx)).astype('float32'),M,(w2,h),flags=cv2.INTER_LINEAR)
        edge=np.interp(np.arange(h),[190,285,345,385,410,437,480],[775,759,751,742,736,732,730])[:,None];z=np.clip((edge-X)/3+.5,0,1)*(Y<462)
        back=rest*(1-z)+ma*z;rgb=im2*(1-z[...,None])+mi*z[...,None]
        A,B=trim(im,front),trim(rgb,back);s=min(800*.96/max(A.shape[1],B.shape[1]),1240*.9/max(A.shape[0],B.shape[0]))
        for n,p in(('front',A),('back',B)):
            f=p.astype('float32');f[...,:3]*=f[...,3:]/255;r=cv2.resize(f,(round(p.shape[1]*s),round(p.shape[0]*s)),interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA);al=np.clip(r[...,3:],0,255);r=np.dstack([np.clip(r[...,:3]/np.maximum(al/255,1e-3),0,255),al])
            o=np.zeros((1240,800,4),'uint8');x=(800-r.shape[1])//2;o[43:43+r.shape[0],x:x+r.shape[1]]=np.round(r);P=[cv2.IMWRITE_PNG_COMPRESSION,9];n=='back' and cv2.imwrite((OUT%(c,n)).replace('.png','-tight.png'),p,P)  # fronts now come from cutouts_fly_front.py
        print(c,A.shape,B.shape,round(s,3))
main()
