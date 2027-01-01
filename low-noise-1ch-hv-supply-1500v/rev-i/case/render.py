from PIL import Image,ImageDraw,ImageFont
import tempfile,itertools
check=[]
for (n,(s,_)),(m,(t,_)) in itertools.combinations(items.items(),2):
 a=s.BoundingBox();b=t.BoundingBox()
 if all(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))>1e-5 for k in 'xyz'):
  vol=s.intersect(t).Volume()
  if vol>1e-5:check.append((n,m,vol))
print('overlap',check,flush=True)
Path('check.txt').write_text(f'{len(items)} valid parts, {len(items)*(len(items)-1)//2} pairs screened. Intersections > 1e-5 mm3: {check}\nGuide to pad axial gap 0.36 mm, radial margin 0.50 mm nominal.\n')
ren=vtk.vtkRenderer();win=vtk.vtkRenderWindow()
win.SetOffScreenRendering(1);win.AddRenderer(ren)
ren.SetBackground(.91,.936,.95);ren.SetBackground2(.98,.988,1);ren.GradientBackgroundOn()
cam=ren.GetActiveCamera();cam.ParallelProjectionOn()
actors={}
with tempfile.TemporaryDirectory() as tmp:
 for n,(s,col) in items.items():
  f=tmp+'/part.stl';s.exportStl(f,.015,.1)
  rd=vtk.vtkSTLReader();rd.SetFileName(f);rd.Update()
  norm=vtk.vtkPolyDataNormals();norm.SetInputData(rd.GetOutput());norm.SetFeatureAngle(35);norm.Update()
  mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(norm.GetOutput())
  a=vtk.vtkActor();a.SetMapper(mapper);actors[n]=a
  prop=a.GetProperty();prop.SetColor(*col);prop.SetAmbient(.38);prop.SetDiffuse(.66);prop.SetSpecular(.12);prop.SetSpecularPower(28)
  ren.AddActor(a)
 for view,pos,target,scale,w,h in [('case',(209,-254,268),(80,55,25),92,1800,1410),('inside',(132,-100,391),(80,56,26),91,1800,1410),('pcb',(80,84,300),(80,84,40),37,1800,840),('front',(80,-300,30),(80,0,28),36,1800,750)]:
  for n,a in actors.items():
   a.SetVisibility((view not in ['inside','pcb'] or not n.startswith('lid')) and (view!='pcb' or n.startswith(('board','ink','silk','TP'))))
  win.SetSize(w,h);cam.SetPosition(*pos);cam.SetFocalPoint(*target);cam.SetViewUp(*((0,1,0) if view=='pcb' else (0,0,1)));cam.SetParallelScale(scale);ren.ResetCameraClippingRange();win.Render()
  capture=vtk.vtkWindowToImageFilter();capture.SetInput(win);capture.Update()
  png=vtk.vtkPNGWriter();png.SetFileName(view+'.png');png.SetInputConnection(capture.GetOutputPort());png.Write()
im=Image.new('RGB',(1800,1280),'#edf3f6')
for name,x,y,w,h in [('case',0,90,900,705),('inside',900,90,900,705),('front',0,862,900,375),('pcb',900,862,900,420)]:
 im.paste(Image.open(name+'.png').resize((w,h),Image.Resampling.LANCZOS),(x,y))
d=ImageDraw.Draw(im)
for x,y,t in [(35,26,'01    HV01    /    REV I      +1500 V   PMT SUPPLY'),(935,26,'02    LID REMOVED    /    PCB ACCESS'),(35,811,'03    FRONT PANEL'),(935,811,'04    MON PADS    /    F.SilkS    •    FIT STUDY')]:
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',28),fill='#153750')
im.save('overview.png');im.resize((925,658)).save('preview.png')


