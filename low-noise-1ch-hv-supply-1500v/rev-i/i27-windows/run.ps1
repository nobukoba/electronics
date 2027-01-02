param(
 [Parameter(Mandatory=$true)][string]$Work,
 [ValidateSet("check","coarse","medium","fine","pulse","spice")][string]$Task="check"
)
$ErrorActionPreference="Stop"
$python=Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$workPath=(Resolve-Path -LiteralPath $Work).Path
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:NUMBA_NUM_THREADS="1"
$env:PYTHONUTF8="1"
if($Task -eq "check"){
 & $python -B (Join-Path $PSScriptRoot "check.py") $workPath --smoke
 if($LASTEXITCODE){throw "Check failed"}
 return
}
$folder="em"
switch($Task){
 "coarse" {$options=@("field.py","0.5","512","4.2")}
 "medium" {$options=@("field.py","0.4","512","4.2")}
 "fine" {$options=@("field.py","0.32","512","4.2")}
 "pulse" {$options=@("pulse.py")}
 "spice" {$folder="sim";$options=@("late.py","1000","1","50")}
}
$runDir=Join-Path $workPath ("runs\"+(Get-Date -Format "yyyyMMdd-HHmmss")+"-"+$Task)
New-Item -ItemType Directory -Path $runDir | Out-Null
Copy-Item -LiteralPath (Join-Path $workPath "i27") -Destination $runDir -Recurse
Push-Location (Join-Path $runDir "i27\$folder")
try {
 Write-Host "Run directory: $runDir"
 $options -join " " | Set-Content -LiteralPath "$runDir\command.txt"
 & $python -B -u @options 2>&1 | Tee-Object -FilePath "$runDir\run.log"
 if($LASTEXITCODE){throw "Solver failed. Do not use the copied reference CSV."}
 "Process completed. Compare outputs against the baseline." | Set-Content -LiteralPath "$runDir\DONE.txt"
} finally {Pop-Location}
