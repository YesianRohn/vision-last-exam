"""Additional stroke diagnostic. Fit an edge-softened pupil and distortion to the two controls only.
Usage: python fine_detail.py environment/assets /tmp/fine Y F
"""
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.fft import rfft2,irfft2
from scipy.optimize import least_squares

cv.setNumThreads(1)
yy,xx=np.mgrid[-365:365,-590:590].astype(np.float32)
dy,dx=np.mgrid[-78:79,-78:79].astype(np.float32)


def pupil(radius,sigma,falloff):
    rr=(dx*dx+dy*dy)/(radius*radius)
    aperture=np.clip(radius+.5-radius*np.sqrt(rr),0,1)*np.exp(-falloff*rr)
    return cv.GaussianBlur(aperture/aperture.sum(),(0,0),sigma)


def fit(sharp,obs):
    x,y=xx[85:-85:6,100:-100:6],yy[85:-85:6,100:-100:6]
    data=cv.GaussianBlur(obs,(0,0),1.5)[85:-85:6,100:-100:6]
    def error(p):
        a,b,c,d,e,f,r,s,z,m,n=p
        blurred=cv.filter2D(sharp,-1,pupil(r,s,z))
        sample=cv.remap(blurred,(a*x+b*y+590+e).astype("f"),
                        (c*x+d*y+385+f).astype("f"),cv.INTER_LINEAR)
        return (m*sample+n*sample**2-data).ravel().astype(float)
    def jacobian(p):
        v=error(p)
        delta=np.array([.001,.001,.001,.001,.2,.2,.16,.14,.03,.01,.01])
        return np.stack([(error(p+q)-v)/q.sum() for q in np.diag(delta)],axis=1)
    trials=[]
    for radius in (45.,52.):
        p0=np.array([1.04,0.,0.,1.04,0.,2.,radius,4.,.2,.45,.0])
        trials.append(least_squares(error,p0,jacobian,max_nfev=18))
    return min(trials,key=lambda u:u.cost).x


def invert(y,k,tv,steps=100):
    # Box-constrained density with anisotropic total variation, circular boundary on blank margins.
    def diff(x,i):
        return x-np.roll(x,1,axis=i)
    def adj(x,i):
        return x-np.roll(x,-1,axis=i)
    w,t=.001,.00026
    arg=rfft2(y)*k.conj()
    impulse=np.zeros_like(y)
    impulse[0,0]=1
    spec=sum(abs(rfft2(diff(impulse,i)))**2 for i in (0,1))
    inv=1/(abs(k)**2+w+t*spec)
    u=irfft2(arg/(abs(k)**2+w))
    v=0
    r=[0,0]
    for _ in range(steps):
        z=np.clip(u+v-.012,0,1)
        v=u+v-z
        rhs=w*(z-v)
        for i in (0,1):
            g=diff(u,i)+r[i]
            r[i]=np.clip(g,-tv/t,tv/t)
            rhs+=t*adj(g-2*r[i],i)
        u=irfft2((arg+rfft2(rhs))*inv)
    return u


def run(folder,out,group,keys,inspect=None):
    def load(s):
        return cv.imread(str(folder/(s+".png")),cv.IMREAD_UNCHANGED).astype('f')
    raw=load(group+"_point")
    annulus=xx**2+yy**2
    field=np.stack([xx**2,yy**2,xx*yy,xx,yy,np.ones_like(xx)],axis=-1)
    keep=(annulus>68**2)&(annulus<130**2)
    fit_bg=np.linalg.lstsq(field[keep],raw[keep],rcond=None)[0]
    bg=cv.GaussianBlur(np.where(annulus<66**2,field@fit_bg,raw),(0,0),3)
    def attenuation(s):
        signal=1-load(s)/bg
        return signal-np.median(signal[50:80,140:-140])
    sharp=(load(group+"_sharp")<26000).astype('f')
    a,b,c,d,e,f,r,s,z,m,n=fit(sharp,attenuation(group+"_blurred"))
    print(group,'control model',r,s,z,m,n)
    ref=cv.remap(sharp,(a*xx+b*yy+590+e).astype('f'),(c*xx+d*yy+385+f).astype('f'),cv.INTER_LINEAR)
    def crop(x):
        return cv.resize(x[65:665,110:1070],(384,240),interpolation=cv.INTER_AREA)
    def density(key):
        q=crop(attenuation(key))
        return (2*q/(m+np.sqrt(np.clip(m*m+4*n*q,.00001,None)))).astype('f')
    big=np.zeros_like(raw)
    big[287:444,512:669]=pupil(r,s,z)
    h=rfft2(np.fft.ifftshift(crop(big)*6.25))
    xspec,yspec=rfft2(crop(ref)),rfft2(density(group+"_blurred"))
    y,x=np.mgrid[-120:120,-192:192].astype("f")
    mask=np.clip((r/2.5+11-np.hypot(x,y))/6,0,1)
    for _ in range(15):
        dh=(yspec-h*xspec)*xspec.conj()/(abs(xspec)**2+5000)
        spatial=np.fft.fftshift(irfft2(h+dh))*mask
        h=rfft2(np.fft.ifftshift(cv.GaussianBlur(spatial,(0,0),.42)))
    for key in keys:
        panel=invert(density(key),h,.000058)
        if inspect is not None:
            inspect(sharp,density(key),h,panel)
        image=np.uint8(np.clip(255-325*panel,0,255))
        cv.imwrite(str(out/(key+".png")),cv.resize(image,(960,600),interpolation=cv.INTER_CUBIC))


if __name__=="__main__":
    inputs,dest=map(Path,sys.argv[1:3])
    dest.mkdir(exist_ok=True,parents=True)
    if len(sys.argv)!=5:
        raise SystemExit("Provide the inputs, output directory, profile letter and query IDs from profiles.py.")
    run(inputs,dest,sys.argv[3],sys.argv[4])
