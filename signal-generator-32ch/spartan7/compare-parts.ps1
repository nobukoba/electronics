# Local reports only. Does not program a board or modify the selected BOM.
$ErrorActionPreference = 'Stop'
$vivado = (Get-Command vivado -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (!$vivado) {
    $vivado = 'C:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat'
    if (!(Test-Path -LiteralPath $vivado)) { throw 'Run from the Vivado command prompt or add Vivado bin to PATH.' }
}
Push-Location $PSScriptRoot
try {
    $failed = @()
    foreach ($part in 'xc7s6ftgb196-2','xc7s15ftgb196-2') {
        $dir = "work/ila-$part"
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        & $vivado -mode batch -log "$dir/compare.log" -journal "$dir/compare.jou" -source implement.tcl -tclargs ila $part
        if ($LASTEXITCODE -ne 0 -or !(Test-Path "$dir/validated.txt")) {
            $failed += $part
        } else { Write-Output "$part completed. Inspect $dir/timing.rpt, hierarchy.rpt, drc.rpt, check.rpt and route.rpt." }
    }
    if ($failed.Count) {throw "Implementation incomplete for $failed"}
} finally { Pop-Location }

