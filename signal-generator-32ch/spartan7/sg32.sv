`timescale 1ns/1ps
// Straps select initial state. USB commands override each field until reset.
module sg32_top #(parameter [31:0] MASK=32'hffffffff)
 (input wire ref125,arm,gap2,uart_rx,output wire uart_tx,output wire [31:0] out_p,out_n);
 wire ref_i,fb,fb_i,c0,c1,fast,slow,locked;
 IBUF refbuf(.I(ref125),.O(ref_i));
 MMCME2_BASE #(.CLKIN1_PERIOD(8.0),.DIVCLK_DIVIDE(1),.CLKFBOUT_MULT_F(8.0),
   .CLKOUT0_DIVIDE_F(2.0),.CLKOUT1_DIVIDE(8)) mmcm(
   .CLKIN1(ref_i),.CLKFBIN(fb_i),.CLKFBOUT(fb),.CLKOUT0(c0),.CLKOUT1(c1),
   .RST(1'b0),.PWRDWN(1'b0),.LOCKED(locked));
 BUFG ufb(.I(fb),.O(fb_i));
 BUFG uf(.I(c0),.O(fast));
 BUFG us(.I(c1),.O(slow));
 (* ASYNC_REG="TRUE" *) reg [3:0] reset_pipe=15;
 (* ASYNC_REG="TRUE" *) reg [1:0] arm_sync=0,gap_sync=0;
 always @(posedge slow or negedge locked)
   if(!locked) reset_pipe<=15;
   else reset_pipe<={reset_pipe[2:0],1'b0};
 always @(posedge slow) begin
   arm_sync<={arm_sync[0],arm};
   gap_sync<={gap_sync[0],gap2};
 end
 wire [31:0] run_mask;
 wire run_gap2;
 sg32_uart control(slow,reset_pipe[3],uart_rx,arm_sync[1]?MASK:32'b0,gap_sync[1],uart_tx,run_mask,run_gap2);
 pulse32 dut(fast,slow,reset_pipe[3],run_mask,run_gap2,3'd5,out_p,out_n);
endmodule

module pulse32(input wire fast,slow,rst,input wire [31:0] mask,
 input wire gap2,input wire [2:0] offset,output wire [31:0] out_p,out_n);
 reg [3:0] phase=0;
 reg [31:0] active=0;
 reg [127:0] bits=0;
 // Sample all settings together in the blank first word of each frame.
 wire [127:0] pair=128'h3ff | (128'h3ff << (gap2 ? 12 : 11));
 always @(posedge slow) begin
   if(rst) begin phase<=0; active<=0; bits<=0; end
   else begin
     phase<=phase+1'b1;
     if(phase==0) begin
       active<=mask;
       bits<=pair << (8+offset);
     end else bits<=bits>>8;
   end
 end
`ifdef SG32_ILA
 // Capture pre-serializer state at CLKDIV. Bit 0 is sent first.
 wire [45:0] probe = {rst,gap2,phase,active,bits[7:0]};
 sg32_ila capture (.clk(slow),.probe0(probe));
`endif
 for(genvar i=0;i<32;i=i+1) begin: lane
   wire [7:0] d=bits[7:0]&{8{active[i]}};
   wire serial;
   OSERDESE2 #(.DATA_RATE_OQ("DDR"),.DATA_RATE_TQ("SDR"),.DATA_WIDTH(8),
    .TRISTATE_WIDTH(1),.SERDES_MODE("MASTER"),.INIT_OQ(1'b0),.SRVAL_OQ(1'b0))
    tx(.CLK(fast),.CLKDIV(slow),.RST(rst),.OCE(1'b1),.OQ(serial),
       .D1(d[0]),.D2(d[1]),.D3(d[2]),.D4(d[3]),.D5(d[4]),.D6(d[5]),.D7(d[6]),.D8(d[7]),
       .T1(1'b0),.T2(1'b0),.T3(1'b0),.T4(1'b0),.TCE(1'b0),.TBYTEIN(1'b0),
       .SHIFTIN1(1'b0),.SHIFTIN2(1'b0));
   OBUFDS #(.IOSTANDARD("LVDS_25")) driver(.I(serial),.O(out_p[i]),.OB(out_n[i]));
 end
endmodule


