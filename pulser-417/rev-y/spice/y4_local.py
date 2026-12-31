import y4_board as y
from y4_board import *
def with_local(l,i,b,v,block,p=std,c=12):
    s=active(l,i,b,v,block,p,c)
    with (dst/'local4.csv').open() as f:
        a=list(csv.DictReader(f))
    nodes=['pin','post','ac','mid','match','base','rd','outg']
    # Reference the residual row sums to SHIELD, as in the earlier local approximation.
    scale=float(re.search(r'(?m)^Cpcb5 base vp ([0-9.eE+-]+)p',s)[1])/.4985702973
    added=[]
    for j in range(5,8):
        vals=[float(a[j][row['name']]) for row in a]
        added.append(f'Cloc{j} {nodes[j]} vp {sum(vals)*scale}p')
        for k in range(j):
            added.append(f'Cmut{j}{k} {nodes[j]} {nodes[k]} {-vals[k]*scale}p')
    s=re.sub(r'(?m)^(Cpcb[56]|Ccouple[56][0-9]) .*\n','',s)
    return s.replace('R7 pin','\n'.join(added)+'\nR7 pin')
if __name__=='__main__':
    label=sys.argv[1]
    y.label='local'+label
    y.block=(dst/(label+'.inc')).read_text()
    y.active=with_local
    jobs=[(j,5,3,15) for j in range(103)]
    jobs.extend((j,10,3,15) for j in range(103) if cases[j][1]==3)
    batch('../Y4/board/'+y.label+'.csv',y.run,jobs,'idx length Z0 temp Q1 mc local rail requested_ps pF cell ESR '+fields+' v25 v100 tail absolute late drives fail025 fail050 fail100 method')
