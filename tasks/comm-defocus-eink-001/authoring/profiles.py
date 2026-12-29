"""Assign optical profiles using only controls and queries. Run beside reveal.py."""
from pathlib import Path
import sys

import numpy as np
from reveal import load_image


def response(a, radius):
    # The first disk-MTF zero is near 0.61/R cycles per working pixel.
    # A radial window averages orientations. A Hann window suppresses crop edges.
    h,w = a.shape
    taper = np.outer(np.hanning(h), np.hanning(w))
    amplitude = np.abs(np.fft.fft2(taper*(a-a.mean())))
    r = np.hypot(np.fft.fftfreq(h)[:,None],np.fft.fftfreq(w)[None,:])
    return amplitude[np.abs(r-0.61/radius)<0.0012].mean()


def run(folder):
    from reveal import field_and_aperture, attenuation, calibrate
    radii = {}
    for name in "XY":
        field, prior = field_and_aperture(load_image(folder, name+"_point"))
        y = attenuation(load_image(folder, name+"_blurred"),field)
        sharp = load_image(folder, name+"_sharp")
        _,radii[name],_ = calibrate(sharp, y, prior)
    values={}
    for key in ["X_blurred","Y_blurred",*"ABCDEFGHIJ"]:
        a=load_image(folder,key)
        values[key]=response(a,radii["Y"])/response(a,radii["X"])
    bigger = "X" if values["X_blurred"] > values["Y_blurred"] else "Y"
    other = "Y" if bigger=="X" else "X"
    queries=sorted("ABCDEFGHIJ",key=values.get,reverse=True)
    print("Control ratios",values["X_blurred"],values["Y_blurred"])
    for i,key in enumerate(queries):
        print(key,round(values[key],4),bigger if i<5 else other)

if __name__=="__main__":
    run(Path(sys.argv[1]))
