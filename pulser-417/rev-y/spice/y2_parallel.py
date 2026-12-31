from y2_full import *
def opts():
    for r,c in [(4.7,1),(6.8,.68),(8.2,.68),(6.8,1)]:
        for j,(l,a,b,w,d) in enumerate([(47,56,3.3,51,330),(56,56,2.2,56,330),(47,56,2.2,47,470)]):
            yield f'{r}-{c}-{j}',design(a=d,e=l,base=(100,c,0,a,b,22,1,w,1))[:12]+(r,l,0,560)
if __name__=='__main__':batch('parallel.csv',full,compare(opts()),fh)
