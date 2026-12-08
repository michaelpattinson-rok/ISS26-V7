# V7 assembly and electrical interfaces

View from above the can windows, with MicroLab at the top. Host X increases down the page, Y increases to the right, and the motherboard top is Z = 0 mm. All manufacturing and inspection coordinates use this frame. Inspect the reverse face with left and right mirrored.

```text
                    MicroLab / keyed nose
                     1 PP     2 Spectrum
                     3 neat   4 open
                         distal end
```

| Station | Center X, Y mm | Sample | Upper host GPIO / contact | Lower host GPIO / contact |
| --- | --- | --- | --- | --- |
| 1 | 70, −8.8 | PP, 8.3785 mm | GP2 / 4 | GP6 / 8 |
| 2 | 70, +8.8 | Spectrum HDPE, 6.8551 mm | GP3 / 3 | GP7 / 7 |
| 3 | 92, −8.8 | Neat HDPE, 7.9375 mm | GP4 / 6 | GP8 / 10 |
| 4 | 92, +8.8 | Empty matching seat | GP5 / 5 | GP9 / 9 |

Both photosensitive faces point toward +Z. On the upper PCB the FDS100 can is above its top face and the leads exit downward. On the supplier's lead-side view, with the tab at 4:30, anode 1 is at 6, metal case 2 at 9, and cathode 3 at 12 o'clock. On the V7 top view of stations 1 and 2 the A/CASE/K hole offsets from center are (−2.55,0), (0,−2.55), (+2.55,0) mm and the tab points toward (−X,+Y). Rotate this whole pattern 180° at stations 3 and 4. The larger FDS1010's red lead is anode. Verify the tab, case continuity and diode polarity on the 1:1 gauge before trimming. Package drawings

The factory mounts the SMT parts on the back of each board. Hand solder the detectors, keyed host connector and short wire loom. The MicroLab plug straddles the nose and its tails land on both faces. Both wire rows are accessible from the top. Above each 15.50 mm chamfered specimen, repeat the three detector lands and required traces at all stations. Keep silkscreen, unrelated copper and components out of these fields and the shell sealing land. The package base and upper PCB stay in the science material stack.

Socket 17 is the key with its mating male contact omitted, 18 is ground, and 19 through 22 are reserved. GP2 through GP9 retain upper 1 through 4 then lower 1 through 4 mask order. Upper charge amplification and discrimination stay on the daughterboard. Only pulse, digital housekeeping, power and return cross the edge loom. [Machine readable station map](Station%20map.json) · One page signal diagram

The three black PETG pieces are the independently screwed detector and coupon holder, the cross carrier with printed bosses, and the removable shell with the integral baffled mesh pocket. The packet envelope is provisionally 40 × 30 × 5 mm. Seal the packet opening from below before fitting the shell. Fit and optical checks use intact detectors and dummy coupons first.

## Station 1 walkthrough

Keep the MicroLab nose at the top of either sheet. S1 is the PP station, centered at host (70.00, −8.80) mm. It is upper left on F and upper right on B. The diode references repeat on the two boards. Use the board name as well as the pad number. [Motherboard assembly sheet](../Cool%20Images/Motherboard%20assembly.pdf) · [Daughterboard assembly sheet](../Cool%20Images/Daughterboard%20assembly.pdf)

| Follow one pulse | Upper U1, starting on the daughterboard | Lower L1, starting on the motherboard |
| --- | --- | --- |
| Physical landing | FDS100 above F. D101.1 anode, D101.2 case to GND, D101.3 biased cathode. Can tab points toward the nose and right on F. | FDS1010 above F. Red lead to D101.1 anode, other lead to D101.2 biased cathode. |
| Local analog circuit | D101.1 goes to charge amplifier U501.2. U501.1 drives the shaping network. U502.1 drives comparator U503.3. U503.1 is U1_RAW. | D101.1 goes to U501.2 on this board. U501.1 drives the shaping network. U502.1 drives U503.3. U503.1 is L1_RAW. |
| Digital connection | U1_RAW crosses J601.2 to J601.2. On the motherboard U903.2 feeds output 18 when enabled. The signal crosses RN901 pins 1 to 8 (33 Ω) and reaches J701.4 on F, **GP2**. | L1_RAW stays on the motherboard. U903.6 feeds output 14 when enabled. The signal crosses RN903 pins 1 to 8 (33 Ω) and reaches J701.8 on F, **GP6**. |
| First scope point | Before seating the daughterboard, probe B TP102.1. The daughterboard sheet labels the exposed shaper pad T and its local ground G in the station 1 detail. | Outside the host, support the motherboard on a cradle. Probe B TP102.1. Use the T and G positions on the motherboard sheet for the shaper tip and its local return. |

