// SG32/1, 125 MHz, 115200 8N1. One request at a time, LF terminator.
module sg32_uart #(parameter integer DIV=1085)(
 input wire clk,rst,rx,input wire [31:0] manual_mask,input wire manual_gap2,
 output wire tx,output wire [31:0] mask,output wire gap2);
 (* ASYNC_REG="TRUE" *) reg [1:0] sync=3;
 always @(posedge clk) sync<={sync[0],rx};
 reg [10:0] rx_timer=0,tx_timer=0;
 reg [3:0] rx_bit=0,tx_left=0;
 reg [7:0] data=0;
 reg [9:0] tx_shift=10'h3ff;
 reg [103:0] linebuf=0;
 reg [3:0] len=0;
 reg [111:0] response=0;
 reg [3:0] count=0;
 reg [31:0] programmed=0;
 reg override_mask=0,override_gap=0,stored_gap=1;
 assign mask=override_mask?programmed:manual_mask;
 assign gap2=override_gap?stored_gap:manual_gap2;
 assign tx=tx_shift[0];
 wire [31:0] value;
 wire [7:0] valid;
 wire [63:0] hex_mask;
 for(genvar j=0;j<8;j=j+1) begin: hex
   wire [7:0] c=linebuf[j*8+:8];
   wire [3:0] m=mask[j*4+:4];
   assign valid[j]=(c>="0"&&c<="9")||(c>="A"&&c<="F")||(c>="a"&&c<="f");
   assign value[j*4+:4]=c[6]?c[3:0]+4'd9:c[3:0];
   assign hex_mask[j*8+:8]=(m<10)?8'd48+m:8'd55+m;
 end
 wire cmd_on=len==11 && linebuf[87:64]=="ON ";
 wire cmd_off=len==12 && linebuf[95:64]=="OFF ";
 wire cmd_only=len==13 && linebuf[103:64]=="ONLY ";
 always @(posedge clk) begin
   if(rst) begin
     rx_bit<=0;tx_left<=0;tx_shift<=10'h3ff;len<=0;count<=0;
     override_gap<=0;override_mask<=0;programmed<=0;
   end else begin
     if(tx_left!=0) begin
       if(tx_timer!=0) tx_timer<=tx_timer-1'b1;
       else begin
         tx_shift<={1'b1,tx_shift[9:1]};tx_timer<=DIV-1;tx_left<=tx_left-1'b1;
       end
     end else if(count!=0) begin
       tx_shift<={1'b1,response[111:104],1'b0};
       response<=response<<8;count<=count-1'b1;tx_left<=10;tx_timer<=DIV-1;
     end
     if(rx_bit==0) begin
       if(!sync[1]) begin rx_timer<=DIV/2;rx_bit<=1;end
     end else if(rx_timer!=0) rx_timer<=rx_timer-1'b1;
     else begin
       rx_timer<=DIV-1;rx_bit<=rx_bit+1'b1;
       if(rx_bit==1) begin if(sync[1]) rx_bit<=0;end
       else if(rx_bit<10) data<={sync[1],data[7:1]};
       else begin
         rx_bit<=0;
         if(!sync[1]) len<=15; // discard broken line until LF
         else if(data!=10) begin
           linebuf<={linebuf[95:0],data};if(len<15)len<=len+1'b1;
         end else begin
           len<=0;
           if(count==0 && tx_left==0) begin
             if(len==3 && linebuf[23:0]=="ID?") begin
               response<={"SG32/1",8'd10,56'b0};count<=7;
             end else if(len==5 && linebuf[39:0]=="MASK?") begin
               response<={"MASK ",hex_mask,8'd10};count<=14;
             end else if(len==4 && linebuf[31:0]=="GAP?") begin
               response<={"GAP ",(gap2?8'd50:8'd49),8'd10,64'b0};count<=6;
             end else if(len==5 && linebuf[39:8]=="GAP " && (linebuf[7:0]=="1"||linebuf[7:0]=="2")) begin
               override_gap<=1;stored_gap<=linebuf[7:0]=="2";
               response<={"OK",8'd10,88'b0};count<=3;
             end else if((&valid) && (cmd_on||cmd_off||cmd_only)) begin
               programmed<=cmd_only?value:(cmd_on?(mask|value):(mask&~value));override_mask<=1;
               response<={"OK",8'd10,88'b0};count<=3;
             end else begin response<={"ERR",8'd10,80'b0};count<=4;end
           end
         end
       end
     end
   end
 end
endmodule
