# core_rtl_pq: the author's RV32IM pipelined core with the PQ-uArch custom-0 instructions

Copy of `../core_rtl` (unchanged files listed in `SOURCE_COMMIT.txt`) with these changes only:

| File | Change |
|---|---|
| `control_pipe_riscv.v` | parameter `ENABLE_PQ`; opcode 0x0B (custom-0) funct3 0–6 decoded as R-type with register write, output `pq_op`; funct3 7 (`pq.keccak`) stays illegal |
| `pipe_regs_riscv.v` | ID/EX register carries `pq` (control, cleared by bubbles) and `instr[25]` (`f7b0`) |
| `cpu_top_pipe_riscv.v` | parameter `ENABLE_PQ`; `pq_unit` in EX; EX result mux `pq ? pq_result : (md ? md_result : alu_result)` |
| `pq_unit.v` (new) | combinational unit: `pq.kmred/kmul/kbar` (`pq_kmont.v`), `pq.kct/kgs` (`pq_kbfly.v`), `pq.dmul` (`pq_dmont.v`), `pq.cmul` |

With `ENABLE_PQ = 0` the core is identical in behaviour to the original.
The custom results use the normal forwarding paths, so their result latency is one cycle (as ALU results).
