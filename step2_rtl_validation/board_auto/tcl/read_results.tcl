# read_results.tcl <output_file>
# Run with quartus_stp after programming. Waits until the CPU halts, then reads the 196-bit ISSP
# status probe (cycle / instruction counters) and x10 (a0) from the R00 snapshot RAM over JTAG.
catch {package require ::quartus::insystem_source_probe}
catch {package require ::quartus::insystem_memory_edit}
set out [lindex $argv 0]

set hw ""
foreach h [get_hardware_names] { if {[string match "*USB-Blaster*" $h]} { set hw $h; break } }
if {$hw eq ""} { set hw [lindex [get_hardware_names] 0] }
set dev [lindex [get_device_names -hardware_name $hw] 0]
puts "hardware: $hw"
puts "device:   $dev"

# ---- ISSP status probe (196 bits)
set idx -1
foreach inst [get_insystem_source_probe_instance_info -hardware_name $hw -device_name $dev] {
    if {[lindex $inst 2] == 196} { set idx [lindex $inst 0] }
}
if {$idx < 0} { puts "ERROR: 196-bit ISSP status probe not found"; exit 1 }
start_insystem_source_probe -hardware_name $hw -device_name $dev
set probe ""
set waited 0
for {set i 0} {$i < 120} {incr i} {
    set probe [read_probe_data -instance_index $idx -value_in_hex]
    set low [expr 0x[string index $probe end]]
    if {($low & 0xA) != 0} { break }     ;# bit 1 = halted, bit 3 = fault
    after 500
    incr waited 500
}
end_insystem_source_probe
puts "probe: $probe (waited $waited ms)"

# ---- a0 (x10) from the R00 snapshot RAM (registers x0..x15)
after 500
set a0 "NA"
if {[catch {
    begin_memory_edit -hardware_name $hw -device_name $dev
    set mi -1
    foreach m [get_editable_mem_instances -hardware_name $hw -device_name $dev] {
        if {[lindex $m 5] eq "R00"} { set mi [lindex $m 0] }
    }
    if {$mi >= 0} { set a0 [read_content_from_memory -instance_index $mi -start_address 10 -word_count 1 -content_in_hex] }
    end_memory_edit
} err]} { puts "warning: memory read failed: $err"; catch {end_memory_edit} }
puts "a0: $a0"

set f [open $out w]
puts $f "probe=$probe"
puts $f "a0=$a0"
close $f
