// Board-level check: 50 MHz clock, no button presses. Waits for 'halted' in the ISSP probe and
// prints the cycle / instruction counters and x10 from the R00 snapshot RAM -- the same values
// read_results.tcl reads over JTAG on the real board.
`timescale 1ns/1ps
module tb_board;
  parameter MUL_FAST = 0;
  reg clk = 0; always #10 clk = ~clk;   // 50 MHz
  wire [7:0] SEG; wire [3:0] DIG, LEDG;
  top_cpu_riscv_auto #(.MUL_FAST(MUL_FAST), .IMEM_AW(11), .DMEM_AW(11)) dut (.clk(clk), .KEY(5'b11111), .SEG(SEG), .DIG(DIG), .LEDG(LEDG));
  wire [195:0] p = dut.probe_status;
  integer n = 0;
  // on the FPGA these registers power up as 0; in simulation they start as X
  initial begin dut.db_rst.btn_out = 1'b0; dut.db_step.btn_out = 1'b0; end
  initial begin
    while (!(p[1] || p[3]) && n < 40000000) begin @(posedge clk); n = n + 1; end
    repeat (400) @(posedge clk);       // let the snapshot finish
    $display("BOARD halted=%0d fault=%0d cycles=%0d instr=%0d a0=%08h", p[1], p[3], p[99:68], p[131:100],
             dut.snap_unit.snap_ram_R00.mem[10]);
    $finish;
  end
endmodule
