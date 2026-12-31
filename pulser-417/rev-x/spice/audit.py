from simulate import *
if __name__=='__main__':
    sweep([('auditFine',dict(step=2)),('auditLong',dict(long=1)),('auditDual',dict(dual=1)),('auditDualFine',dict(dual=1,step=2))])
