open_checkpoint ../../../../../../spartan7/work/ila-xc7s15ftgb196-2/routed.dcp
report_timing_summary -file baseline.rpt
report_pulse_width -file width.rpt
report_property [get_clocks c0] -file c0.rpt
set outputs [get_ports {out_p[*]}]
if {[llength $outputs] != 32} {error "incorrect channel count"}
# Diagnostic endpoint constraint only, no board timing requirement implied
foreach j {0.000 0.100} {
 if {$j > 0} {set_input_jitter [get_clocks ref125] $j}
 set_output_delay -clock [get_clocks c0] -max 0 $outputs
 report_timing -from [get_clocks c0] -to $outputs -max_paths 32 -path_type full_clock_expanded -file pins$j.rpt
}
exit
