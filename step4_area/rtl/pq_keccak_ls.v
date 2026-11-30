// Lane-serial Keccak-f[1600] unit for pq.keccak (compact variant), version 2: synchronous-read RAMs.
// The state (A) and the rho/pi buffer (B) are each kept in two 25 x 32-bit simple dual-port RAMs
// (low and high lane halves) with a registered read port, so FPGA tools map them to block RAM
// (M9K / M10K) and ASIC flows to SRAM macros. One 64-bit lane is read per cycle.
// Per round: 26 cycles theta column parity, 26 cycles theta+rho+pi (A -> B),
// 5 rows x (6 cycles read + 5 cycles chi/iota write) = 55 cycles (B -> A); 107 cycles per round,
// 24 rounds = 2568 cycles, plus 50 + 50 cycles state transfer on the 32-bit port.
// Only C (5 lanes) and one row (5 lanes) are flip-flops.  Author: Md. Rakib Rayhan
module pq_kls_ram (input clk, input we, input [4:0] wa, input [31:0] wd, input [4:0] ra, output reg [31:0] rq);
  reg [31:0] mem [0:24];
  always @(posedge clk) begin
    if (we) mem[wa] <= wd;
    rq <= mem[ra];
  end
endmodule

module pq_keccak_ls(input clk, input rst,
                    input ld, input [5:0] widx, input [31:0] wdata,   // 32-bit state port
                    input start, output busy, output [31:0] rdata);   // rdata: word widx, one cycle after widx
  reg [63:0] C0, C1, C2, C3, C4, R0, R1, R2, R3, R4;
  reg [1:0]  ph;           // 0: column parity, 1: theta+rho+pi, 2: read row of B, 3: chi+iota write row to A
  reg [4:0]  cnt, rnd;
  reg [2:0]  y;
  reg        run;

  function [5:0] rho(input [4:0] n);
    case (n)
      0: rho=0;  1: rho=1;  2: rho=62; 3: rho=28; 4: rho=27; 5: rho=36; 6: rho=44; 7: rho=6;  8: rho=55; 9: rho=20;
      10: rho=3; 11: rho=10; 12: rho=43; 13: rho=25; 14: rho=39; 15: rho=41; 16: rho=45; 17: rho=15; 18: rho=21; 19: rho=8;
      20: rho=18; 21: rho=2; 22: rho=61; 23: rho=56; default: rho=14;
    endcase
  endfunction
  function [63:0] rc(input [4:0] n);
    case (n)
      0: rc=64'h0000000000000001; 1: rc=64'h0000000000008082; 2: rc=64'h800000000000808a; 3: rc=64'h8000000080008000;
      4: rc=64'h000000000000808b; 5: rc=64'h0000000080000001; 6: rc=64'h8000000080008081; 7: rc=64'h8000000000008009;
      8: rc=64'h000000000000008a; 9: rc=64'h0000000000000088; 10: rc=64'h0000000080008009; 11: rc=64'h000000008000000a;
      12: rc=64'h000000008000808b; 13: rc=64'h800000000000008b; 14: rc=64'h8000000000008089; 15: rc=64'h8000000000008003;
      16: rc=64'h8000000000008002; 17: rc=64'h8000000000000080; 18: rc=64'h000000000000800a; 19: rc=64'h800000008000000a;
      20: rc=64'h8000000080008081; 21: rc=64'h8000000000008080; 22: rc=64'h0000000080000001; default: rc=64'h8000000080008008;
    endcase
  endfunction

  // ---- RAM ports
  reg  [4:0]  a_ra, b_ra, a_wa, b_wa;
  reg         a_we_lo, a_we_hi, b_we;
  reg  [63:0] a_wd, b_wd;
  wire [31:0] a_ql, a_qh, b_ql, b_qh;
  pq_kls_ram A_lo (.clk(clk), .we(a_we_lo), .wa(a_wa), .wd(a_wd[31:0]),  .ra(a_ra), .rq(a_ql));
  pq_kls_ram A_hi (.clk(clk), .we(a_we_hi), .wa(a_wa), .wd(a_wd[63:32]), .ra(a_ra), .rq(a_qh));
  pq_kls_ram B_lo (.clk(clk), .we(b_we),    .wa(b_wa), .wd(b_wd[31:0]),  .ra(b_ra), .rq(b_ql));
  pq_kls_ram B_hi (.clk(clk), .we(b_we),    .wa(b_wa), .wd(b_wd[63:32]), .ra(b_ra), .rq(b_qh));
  wire [63:0] aq = {a_qh, a_ql}, bq = {b_qh, b_ql};

  // ---- lane j = cnt - 1 whose data arrives this cycle (phases 0 and 1)
  wire [4:0] j  = cnt - 5'd1;
  wire [2:0] jx = j % 5, jy = j / 5;
  reg  [63:0] Cm1, Cp1;
  always @* begin
    case (jx) 0: begin Cm1 = C4; Cp1 = C1; end 1: begin Cm1 = C0; Cp1 = C2; end
              2: begin Cm1 = C1; Cp1 = C3; end 3: begin Cm1 = C2; Cp1 = C4; end
              default: begin Cm1 = C3; Cp1 = C0; end endcase
  end
  wire [63:0] D   = Cm1 ^ {Cp1[62:0], Cp1[63]};
  wire [63:0] t   = aq ^ D;
  wire [5:0]  r   = rho(j);
  wire [63:0] rot = (t << r) | (t >> (7'd64 - {1'b0, r}));
  wire [4:0]  bidx = jy + 5 * ((2 * jx + 3 * jy) % 5);
  // ---- chi on the buffered row, lane k = cnt (phase 3)
  reg  [63:0] cr, cr1, cr2;
  always @* begin
    case (cnt[2:0]) 0: begin cr = R0; cr1 = R1; cr2 = R2; end 1: begin cr = R1; cr1 = R2; cr2 = R3; end
                    2: begin cr = R2; cr1 = R3; cr2 = R4; end 3: begin cr = R3; cr1 = R4; cr2 = R0; end
                    default: begin cr = R4; cr1 = R0; cr2 = R1; end endcase
  end
  wire [63:0] chi = cr ^ (~cr1 & cr2) ^ ((y == 0 && cnt == 0) ? rc(rnd) : 64'd0);

  // ---- RAM port control (combinational)
  always @* begin
    a_ra = widx[5:1]; b_ra = 5'd0; a_wa = widx[5:1]; b_wa = bidx;
    a_we_lo = 1'b0; a_we_hi = 1'b0; b_we = 1'b0; a_wd = {wdata, wdata}; b_wd = rot;
    if (run) begin
      case (ph)
        2'd0, 2'd1: a_ra = (cnt < 25) ? cnt : 5'd0;
        2'd2:       b_ra = 5 * y + cnt[2:0];
        default: ;
      endcase
      if (ph == 2'd1 && cnt != 0) b_we = 1'b1;
      if (ph == 2'd3) begin a_wa = 5 * y + cnt[2:0]; a_wd = chi; a_we_lo = 1'b1; a_we_hi = 1'b1; end
    end else if (ld) begin
      a_we_lo = ~widx[0]; a_we_hi = widx[0];
    end
  end

  // ---- sequencer
  always @(posedge clk) begin
    if (rst) run <= 1'b0;
    else if (start) begin
      run <= 1'b1; ph <= 2'd0; cnt <= 5'd0; rnd <= 5'd0; y <= 3'd0;
      C0 <= 0; C1 <= 0; C2 <= 0; C3 <= 0; C4 <= 0;
    end else if (run) begin
      case (ph)
        2'd0: begin   // column parity: read lane cnt, accumulate lane cnt-1
          if (cnt != 0) case (jx) 0: C0 <= C0 ^ aq; 1: C1 <= C1 ^ aq; 2: C2 <= C2 ^ aq; 3: C3 <= C3 ^ aq; default: C4 <= C4 ^ aq; endcase
          if (cnt == 25) begin cnt <= 0; ph <= 2'd1; end else cnt <= cnt + 5'd1;
        end
        2'd1: begin   // theta + rho + pi: read lane cnt, write rotated lane cnt-1 to B
          if (cnt == 25) begin cnt <= 0; y <= 0; ph <= 2'd2; end else cnt <= cnt + 5'd1;
        end
        2'd2: begin   // read row y of B: issue lane cnt, capture lane cnt-1
          if (cnt != 0) case (cnt - 5'd1) 0: R0 <= bq; 1: R1 <= bq; 2: R2 <= bq; 3: R3 <= bq; default: R4 <= bq; endcase
          if (cnt == 5) begin cnt <= 0; ph <= 2'd3; end else cnt <= cnt + 5'd1;
        end
        default: begin // chi + iota: write lane cnt of row y to A
          if (cnt == 4) begin
            cnt <= 0;
            if (y == 4) begin
              y <= 0; ph <= 2'd0; C0 <= 0; C1 <= 0; C2 <= 0; C3 <= 0; C4 <= 0;
              if (rnd == 23) run <= 1'b0; else rnd <= rnd + 5'd1;
            end else begin y <= y + 3'd1; ph <= 2'd2; end
          end else cnt <= cnt + 5'd1;
        end
      endcase
    end
  end
  reg sel_hi;
  always @(posedge clk) sel_hi <= widx[0];
  assign busy  = run;
  assign rdata = sel_hi ? a_qh : a_ql;
endmodule
