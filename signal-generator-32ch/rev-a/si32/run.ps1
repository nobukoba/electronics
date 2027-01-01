param([string]$Mode)
$ErrorActionPreference='Stop'
$env:CSXCAD_INSTALL_PATH=$env:OPENEMS_INSTALL_PATH
$env:PATH="$env:OPENEMS_INSTALL_PATH;$env:PATH"
Set-Location $PSScriptRoot
& ../../sim/.venv/Scripts/python.exe em.py $Mode
if ($LASTEXITCODE) {throw 'geometry'}
Set-Location work/$Mode
& "$env:OPENEMS_INSTALL_PATH/openEMS.exe" model.xml --numThreads=8 *> solver.log
if ($LASTEXITCODE) {throw 'openEMS'}
Get-Content solver.log -Tail 6
