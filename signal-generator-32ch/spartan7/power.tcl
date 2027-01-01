# Run in spartan7 after compare-parts.ps1. No hardware access.
set part xc7s15ftgb196-2
if {$argc > 0} {set part [lindex $argv 0]}
if {$part ni {xc7s6ftgb196-2 xc7s15ftgb196-2}} {error "Unsupported part"}
set dest work/ila-$part
open_checkpoint $dest/routed.dcp
report_power -file $dest/power.rpt
close_design
