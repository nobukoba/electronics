"""Horizontal split, 0.20 mm SMA. Run on a fresh export."""
def horizontal(s):
    start=s.index('    bottom=2.13')
    end=s.index('    # No shallow engraving',start)
    s=s[:start]+'''    # Rebate below PCB. Keep 0.30 radial play and 0.20 axial play.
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
    base=cut(rounded(0,3.78),box(2.35,2.35,1.2,L-4.7,W-4.7,4))
    sx=x0+placed['SW1'][2]

    lid=cut(rounded(3.63,H+1.30-3.63),inset(1.,3.00,1.65))
    lid=cut(lid,box(1.1,1.15,4.60,L-2.2,W-2.3,H-4.60))
    # Trim bosses too, after adding them. Rotate traps for balanced webs.
    jack=box(-1,11.25,2.68,4,6.90,6.90)
    base=cut(base,jack)
    lid=cut(lid,jack)
    sx=x0+placed['SW1'][2]
    sy=W-y0-placed['SW1'][3]
    # Rounded rectangle: 7.70 x 4.50, access to all SW1 positions.
    opening=box(sx-3.85,-.5,2.80,7.70,3.2,1.60)
    opening=join(opening,box(sx-2.4,-.5,1.35,4.8,3.2,4.50))
    for dx1 in (-2.4,2.4):
        for z1 in (2.80,4.40):
            opening=join(opening,pin(sx+dx1,-.5,z1,1.45,3.2,(0,1,0)))
    base=cut(base,opening)
    lid=cut(lid,opening)
    # JLC3DP SLA: minimum 0.80 mm recess, 0.85 mm stroke.
    tool_depth=.10+.80  # cutter begins outside the face at -0.10
    # The outside stays at Y=0. The interior rib stops short of the PCB.
    lid=join(lid,box(1.55,1.0,6.10,21.55,.95,4.55))
    def bar(x,z,w,h):
        return box(x,-.10,z,w,tool_depth,h)
    # Compact custom capitals, H=3.00. 0.85 stroke, 0.80 F counter.
    z0=6.95
    def oval(x):
        def ring(r):
            b=bar(x+1.30-r,z0+1.30,2*r,.40)
            for z in (z0+1.30,z0+1.70):
                b=join(b,pin(x+1.30,-.1,z,r,tool_depth,(0,1,0)))
            return b
        return cut(ring(1.30),ring(.45))
    # Shift whole words outwards, leaving 4.15 mm between F and O.
    off=sx-.80
    on=sx+.80
    assert off-9.65>1.70 and on+7.70<23.10
    for xi in (off-9.65,on+1.30):
        lid=cut(lid,oval(xi))
    for xi in (off-6.15,off-3.25):
        lid=cut(lid,bar(xi,z0,.85,3.00))
        lid=cut(lid,bar(xi+.80,z0+2.15,1.20,.85))
        lid=cut(lid,bar(xi+.80,z0+.50,.98,.85))
    # Keep the N diagonal 0.85 mm wide perpendicular to its axis.
    half=.85*math.hypot(1,1.78/3)/2
    xN=on+4.80
    for xi in (xN,xN+2.05):
        lid=cut(lid,bar(xi,z0,.85,3.00))
    poly=BRepBuilderAPI_MakePolygon()
    for ddx,ddz in ((.56-half,3.00),(.56+half,3.00),(2.34+half,0),(2.34-half,0)):
        poly.Add(gp_Pnt(xN+ddx,-.10,z0+ddz))
    poly.Close()
    lid=cut(lid,BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,tool_depth,0)).Shape())
''' +s[end:]
    s=s.replace('probe=pin(sx+u,-3,zb-.75,2,3+tip','probe=pin(sx+u,-3,3.60,2,3+tip')
    s=s.replace('4 mm gauge, relief depth 1.30 mm','4 mm gauge at Z=3.60, 1.35 mm lower lip')
    s=s.replace('30+i*60','15+i*60')
    s=s.replace('    assert min(x0-',"""    rebate=cut(box(-1,-1,3.43,L+2,W+2,2),inset(1.30,2.90,2.2))
    base=cut(base,rebate)
    assert min(x0-""")
    # Move the assembly as a unit. Retain the PCB, hardware and outside envelope.
    for before,after in [
        ('zb,zt=3.5,5.1','zb,zt=4.05,5.65'),
        ('1.55 if mode','0.82 if mode'), ('seat=2.65','seat=1.92'),
        ('seat-tip>=1.1-1e-6 and zb-seat>=.85','seat-tip>=1.1-1e-6 and zb-seat>1.5'),
        ('4.32,seat+.1','4.31,seat+.1'),
        ('1.15,3.42,zb-1.15','1.15,3.99,zb-1.15'),
        ('-.1,1.2,4','-.1,1.40,4.5'),
        ('pin(x,y,4,1.2,13)','pin(x,y,4,1.40,13)'),
        ('top-.10,2.2,2','top-.10,2.35,2'),
    ]:
        assert s.count(before)==1,before
        s=s.replace(before,after)
    # Unite post sides with the shell. Right posts open towards the holder.
    start=s.index('        if x<x0+5:')
    end=s.index('        lid=join(lid,foot)',start)
    s=s[:start]+"""        foot=box(x-3.45,y-3.45,zt,6.90,6.90,H-zt)
        if x>x0+5:
            foot=cut(foot,box(x-3.55,y-3.55,zt-.1,2.35,7.1,H-zt+.2))
            foot=cut(foot,box(x-1.35,y-1.40,zt-.1,1.35,2.80,H-zt+.2))
""" +s[end:]
    # At the rear the pocket floor used to form a 0.17 mm ledge over the
    # holder. Continue the bore through the unsupported sector only.
    marker='        # Envelopes only, the threads are not modeled.'
    assert s.count(marker)==1
    s=s.replace(marker,"""        if x>x0+5:
            sector=BRepAlgoAPI_Common(pin(x,y,H,2.35,2.0),
                                      box(x-3.,y-3.,H-.30,2.85,6.,2.5)).Shape()
            lid=cut(lid,sector)
"""+marker)
    return s

if __name__=='__main__':
    from y4g_vent import generate
    generate(False,tight=True,slim=True)
