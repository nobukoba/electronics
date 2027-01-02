$ErrorActionPreference='Stop'
$bin='C:/Program Files/KiCad/10.0/bin'
$cli="$bin/kicad-cli.exe"
& $cli sch erc --exit-code-violations -o erc.txt sg32.kicad_sch
if($LASTEXITCODE){throw 'erc'}
& $cli pcb drc --refill-zones --save-board --all-track-errors --schematic-parity --exit-code-violations -o drc.txt sg32.kicad_pcb
if($LASTEXITCODE){throw 'drc'}
& "$bin/python.exe" export.py
if($LASTEXITCODE){throw 'export'}
$env:PYTHONPATH=(Resolve-Path '../../../.local/q22lib').Path
python planes.py
if($LASTEXITCODE){throw 'planes'}
