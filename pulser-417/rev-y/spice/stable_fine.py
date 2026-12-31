"""Final paired comparisons against a second, independently meshed board."""
from stable_em import checks,read
from stable_alt import paired_alt,evaluate,c9
from stable_stress import combo
from stable import *
def fine():
    labels=checks(.16)
    h=labels[-1]
    from stable_fig import capture,draw
    capture(h)
    if (out/'mc03-grid20_1020.csv').exists():draw()
    batch('paired16',paired(labels))
    paired_alt(h)
    batch('combined-'+h,[j for j in combo(h) if j[2]!=50])
    batch('steps16',[(label,nom(label),50,k) for label in labels for k in [5,2,1]])
    for label in labels[:-1]:
        paired_alt(label)
    batch('loads16',loadcases(h))
if __name__=='__main__':fine()
