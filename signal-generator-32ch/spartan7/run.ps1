$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
New-Item -Force -ItemType Directory -Path work | Out-Null
$base='https://raw.githubusercontent.com/Xilinx/XilinxUnisimLibrary/1c8e05fd1e9a79ceb8b996a0996674122eed086f/verilog/src'
foreach ($src in 'glbl.v','unisims/OBUFDS.v','unisims/OSERDESE2.v') {
    $out=Join-Path 'work' (Split-Path $src -Leaf)
    if (!(Test-Path $out)) {Invoke-WebRequest "$base/$src" -OutFile $out}
}
if (Test-Path ./work/Library/bin/iverilog.exe) {
    $env:Path="$pwd/work/Library/bin;$pwd/work/Library/mingw-w64/bin;"+$env:Path
}
iverilog -g2012 -s tb_uart -s glbl -o work/uart32.vvp work/glbl.v work/OSERDESE2.v work/OBUFDS.v ref.sv sg32.sv uart.sv tb_uart.sv
if ($LASTEXITCODE) {throw 'UART compile failed'}
vvp work/uart32.vvp
if ($LASTEXITCODE) {throw 'UART simulation failed'}
iverilog -g2012 -s tb -s glbl -o work/tx.vvp work/glbl.v work/OSERDESE2.v work/OBUFDS.v ref.sv uart.sv sg32.sv tb.sv
if ($LASTEXITCODE) {throw 'compile failed'}
vvp work/tx.vvp
if ($LASTEXITCODE) {throw 'run failed'}



