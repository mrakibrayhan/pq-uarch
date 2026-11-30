# area_unit.tcl <top> <family> <device> <tag> <file1> [file2 ...] [PARAM=VALUE ...]
# Synthesises and fits one block on its own (all I/O as virtual pins except clk) and runs timing analysis.
load_package flow
set top [lindex $argv 0]; set fam [lindex $argv 1]; set dev [lindex $argv 2]; set tag [lindex $argv 3]
set files [lrange $argv 4 end]
set p "area_${top}_${tag}"
project_new $p -overwrite
set_global_assignment -name FAMILY $fam
set_global_assignment -name DEVICE $dev
set_global_assignment -name TOP_LEVEL_ENTITY $top
foreach f $files {
    if {[string match "*=*" $f]} { set kv [split $f "="]; set_parameter -name [lindex $kv 0] [lindex $kv 1]; continue }
    if {[string match "*.sv" $f]} { set_global_assignment -name SYSTEMVERILOG_FILE $f } else { set_global_assignment -name VERILOG_FILE $f }
}
set_instance_assignment -name VIRTUAL_PIN ON -to *
set_instance_assignment -name VIRTUAL_PIN OFF -to clk
set fh [open "$p.sdc" w]; puts $fh "create_clock -name clk -period 20.000 \[get_ports clk\]"; close $fh
set_global_assignment -name SDC_FILE "$p.sdc"
export_assignments
execute_module -tool map
execute_module -tool fit
catch { execute_module -tool sta }
project_close
