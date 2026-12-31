# PP417 Rev Y4G / SMA engineering review

Five double-sided assemblies. Engineering review only. Do not substitute parts, release fabrication or collect payment without separate instructions.

- Use Y4G-SMA-DFM-Gerber.zip, Y4G-SMA-BOM.csv and Y4G-SMA-CPL.csv together. The board is 31.15 × 25.50 mm, nominal 1.6 mm FR-4. The RF reference GND (0 V) is the positive regulated rail relative to VEE (-2.5 V). Do not bridge it to VEE or the battery negative contact.
- J1 is BWSMA-KE-P001, C496550, edge launch, manual soldering. The connector is centred on the left edge with its axis at Y = 13.1 mm from the bottom. Check the centre pin against OUT on bottom copper. Verify diagonal clearance and solder wetting on both faces. The extra plated holes are for an unpopulated alternative LEMO connector. Do not populate both or replace with C496551.
- The connector drawing shows a nominal 1.70 mm slot. Please report the actual minimum slot and available board-edge thickness tolerance including surface finish. Request 1.55 to 1.65 mm finished locally, subject to fit test with the actual connector, zero forced spreading and acceptable solder joints. If unavailable, hold for review. Confirm orientation and assembly charge.
- Verify bottom U5 TLV803SDBZR by pin mapping, not rotation alone. With the PCB viewed from the top and J1 at left, bottom pad 1 is VEE at (14.45, 6.30) mm, pad 2 is EN at (14.45, 8.20), pad 3 VIN at (16.45, 7.25), measured from lower left. Verify pin 1 of U1 through U4 and Q1 and the battery holder polarity in the placement preview.
- L1 is the only inductor. The L2 position is a 27 ohm resistor. C9 and C14 are not fitted. R11 is 270 ohms. C16 is 12 pF C0G, C2 remains 10 pF. Do not panelize across the connector edge without agreeing on the depaneling method.
- Battery and M2 hardware are installed by the user. Check the SLA printed parts and mating connector before final tightening. No thermal inserts are used.

- Leave all 12 bottom probes exposed and free of solder paste, including TP11 VIN and TP12 BASE. Do not bridge the latter to adjacent parts.
