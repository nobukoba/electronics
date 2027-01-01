# Run in spartan7 after compare-parts.ps1. No hardware access.
set dest work/ila-xc7s15ftgb196-2
open_checkpoint $dest/routed.dcp
report_power -file $dest/power.rpt
close_design
