# setup_project.tcl <project> <MUL_FAST>
# Switches the copied Quartus project to the automated top (top_cpu_riscv_auto) and sets its parameters.
load_package project
set proj [lindex $argv 0]
set mf   [lindex $argv 1]
project_open $proj -current_revision
set_global_assignment -name TOP_LEVEL_ENTITY top_cpu_riscv_auto
set_global_assignment -name VERILOG_FILE top_cpu_riscv_auto.v
foreach f [glob -nocomplain pq_*.v] { set_global_assignment -name VERILOG_FILE $f }
set_parameter -name MUL_FAST $mf
set_parameter -name IMEM_AW 11
set_parameter -name DMEM_AW 11
export_assignments
project_close
puts "setup done: top_cpu_riscv_auto, MUL_FAST=$mf, IMEM_AW=11, DMEM_AW=11"
