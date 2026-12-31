from multi_run import *
if __name__=='__main__':
    batch('matched-mc',[job for label in ('seven','lemo') for variant in ('H','Y1M') for job in mc(label,variant)])
    batch('compare',[(label,v,'nom',cap,term,{},False) for label in ('seven','lemo') for v in ('Y1M','H') for cap,term in [(2,50),(5,50),(5,48),(5,52),(10,50)]])
    batch('wide-mc',mc('wide','H')+mc('wide','Y1M'))
    batch('wide-nom',[('wide',v,'nom',cap,50,{},False) for v in ('Y1M','H') for cap in (2,5)])
    batch('pilot',[x for key in options for x in mc('seven',key) if x[2] in ['mc28','mc30']]+[('seven',v,'nom',5,50,{},True) for v in options])
    batch('lemo-mc',mc('lemo','A')+mc('lemo','C'))
    batch('resolution',[(label,v,'fine-'+tag,cap,r,d,False) for label in ('seven','lemo') for _,v,tag,cap,r,d,_ in mc(label,'H') if tag in ['mc28','mc30']])
