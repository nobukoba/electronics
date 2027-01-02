$ErrorActionPreference='Stop'
$bin='C:/AMDDesignTools/2025.2/Vivado/bin'
New-Item -ItemType Directory -Force work|Out-Null
& "$bin/xvlog.bat" -sv sg32.sv uart.sv tb.sv
if($LASTEXITCODE){throw 'xvlog'}
& "$bin/xvlog.bat" "$bin/../data/verilog/src/glbl.v"
& "$bin/xelab.bat" -L unisims_ver -L secureip work.tb work.glbl -s check
if($LASTEXITCODE){throw 'xelab'}
& "$bin/xsim.bat" check -runall
if($LASTEXITCODE){throw 'xsim'}
