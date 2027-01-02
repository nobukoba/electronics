$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$py='C:/Program Files/KiCad/10.0/bin/python.exe'
$env:OPENBLAS_NUM_THREADS='1'
$env:MPLBACKEND='Agg'
$env:PYTHONPATH=(Resolve-Path '../../../.local/q22lib').Path
python compact.py
if($LASTEXITCODE){throw "compact"}
& $py pads.py
if($LASTEXITCODE){throw 'pads'}
python -u route.py
if($LASTEXITCODE){throw 'route'}
& ./make.ps1
python audit.py *> audit.txt
Get-Content audit.txt -Tail 6
if($LASTEXITCODE){throw 'audit'}
& $py extract.py *> extraction.txt
Get-Content extraction.txt -Tail 3
if($LASTEXITCODE){throw 'extract'}
$env:PYTHONPATH=''
foreach($factor in '1.5','1'){
$env:VIA_SCALE=$factor
& ../../../sim/.venv/Scripts/python.exe simulate.py *> wave.log
if($LASTEXITCODE){throw 'sim'}
Copy-Item summary.csv "summary-$factor.csv"
}


 & $py check_cpl.py *> placement.txt
if($LASTEXITCODE){throw "CPL"}
