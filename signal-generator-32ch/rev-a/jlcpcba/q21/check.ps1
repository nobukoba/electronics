$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$cli='C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
python build.py
if ($LASTEXITCODE) {throw 'build'}
& $cli sch erc -o erc.txt sg32.kicad_sch
& $cli pcb drc --refill-zones --save-board --schematic-parity -o drc.txt sg32.kicad_pcb
Get-Content drc.txt -First 22
Get-Content erc.txt -First 8
