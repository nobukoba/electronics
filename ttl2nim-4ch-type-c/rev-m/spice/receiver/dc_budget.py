"""DC budget only. No converter switching or thermal CFD. Currents in A."""
import csv,itertools
def calc(v,n,iq,ic,drop):
 # Model 2.5 ohm pump resistance plus R8. Pump input current ~ load, plus 1 mA allowance.
 usb=v
 for _ in range(15):
  comp=usb
  for _ in range(8):
   drive=max(0,(comp-drop)/1500)
   cmp=4*ic+comp/30000+n*drive
   comp=usb-cmp
  output=drive*510*50/97
  sink=4*iq+n*(drive+output/50)
  amps=4*iq
  current=cmp+amps+sink+.001
  usb=v-.5*current
 neg=usb-3.5*sink
 return [v,n,iq,ic,drop,usb,comp,usb-amps,-neg,-output if n else 0,sink*1000,1000*current,v*current,v*current-n*output**2/50,1000*max((current/2)**2,sink**2,amps**2,cmp**2)]
with open('dc_budget.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('VBUS_V active IQ_A ICC_A drive_drop_V VUSB VCMP VAMP VNEG loaded_NIM_V pump_mA input_mA W_in W_module max_series_R_mW'.split())
 for v,n,(iq,ic),drop in itertools.product((4.75,5.,5.25),range(5),[(.014,.0049),(.0156,.007)],(.2,0)):
  w.writerow([round(x,6) for x in calc(v,n,iq,ic,drop)])
