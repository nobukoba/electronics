# vivado -mode batch -source implement.tcl (from spartan7)
# Optional arguments: -tclargs ila xc7s15ftgb196-2
set debug [expr {[lindex $argv 0] eq "ila"}]
set part xc7s15ftgb196-2
if {$argc > 1} {set part [lindex $argv 1]}
if {$part ni {xc7s15ftgb196-2 xc7s6ftgb196-2}} {error "Unexpected part"}
set dest work/vivado
if {$debug} {set dest work/ila-$part}
file mkdir $dest
if {[file isfile $dest/validated.txt]} {file delete $dest/validated.txt}
if {$debug} {
  create_project -in_memory -part $part
  set ipdir [file normalize $dest/ip-[clock microseconds]]
  file mkdir $ipdir
  create_ip -name ila -vendor xilinx.com -library ip -module_name sg32_ila -dir $ipdir
  set_property -dict [list CONFIG.C_NUM_OF_PROBES 1 CONFIG.C_PROBE0_WIDTH 46 CONFIG.C_DATA_DEPTH 1024] [get_ips sg32_ila]
  generate_target all [get_ips sg32_ila]
  synth_ip [get_ips sg32_ila]
  read_verilog -sv {uart.sv sg32.sv}
  read_xdc sg32.xdc
  synth_design -top sg32_top -part $part -verilog_define SG32_ILA
} else {
  create_project -in_memory -part $part
  read_verilog -sv {uart.sv sg32.sv}
  read_xdc sg32.xdc
  synth_design -top sg32_top -part $part
}
opt_design
place_design
phys_opt_design
route_design
report_utilization -hierarchical -file $dest/hierarchy.rpt
report_io -file $dest/io.rpt
report_drc -file $dest/drc.rpt
report_clock_utilization -file $dest/clocks.rpt
report_route_status -file $dest/route.rpt
report_timing_summary -delay_type min_max -report_unconstrained -file $dest/timing.rpt
report_utilization -file $dest/utilization.rpt
check_timing -verbose -file $dest/check.rpt
report_pulse_width -file $dest/pulse-width.rpt
if {$debug} {report_bus_skew -file $dest/bus-skew.rpt}
report_timing -from [get_clocks -of_objects [get_pins mmcm/CLKOUT1]] -to [get_pins -hier -filter {REF_PIN_NAME =~ D? && NAME =~ *tx/D?}] -max_paths 32 -nworst 1 -file $dest/serializer.rpt
foreach primitive {OBUFDS OSERDESE2} {
  set count [llength [get_cells -hier -filter "REF_NAME == $primitive"]]
  if {$count != 32} {error "$count instances of $primitive, expected 32"}
}
foreach kind {min max} {
  set path [get_timing_paths -delay_type $kind -max_paths 1]
  if {![llength $path] || [get_property SLACK $path] < 0} {error "Timing check failed ($kind)"}
}
if {$debug} {
  if {![llength [get_debug_cores -quiet *capture*]]} {
    error "Expected an implemented ILA"
  }
  if {![llength [get_cells -hier -filter {REF_NAME == BSCANE2}]]} {error "No debug scan chain"}
  if {[llength [get_cells -hier -filter {IS_BLACKBOX == 1}]]} {error "Unresolved black boxes"}
  write_debug_probes -force $dest/sg32.ltx
}
if {[llength [get_drc_violations -quiet -filter {SEVERITY == Error}]]} {error "DRC errors"}
write_checkpoint -force $dest/routed.dcp
set fp [open $dest/validated.txt w]
puts $fp "part=$part ila=$debug"
close $fp
# Manual review of timing exceptions, pulse widths, route and warnings is still required.




