// 125 MHz clock, 115200 baud nominal, one request at a time.
`timescale 1ns/1ps
module tb_uart;
 reg clk=0,rst=1,rx=1;
 reg fast=0;
 wire [31:0] p,n;
 wire tx,gap2;
 wire [31:0] mask;
 always #4 clk=~clk;
 sg32_uart dut(clk,rst,rx,32'd0,1'b0,tx,mask,gap2);
 reg capture_reset=0,testing=0;
 pulse32 gen32(fast,clk&&testing,rst|capture_reset,mask,gap2,3'd5,p,n);
 task automatic capture(input [31:0] selected,input integer gap);
   integer i;
   reg [31:0] want_bits;
   begin
     // Restart test serializer only, then synchronise sampling to a new frame.
     @(negedge clk);testing=1;capture_reset=1;#4;fast=1;#1;fast=0;#11;capture_reset=0;
     #4;
     for(i=-8;i<128;i=i+1) begin
       fast=~fast; #0.5;
       want_bits=((i>=13 && i<23)||(i>=23+gap && i<33+gap))?selected:0;
       if(i>=0 && (p!==want_bits || n!==~want_bits))$fatal(1,"sample %d got %h expected %h",i,p,want_bits);
       #0.5;
     end
     testing=0;
   end
 endtask
 task automatic command(input string request,input string expected);
   integer i,j;
   reg [7:0] c;
   begin
    for(i=0;i<=request.len();i=i+1) begin
      c=i==request.len()?10:request[i];
      rx=0;#8681;
      for(j=0;j<8;j=j+1)begin rx=c[j];#8681;end
      rx=1;#8681;
    end
   end
 endtask
 task automatic check(input string request,input string expected);
   integer i,j;
   reg [7:0] c,want;
   begin
    fork
      command(request,expected);
      begin
        for(i=0;i<=expected.len();i=i+1)begin
          @(negedge tx);#13021;
          for(j=0;j<8;j=j+1)begin c[j]=tx;#8681;end
          want=i==expected.len()?10:expected[i];
          if(c!==want || !tx)$fatal(1,"%s byte %d got %h expected %h",request,i,c,want);
        end
      end
    join
    #17000;
   end
 endtask
 initial begin #45000000;$fatal(1,"timeout");end
 initial begin
  #100;rst=0;#200;
  check("ID?","SG32/1");check("MASK?","MASK 00000000");
  check("ON 80000001","OK");check("ON 00aBCd00","OK");check("MASK?","MASK 80ABCD01");
  check("OFF 80000000","OK");check("MASK?","MASK 00ABCD01");
  check("ONLY 55555555","OK");check("GAP 2","OK");check("GAP?","GAP 2");
  capture(32'h55555555,2);
  check("GAP 3","ERR");check("GAP?","GAP 2");
  check("ON ffffgfff","ERR");check("OFF FFFFF","ERR");check("xxxONLY 00000000","ERR");
  check("MASK?","MASK 55555555");check("GAP 1","OK");check("GAP?","GAP 1");
  check("ONLY FFFFFFFF","OK");check("MASK?","MASK FFFFFFFF");
  capture(32'hffffffff,1);
  rst=1;#100;rst=0;#100;check("MASK?","MASK 00000000");
  $display("PASS: UART 115200 8N1, 21 transactions");$finish;
 end
endmodule


