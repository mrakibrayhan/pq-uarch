// Simulation stand-ins for the two Intel IPs used by the board top (only for Icarus checks):
// altsyncram (single-port RAM written by the snapshot unit) and the ISSP status probe.
module altsyncram #(parameter operation_mode="SINGLE_PORT", parameter width_a=32, parameter widthad_a=4,
    parameter numwords_a=16, parameter outdata_reg_a="UNREGISTERED", parameter clock_enable_input_a="BYPASS",
    parameter clock_enable_output_a="BYPASS", parameter power_up_uninitialized="FALSE",
    parameter read_during_write_mode_port_a="NEW_DATA_NO_NBE_READ", parameter ram_block_type="M9K",
    parameter intended_device_family="Cyclone IV E", parameter lpm_hint="", parameter lpm_type="altsyncram")
   (input [widthad_a-1:0] address_a, input clock0, input [width_a-1:0] data_a, input wren_a, output [width_a-1:0] q_a);
  reg [width_a-1:0] mem [0:numwords_a-1];
  always @(posedge clock0) if (wren_a) mem[address_a] <= data_a;
  assign q_a = mem[address_a];
endmodule
module cpu_issp_status(output source, input [195:0] probe);
  assign source = 1'b0;
endmodule
