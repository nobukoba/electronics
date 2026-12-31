"""Evaluate the existing 0603 input filter without adding parts."""
from tolerance import a,np,csv,coax,json,Path,itertools
d=json.loads(Path('coax.json').read_text())
def test(cf,rs,mi,mo=1.,cl=2,dt=6,width=20,hi=3.3,rp=680,ru=2200,rail=4.84,low=0):
 t=a.net(full=True,edge=1.25,rs=rs,cl=cl,v=rail,cf=cf,width=width)
 t=t.replace('Rp inp 0 10k',f'Rp inp 0 {rp}\nRbias inp vp {ru}').replace('pulse(0 3.3 ',f'pulse({low} {hi} ').replace('Oin a 0 b 0 coax','Xinput a b ci').replace('Oline tx 0 rx 0 coax','Xoutput tx rx co').replace('.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)','\n'.join(coax.net(d[str(m)]).replace('coax',s) for m,s in [(mi,'ci'),(mo,'co')]))
 x,v,w=a.run(t,f'tran {dt}p 80n 0 {dt}p','time lp rx')
 assert x[-1]>=79.99e-9
 x*=1e9
 def times(z,y):
  idx=np.flatnonzero(np.diff(z<y))
  return x[idx]+(y-z[idx])*(x[idx+1]-x[idx])/(z[idx+1]-z[idx])
 n,m=times(w,-.4),times(v,rail/3)
 lo,h=times(w,-.0783),times(w,-.7047)
 return [cf,rs,mi,mo,cl,dt,width,hi,len(m),len(times(w,-.2)),len(n),len(times(w,-.6)),n[1]-n[0] if len(n)==2 else '',h[0]-lo[0] if len(h)==len(lo)==2 else '',lo[1]-h[1] if len(h)==len(lo)==2 else '',w.min(),v.max(),v.min(),rp,ru,rail,low]
cols='pF source_ohm in_m out_m load_pF step_ps width_ns high_V crossings_lp n200 n400 n600 rx_width_ns fall_ns rise_ns minrx_V maxlp_V minlp_V Rp Ru rail low'.split()
if __name__=='__main__':
 with open('bias.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(cols)
  for (rp,ru),rs,mi in itertools.product([(680,2200),(510,1800),(470,1500),(1000,3300)],(35,40,50,55),(.25,1.,2.)):
   w.writerow(test(10,rs,mi,rp=rp,ru=ru));f.flush()
