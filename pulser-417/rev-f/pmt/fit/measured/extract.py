"""Digitize PM4 on p.10 of the PLOS ONE printable PDF, 2017, Fig 9.
A. Wieczorek et al., https://doi.org/10.1371/journal.pone.0186728.g009
CC BY 4.0. Derived data, not the original oscilloscope samples.
"""
import pypdfium2 as pdf
import sys
from pathlib import Path
import numpy as np
d=pdf.PdfDocument(sys.argv[1])
p=d[9]
a,b,c=np.asarray(next(p.get_objects(filter=[3])).get_bitmap().to_pil().convert('RGB'),dtype=int).transpose(2,0,1)
assert a.shape==(952,1300)
m=(a>140)&(a-b>70)&(c-b>70)
m[200:,800:]=False # legend
x=np.arange(171,1273)
assert m[:,x].any(axis=0).all()
y=np.array([np.median(np.flatnonzero(m[:,i])) for i in x])
t=(x-352.5)/36.85
np.savetxt(Path(__file__).with_name('pm4.csv'),np.c_[t,(76.5-y)/680],fmt='%.7f',delimiter=',',header='time_ns,normalized_V',comments='')
