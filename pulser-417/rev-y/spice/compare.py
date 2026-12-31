from simulate import *
import simulate
with tempfile.TemporaryDirectory() as td,(here/'compare.csv').open('w',newline='') as f:
    simulate.here=Path(td)
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('case Z_ohm delay_ps peak_mV width_ns reverse_mV positive_mV late_mV late_ns bias_mA'.split())
    s=(here/'Y.cir').read_text()
    a=np.loadtxt(here.parent/'em/shared.csv',delimiter=',',skiprows=1)
    z,d=a[-2,-2:]
    for label,net,p in [('FDTD',s,{}),('static',re.sub('(?m)^Tpad .*',f'Tpad bstart vp bend vp Z0={z} TD={4.4*d}p',s),{}),('noBias',s,dict(R12='1G')),('3904_est',s,dict(Bf=200,Tf='250p',Tr='30n',Cje='4.5p',Cjc='3.5p')),('hot',s,dict(temp=70))]:
        (simulate.here/'Y.cir').write_text(net)
        m,t,v=simulate.run(('saveCompare',p),line=(1,50,0))
        q=t-t[v.argmin()]
        loc=np.where((q>=15)&(q<=50))[0]
        i=np.loadtxt(simulate.here/'saveCompare.csv',delimiter=',',skiprows=1,max_rows=1)[6]
        writer.writerow([label,*re.search(r'Tpad .* Z0=(.*?) TD=(.*?)p',net).groups(),*np.round([-m[0],m[1],m[4],m[5],m[-1],q[loc[v[loc].argmin()]],abs(i)],5)])
