from y3_joint import *
if __name__=='__main__':
    core.std=(*std[:7],18,*std[8:])
    core.label='alt18'
    core.block=(dst/'relief.inc').read_text()
    batch('../Y3/alt18.csv',core.run,[(j,p,3,15) for j in range(103) if cases[j][1]==3 or j==9 for p in (5,10)],'idx length Z0 temp Q1 mc local rail requested_ps pF cell ESR '+end+' fail025 fail050 fail100')
    batch('../Y3/joint18.csv',joint,list(product([5,10],*[[.99,1.01]]*5)),'pF R13 R14 L2 R10 R9 '+end)
