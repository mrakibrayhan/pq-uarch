// PQ-uArch custom-0 execution unit for the RV32IM pipelined core (EX stage, combinational).
// funct3: 0 pq.kmred, 1 pq.kmul, 2 pq.kbar, 3 pq.kct, 4 pq.kgs, 5 pq.dmul, 6 pq.cmul (f7b0: 0 low, 1 high unsigned)
// (7 = pq.keccak is not implemented in this core and is decoded as illegal.)
// Semantics are identical to step1_simulator/sim/rvsim.c.  Author: Md. Rakib Rayhan
module pq_unit(input [2:0] funct3, input f7b0, input [31:0] a, input [31:0] b, output reg [31:0] y);
  wire [31:0] y_km, y_bf, y_dm;
  pq_kmont u_km (.op(funct3[1:0]), .a(a), .b(b), .y(y_km));
  pq_kbfly u_bf (.gs(funct3 == 3'd4), .a(a), .b(b), .y(y_bf));
  pq_dmont u_dm (.a(a), .b(b), .y(y_dm));
  wire [63:0] pu = {32'd0, a} * {32'd0, b};
  always @* begin
    case (funct3)
      3'd0, 3'd1, 3'd2: y = y_km;
      3'd3, 3'd4:       y = y_bf;
      3'd5:             y = y_dm;
      default:          y = f7b0 ? pu[63:32] : pu[31:0];
    endcase
  end
endmodule
