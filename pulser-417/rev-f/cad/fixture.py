from build import *
def fixture():
    r=STEPControl_Reader()
    assert r.ReadFile(str(dest/'fit-lemo.step'))==IFSelect_RetDone
    r.TransferRoots()
    from OCP.TopAbs import TopAbs_SOLID
    it=TopExp_Explorer(r.OneShape(),TopAbs_SOLID)
    shapes=[]
    while it.More():
        shapes.append(it.Current())
        it.Next()
    assert len(shapes)==27
    parts=dict(enumerate(shapes[:20]+shapes[-1:]))
    # PCB top faces the bench. Press front edge against stop, slide off axially.
    g=box(x0-7,0,zt-2,7,28,11)
    g=cut(g,pin(x0-8,14,zt+3.5,3.6,10,(1,0,0)))
    g=cut(g,box(x0-8,10.4,zt-3,10,7.2,6.5))
    for y in (0,19):
        g=join(g,box(x0-.1,y,zt,6.1,9,9))
    for y in (0,26.55):
        g=join(g,box(x0-.1,y,zt-2,6.1,1.45,3))
    for key,obj in parts.items():
        assert abs(volume(BRepAlgoAPI_Common(obj,g).Shape()))<1e-6,key
    name,suffix,s='guide','lemo',g
    assert BRepCheck_Analyzer(s).IsValid()
    filename=str(dest/'guide-lemo.step')
    if printed:
        from OCP.BRepMesh import BRepMesh_IncrementalMesh
        from OCP.StlAPI import StlAPI_Writer
        import struct
        from collections import Counter
        mesh=BRepMesh_IncrementalMesh(s,0.015,False,0.14,True)
        assert mesh.IsDone()
        stl=StlAPI_Writer()
        stl.ASCIIMode=False
        out=dest/f'{name}-{suffix}.stl'
        assert stl.Write(s,str(out))
        data=out.read_bytes()
        edges=Counter()
        for tri in struct.iter_unpack('<12fH',data[84:]):
            a,b,c=tri[3:6],tri[6:9],tri[9:12]
            assert len({a,b,c})==3
            edges.update(((a,b),(b,c),(c,a)))
        assert edges and all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
        print('OK closed STL',name,len(edges)//3)
    w=STEPControl_Writer()
    assert w.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone
    assert w.Write(filename)==IFSelect_RetDone
    reader=STEPControl_Reader()
    assert reader.ReadFile(filename)==IFSelect_RetDone
    reader.TransferRoots()
    assert abs(volume(reader.OneShape())-volume(s))<0.01
    print('LEMO alignment fixture PASS')
fixture()
