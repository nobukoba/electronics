# Generate local files from a reviewed ILA build. No hardware writes.
# vivado -mode batch -source boot.tcl -tclargs xc7s15ftgb196-2
set part [lindex $argv 0]
if {$part ni {xc7s15ftgb196-2 xc7s6ftgb196-2}} {error "Specify the fitted FPGA part"}
set dir work/ila-$part
if {![file isfile $dir/validated.txt]} {error "Run the ILA implementation checks first"}
open_checkpoint $dir/routed.dcp
if {![string equal -nocase [get_property PART [current_design]] $part]} {error "Wrong device"}
foreach kind {min max} {
    set p [get_timing_paths -delay_type $kind -max_paths 1]
    if {![llength $p] || [get_property SLACK $p]<0} {error "Timing not met"}
}
set_property CONFIG_MODE SPIx1 [current_design]
set_property BITSTREAM.CONFIG.SPI_BUSWIDTH 1 [current_design]
set_property BITSTREAM.CONFIG.CONFIGRATE 3 [current_design]
write_debug_probes -force $dir/sg32.ltx
write_bitstream -force $dir/sg32.bit
write_cfgmem -force -format mcs -size 1 -interface SPIx1 -loadbit "up 0x0 $dir/sg32.bit" -file $dir/sg32.mcs
puts "SPI candidates in this Vivado installation: [get_cfgmem_parts -quiet *mx25v8035f*]"