Use a high impedance tip and a short return. For a calibrated charge test, sense the pulse at the source side of the injection capacitor. Keep voltage probes off the anode. Follow the arm sequence before expecting pulses at the host contacts. Page 1 of each schematic shows its S1 analog circuit. Motherboard pages 4 and 5 show the complete digital path and original contact numbering. [Daughterboard circuit](../Cool%20Images/Daughterboard%20schematic.pdf) · [Discriminator to host, page 4](../Cool%20Images/Motherboard%20schematic.pdf#page=4) · [Contact faces, page 5](../Cool%20Images/Motherboard%20schematic.pdf#page=5) · [Bench hookup](Bench%20hookup.md) · [Assembly order](#fasteners-and-installation) · [Host readiness](#timing-at-the-host)

## Fasteners and installation

| Joint | Head or hole centers in host X, Y mm | Installation |
| --- | --- | --- |
| Lower frame to motherboard | (53.50, ±16.50), (108.50, ±16.50) | Four M1.2 × 5 from below through Ø1.35 clearance bores into printed pilots. Nominal engagement 3.40 mm. |
| Cross carrier to motherboard | (57.80, −11.20), (107.00, 0), (84.40, ±17.70) | Four M1.2 × 5 from above, through low PETG tabs with nuts below. Swing the wired daughterboard toward the connector for driver access. |
| Daughterboard to carrier | (61.80, 0), (100.20, 0), (81.00, ±15.00) | Four M1.2 × 5 from above into the printed arm bosses. Keep a 5 mm diameter driver envelope. Nominal engagement 4.00 mm. |
| Shell to independent lower frame | (19.10, ±14.00), (112.75, ±14.00), all at Z 7.30 | Four M2.5 × 6 enter through the two end walls, angled 15° downward toward the center. Nominal engagement 3.70 mm in blind PETG receivers. Remove these screws with the cassette out of the host. |

Check B before tightening the carrier. The lower mounting seats clear all routed via lands and bores in the nominal screen. At carrier nut 3 the nearest via bore has 4.408 mm to the full rotation envelope. The upper masked via at (81.4106, +12.9658) mm falls under the printed boss centered at (81.00, +15.00) mm. All sixteen seats clear exposed copper and paste. Artwork · Mechanical fit

Use the detached lower frame to load each FDS1010. Open the keeper, lower the ceramic and slide it 0.80 mm to capture its edges. Seat the prepared leads in the motherboard, screw the frame down and solder the lower detectors. Lock the coupons in their assigned seats. Use the 0.65 mm shim beneath each FDS100 metal header while soldering it on top of the daughterboard. Solder the edge wires, fold the board toward the connector, fasten the carrier, return the board to its seats and secure it. Load the packet, close its stepped tape seat, then lower and screw on the shell. Two integral fingers at each station stop the metal flange on downward travel after 0.148 mm. The upper stop allows 0.15 mm of upward travel and the round guide has 0.27 mm of radial clearance. Its slotted directions require checking up to 0.30 mm. Check the metal rim and glass clearance with the actual cans and all four printed rim lands with an impression test. [Mechanical service and section drawings](../Mechanical/Cassette%20assembly.pdf) · Board wiring and locations

## Board stack and wire row

The daughterboard spans X 47.80 to 106.00 mm and Y −18.80 to +18.80 mm. The 6.00 mm extension toward MicroLab gives a 58.20 × 37.60 mm board. J601 is 7.40 mm from the new edge. Both issued routes preserve the station centers, mounting bores, board heights, host contacts and circuit values. The current assembly sheets label the upward detector face Top and the downward factory face Bottom and show the source board fingerprint. Native pin and rule checks

Seated, the added strip clears the shell by 0.990 mm, the packet by 1.20 mm and the tape by 1.050 mm. The mechanical service check bounds the bare strip clearance at 1.240 mm through the lift and swing. The populated model and six jacket shapes were checked separately. The native board checks cover both faces of all four sample fields. Registered extension fit · Native artwork checks

Solder the twelve upper wires with the daughterboard unfastened and the iron held normal to B. The smallest modeled tip to body clearance is 0.570 mm at J601.1 beside U501. Tilting the iron 30° toward +X (away from MicroLab) hits U501 at pins 1, 2 and 3 and U502 at pins 11 and 12. The populated board clears the 90° service swing with at least 0.135 mm to a component body in the model. Check the real iron, wire loop and populated swing before fitting the shell. Populated service check

| From motherboard toward lid | Host Z mm |
| --- | ---: |
| Motherboard back / top | −1.60 / 0.00 |
| Lower active estimate / package face | 1.90 / 2.00 |
| Coupon midplane | 6.65 |
| Daughterboard back / top | 12.35 / 13.35 |
| FDS100 can base / active estimate / window | 14.00 / 16.00 / 17.50 |

The active separation is a 14.10 mm calculation input. The sensor packages and a common 1.00 mm daughterboard now lie along the coupon paths. The thickest PP coupon ends at Z 10.83925, leaving 1.51075 mm to bare laminate before any tail or part below it. The CAD section and coupon thicknesses control the assembly. Registered dimensions, screws and pocket

Match like pad numbers. Both rows run along X = 55.20 mm, from Y −8.25 to +8.25 at 1.50 mm pitch. On the motherboard twelve identical 2.00 × 1.20 mm rounded solder lands are on F only. Find pad 1 beside the printed G1. The daughterboard has Ø0.70 mm finished through holes with 1.20 mm lands. Its square pad marks position 1. Looking down on F with the nose up, both rows start on the left.

| Pad | Net | Pad | Net |
| ---: | --- | ---: | --- |
| 1 | Ground | 7 | Ground |
| 2 | Upper pulse 1 | 8 | Daughterboard regulated 3.3 V |
| 3 | Upper pulse 2 | 9 | Filtered bias supply feed |
| 4 | Ground | 10 | Upper rails ready, high good |
| 5 | Upper pulse 3 | 11 | SDA |
| 6 | Upper pulse 4 | 12 | SCL |

Start with 32 mm blanks of ordinary stranded maker wire and measure the jacket and tinned bundle. The modeled path is 26.35 mm between terminals with 23.41 mm of jacket. With the comb released, lift the upper board 1.30 mm and swing it 90° toward the connector, allowing 3.35 mm of connectorward travel. The geometric trial used a 0.82 mm jacket and a 2.00 mm minimum bend radius. Verify all twelve wires with the real insulation before trimming. Wire service trial

The three returns keep pulse and supply return paths beside their source conductors. The can bias, midpoint, summing nodes, and landing injection all receive their final filtering or references locally. GP12 acknowledges and arms after a recorded fault; GP13 reports combined latched readiness. Near, far and upper temperatures use 0x48, 0x49 and 0x4A. [Wire and supply specification](Harness.md)

## Timing at the host

The bench capture profile samples the common eight bit mask at 1 MHz from a 50 MHz clock. PIO takes two instructions per sample with divider 25. Use an inclusive ±50 tick prompt window and a 10,000 tick delayed control. Independent random edges see a 101 µs window. In the native nominal model a pulse just above the analog cut lasts roughly 1.3 to 1.5 µs. Set the accepted charge plateau from the real high and low widths, sampling phase tests and write load. The saved settings include the actual rate, windows, valid ticks and configuration identity. [Acquisition checks](../Firmware/Acquisition.md)

GP12 powers up high. With both rails ready, pulse GP12 low and then high to clock the acknowledge flip-flop. Confirm GP13 and allow settling. Hold GP12 **low** to expose the eight inputs while capture is still marked invalid. Verify a fresh quiet interval at the unmasked pins before counting. Keep GP12 low throughout acquisition. The octal buffer's other enable comes from the complemented latch output. A rail dropout clears the latch and the host records lost exposure through rearm. Confirm these levels and output defaults at the actual connector. [Output buffer](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf) · [Fault latch](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf)
