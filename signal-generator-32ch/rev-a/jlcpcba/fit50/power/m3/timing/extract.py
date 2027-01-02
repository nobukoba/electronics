import pcbnew as k,json
b=k.LoadBoard('../sg32.kicad_pcb')
tracks=[];vias=[]
def pt(p):return [round(p.x/1e6-100,6),round(p.y/1e6-60,6)]
for t in b.GetTracks():
 n=t.GetNetname()
 if not n.startswith('/CH'):continue
 if isinstance(t,k.PCB_VIA):vias.append([n,pt(t.GetPosition()),t.GetWidth(k.F_Cu)/2e6,t.GetDrillValue()/2e6])
 else:tracks.append([n,b.GetLayerName(t.GetLayer()),pt(t.GetStart()),pt(t.GetEnd()),t.GetWidth()/1e6])
print(len(tracks),len(vias))
assert len({t[0] for t in tracks})==64
json.dump([tracks,[],vias],open('sg32.json','w'))
