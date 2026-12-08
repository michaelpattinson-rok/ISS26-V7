# Compact V7 wire contract

4 December 2026. Four upper discriminator outputs cross the seam as digital logic. Both detector biases and the daughterboard 3.3 V rail originate on the motherboard. The upper discriminator pulse form and motherboard host gating are qualified separately. Sum nodes, calibration and signal references stay local.

| Pad | Y at 1.50 mm pitch | Wire net |
| ---: | ---: | --- |
| 1 | −8.25 mm | GND. Square PTH land on the daughterboard. On the motherboard, use the rounded land beside G1 on the top legend. |
| 2 | −6.75 mm | U1_RAW, active high 3.3 V |
| 3 | −5.25 mm | U2_RAW, active high 3.3 V |
| 4 | −3.75 mm | GND |
| 5 | −2.25 mm | U3_RAW, active high 3.3 V |
| 6 | −0.75 mm | U4_RAW, active high 3.3 V |
| 7 | +0.75 mm | GND, adjacent to rail feed |
| 8 | +2.25 mm | DB_3V3, regulated and protected |
| 9 | +3.75 mm | BIAS_8V94, regulated 8.94 V nominal before local cathode filters |
| 10 | +5.25 mm | UPPER_READY, high good, motherboard pull low |
| 11 | +6.75 mm | DB_SDA, open drain |
| 12 | +8.25 mm | DB_SCL, open drain |

Both rows are at X 55.20 mm and run from −Y to +Y as viewed from +Z. Wire pad n to pad n through a straight parallel loom. The daughterboard extends to X 47.80 mm, giving 7.40 mm from the row center to the connector end. The daughterboard has twelve Ø0.70 mm finished holes. Its pad 1 is 1.20 mm square and pads 2 through 12 are Ø1.20 mm circles. All twelve motherboard terminations are identical 2.00 × 1.20 mm rounded rectangles on F.Cu, with their long axis along X and no paste. Factory SMT is entirely B.Cu on both. Keep a common die and lead datum and keep the loom off the detector footprints. Size finished wire bend and trim around the actual closure and supported solder approach.

Place both regulators and main rail protection on the motherboard. Each daughter cathode has its own quiet local RC filter. Generate the signal reference on the daughterboard. Use local daughterboard high-good rail supervision that depends on both delivered rails. The motherboard pulls UPPER_READY low if the line opens or the daughterboard loses power. Verify ground-loss behavior with the actual loom, including possible return paths through other conductors. The host-side sticky fault latch holds valid exposure off until GP12 acknowledgement. GP13 reports combined readiness. GP2 through GP9 retain U1 through U4 then L1 through L4 at host contacts 4, 3, 6, 5, 8, 7, 10, 9. Contact 17 remains physically absent. I²C is 100 kHz, with asymmetric-power isolation and one local code each at 0x48, 0x49 and 0x4A. Exact wire construction, delivered rail timing and fault clamps remain to be verified on the bench.

## Keyed MicroLab edge

The hand-solder straddle connector uses the original numbering. From +Z, numbers increase from +Y toward −Y across the edge. Odd pads are on B.Cu and even pads on F.Cu. The registered key lands at the center of the row. The mating contacts, card thickness and relief must clear the physical provider gauge.

| B.Cu contact | Signal | F.Cu contact | Signal |
| ---: | --- | ---: | --- |
| 1 | GP1 service | 2 | GP0 service |
| 3 | GP3, U2 | 4 | GP2, U1 |
| 5 | GP5, U4 | 6 | GP4, U3 |
| 7 | GP7, L2 | 8 | GP6, L1 |
| 9 | GP9, L4 | 10 | GP8, L3 |
| 11 | Host SCL | 12 | Host SDA |
| 13 | GP13, latched ready | 14 | GP12, acknowledge and arm |
| 15 | GP15 service | 16 | GP14 service |
| 17 | Key, absent | 18 | Ground |
| 19 | NC | 20 | NC |
| 21 | NC | 22 | NC |
| 23 | GP26 service | 24 | GP27 service |
| 25 | GP28 service | 26 | GP29 service |
| 27 | Host 3.3 V, fitted source link | 28 | Host 3.3 V, open link |
| 29 | Ground | 30 | Host 3.3 V, open link |
| 31 | Ground | 32 | High rail, fitted source link |
| 33 | High rail, open link | 34 | High rail, open link |

Start with 32 mm blanks of the owned stranded maker wire. The CAD service path uses a 0.82 mm jacket and a 2.00 mm bend radius. Confirm the wire construction, jacket size, tinned diameter, loaded swing and abrasion at the real comb before specifying substitutions or trimming. Loom service allowances
