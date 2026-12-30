from verify import *
verify('steps.csv',[('test',nom,l,ps,3,2.5,1,.55) for l in ('shared','field') for ps in [1,2]])
