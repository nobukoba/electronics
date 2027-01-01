$ErrorActionPreference='Stop'
$bin='C:/Program Files/KiCad/10.0/bin'
& "$bin/python.exe" plot.py
if($LASTEXITCODE){throw 'plot'}
& "$bin/kicad-cli.exe" pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,Edge.Cuts --subtract-soldermask --no-netlist --no-x2 -o gerber/ lvds16.kicad_pcb|Out-Null
if($LASTEXITCODE){throw 'gerber'}
& "$bin/kicad-cli.exe" pcb export gerbers -l F.Silkscreen --subtract-soldermask --no-netlist --no-x2 -o silktrim/ plot.kicad_pcb|Out-Null
if($LASTEXITCODE){throw 'silk'}
Copy-Item silktrim/plot-F_Silkscreen.gto gerber/lvds16-F_Silkscreen.gto
& "$bin/kicad-cli.exe" pcb export drill --excellon-separate-th -o gerber/ lvds16.kicad_pcb|Out-Null
if($LASTEXITCODE){throw 'drill'}
Compress-Archive -Path (Get-ChildItem gerber/lvds16-* -Exclude *.gbrjob).FullName -DestinationPath LVDS16-StockF.zip -Force
