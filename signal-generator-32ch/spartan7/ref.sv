`timescale 1ps/1ps
// Test only. Substitute for the missing B_OSERDESE2, 8:1 DDR D1 first.
// Zero clock skew. Absolute device latency is NOT modeled.
module B_OSERDESE2 #(
 parameter DATA_RATE_OQ="DDR",DATA_RATE_TQ="SDR",DATA_WIDTH=8,
 INIT_OQ=0,INIT_TQ=0,SERDES_MODE="MASTER",SRVAL_OQ=0,SRVAL_TQ=0,
 TBYTE_CTL="FALSE",TBYTE_SRC="FALSE",TRISTATE_WIDTH=1)
 (input wire CLK,CLKDIV,D1,D2,D3,D4,D5,D6,D7,D8,OCE,RST,GSR,SHIFTIN1,SHIFTIN2,
 T1,T2,T3,T4,TBYTEIN,TCE,output wire OFB,SHIFTOUT1,SHIFTOUT2,TBYTEOUT,TFB,TQ,
 output reg OQ);
 reg [7:0] parallel;
 reg [2:0] n=0;
 always @(posedge CLKDIV) parallel<={D8,D7,D6,D5,D4,D3,D2,D1};
 always @(posedge CLK or negedge CLK) begin
   if(GSR||RST) begin n<=0; OQ<=0; end
   else if(OCE) begin OQ<=(n==0)?D1:parallel[n]; n<=n+1'b1; end
 end
endmodule

