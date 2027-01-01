"""Horizontal split, 0.20 mm SMA. Run on a fresh export."""
def horizontal(s):
    start=s.index('    bottom=2.13')
    end=s.index('    # No shallow engraving',start)
    s=s[:start]+'''    # Rebate below PCB. Keep 0.20 radial play and 0.25 axial play.
    def inset(d,z,h):
        from OCP.TopExp import TopExp_Explorer
        b=box(d,d,z,L-2*d,W-2*d,h)
        op=BRepFilletAPI_MakeFillet(b)
        e=TopExp_Explorer(b,TopAbs_EDGE)
        while e.More():
            bb=Bnd_Box()
            BRepBndLib.AddOptimal_s(e.Current(),bb)
            if bb.CornerMax().Z()-bb.CornerMin().Z()>h-.05:
                op.Add(1.7-d,TopoDS.Edge(e.Current()))
            e.Next()
        return op.Shape()
    # Full floor to the root of a continuous inner rim, except at ports.
    base=cut(rounded(0,3.25),box(2,2,1.2,L-4,W-4,4))
    sx=x0+placed['SW1'][2]
    base=cut(base,box(sx-3.7,1.8,1.2,7.4,1.2,3))
    lid=cut(rounded(2.60,H+1.30-2.60),inset(.8,2.40,1.35))
    lid=cut(lid,box(1.1,1.15,3.70,L-2.2,W-2.3,H-3.70))
    # Trim bosses too, after adding them. Rotate traps for balanced webs.
    jack=box(-1,11.25,2.13,4,6.90,6.90)
    base=cut(base,jack)
    lid=cut(lid,jack)
    sx=x0+placed['SW1'][2]
    sy=W-y0-placed['SW1'][3]
    # Rounded port, 6.40 x 4.30, centre Z=3.05. Closed lower lip.
    def capsule(r):
        a=box(sx-1.05,-.5,3.05-r,2.1,2.9,2*r)
        for dx1 in (-1.05,1.05):
            a=join(a,pin(sx+dx1,-.5,3.05,r,2.9,(0,1,0)))
        return a
    opening=capsule(2.15)
    base=cut(base,opening)
    lid=cut(lid,opening)
    # JLC3DP SLA engraved details: nominal 0.85 mm stroke and depth.
    # The outside stays at Y=0. The interior rib stops short of the PCB.
    lid=join(lid,box(1.55,1.0,5.70,21.55,.95,4.95))
    def bar(x,z,w,h):
        return box(x,-.10,z,w,.95,h)
    # Compact custom capitals, H=3.00. 0.85 stroke, 0.80 F counter.
    z0=6.55
    def oval(x):
        def ring(r):
            b=bar(x+1.30-r,z0+1.30,2*r,.40)
            for z in (z0+1.30,z0+1.70):
                b=join(b,pin(x+1.30,-.1,z,r,.95,(0,1,0)))
            return b
        return cut(ring(1.30),ring(.45))
    for xi in (sx-9.65,sx+1.30):
        lid=cut(lid,oval(xi))
    for xi in (sx-6.15,sx-3.25):
        lid=cut(lid,bar(xi,z0,.85,3.00))
        lid=cut(lid,bar(xi+.80,z0+2.15,1.20,.85))
        lid=cut(lid,bar(xi+.80,z0+.50,.98,.85))
    # Normal stroke of the oblique is 1.02 / sqrt(1+(1.78/3)**2).
    xN=sx+4.80
    for xi in (xN,xN+2.05):
        lid=cut(lid,bar(xi,z0,.85,3.00))
    poly=BRepBuilderAPI_MakePolygon()
    for ddx,ddz in ((.05,3.00),(1.07,3.00),(2.85,0),(1.83,0)):
        poly.Add(gp_Pnt(xN+ddx,-.10,z0+ddz))
    poly.Close()
    lid=cut(lid,BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,.95,0)).Shape())
''' +s[end:]
    s=s.replace('probe=pin(sx+u,-3,zb-.75,2,3+tip','probe=pin(sx+u,-3,3.05,2,3+tip')
    s=s.replace('4 mm gauge, relief depth 1.30 mm','4 mm gauge at Z=3.05, 0.90 mm lower lip')
    s=s.replace('30+i*60','15+i*60')
    s=s.replace('    assert min(x0-',"""    rebate=cut(box(-1,-1,2.35,L+2,W+2,2),inset(1.,2.30,2.2))
    base=cut(base,rebate)
    assert min(x0-""")
    return s

if __name__=='__main__':
    from y4g_vent import generate
    generate(False,tight=True,slim=True)
