import FreeCAD as F,Part
s=Part.read('fit.step').Solids
a=Part.makeBox(1.3,2.1,1.3,F.Vector(46.1-2.875-.65,52.4-10.8-1.05,7.1))
print('C7 base lid LEMO',*[a.distToShape(t)[0] for t in (s[0],s[1],s[16])])
