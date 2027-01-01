`timescale 1ps/1ps
module tb;
 reg fast=0,slow=0,rst=1;
 initial begin #4000; forever begin fast=1; #1000; fast=0; #1000; end end
 always #4000 slow=~slow;
 reg [31:0] mask=0;
 reg gap2=0;
 reg [2:0] offset=0;
 wire [31:0] p,n;
 pulse32 dut(fast,slow,rst,mask,gap2,offset,p,n);
 integer f,i,j;
 initial begin
   f=$fopen("work/pads.csv","w");
   #163500; rst=0;
   for(i=0;i<90;i=i+1) begin
     case(i%45)
       0:mask=0;
       1:mask=32'h55555555;
       2:mask=32'haaaaaaaa;
       3:mask=32'h80000001;
       4,5,6,7,8,9,10,11:mask=32'hffffffff;
       12:mask=0;
       default:mask=32'b1<<(i%45-13);
     endcase
     offset=i%45-4;
     gap2=i>=45;
     for(j=0;j<128;j=j+1) begin
       #1000;
       $fdisplay(f,"%0t,%08h,%08h",$time,p,n);
     end
   end
   #64000;
   $fclose(f);
   $finish;
 end
endmodule
