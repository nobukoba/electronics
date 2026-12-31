from y3_limits import *
import y3_fields as core, y3_limits as lim, y3_fab as fab, y3_extra as extra
import y3_margin11 as margin
lim.std=core.std=fab.std=extra.std=(*std[:7],15,*std[8:])
end=fields+' v25 v100 tail absolute late drives'
if __name__=='__main__':
    job=list(product([45,52,97],[.95,1.05],[.95,1.05],[.95,1.05],[.98,1.02]))
    batch('../Y3/limits15.csv',limits,job,'idx C2 C10 C7 L1 '+end)
    for tag in ('relief','0.2'):
        core.label=tag+'-15'
        core.block=(dst/(tag+'.inc')).read_text()
        jobs=[(j,5,3,15) for j in range(103)]+[(j,10,3,15) for j in range(103) if cases[j][1]==3]
        batch('../Y3/'+core.label+'.csv',core.run,jobs,'idx length Z0 temp Q1 mc local rail requested_ps pF cell ESR '+end+' fail025 fail050 fail100')
    batch('../Y3/fab15.csv',fab.evaluate,[(c,j) for c in ('wide','thin') for j,x in enumerate(cases[:103]) if x[1]==3],'corner idx '+end)
    batch('../Y3/extra15.csv',extra.detail,[a for a in extra.extra() if a[-2]!=2],'mesh idx Z0 temp Q1 mc local rail pF step method '+end)
