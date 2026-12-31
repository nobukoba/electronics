"""Paired rerun of the same 36 parts and loads on a shorter line."""
from receiver_stress import report,stress
if __name__=='__main__':
    report([(name,.5,cap,term,z,dt,params) for name,length,cap,term,z,dt,params in stress() if name.startswith('mc')],'short')
