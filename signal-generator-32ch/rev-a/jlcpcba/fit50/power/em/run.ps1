param([string[]]$cases=@('one_0.1','pair_0.1','one_0.075','pair_0.075','one_0.1_lf','pair_0.1_lf','one_0.075_lf','pair_0.075_lf'))
$ErrorActionPreference='Stop'
$env:CSXCAD_INSTALL_PATH=$env:OPENEMS_INSTALL_PATH
$env:Path="$env:OPENEMS_INSTALL_PATH;$env:Path"
Set-Location $PSScriptRoot
& 'C:/Program Files/KiCad/10.0/bin/python.exe' verify_geometry.py
if($LASTEXITCODE){throw "geometry"}
foreach($case in $cases){
 & ../../../../../sim/.venv/Scripts/python.exe em.py $case
 if($LASTEXITCODE){throw 'mesh'}
 Push-Location work/$case
 & "$env:OPENEMS_INSTALL_PATH/openEMS.exe" model.xml --numThreads=6 *> solver.log
 if($LASTEXITCODE){throw 'FDTD'}
 Get-Content solver.log -Tail 4
 Pop-Location
}
