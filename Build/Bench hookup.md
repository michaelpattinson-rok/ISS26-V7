# Detector bench hookup

**First channel, L1 on the motherboard.** Support the FDS1010 board with its underside exposed. With power removed, open J101 and connect the source to J101.1 with its return on J101.2. Sense the loaded step at C103.1 against J101.2. For sufficient positive charge, TP101.1 falls and the shaper at TP102.1 rises relative to C502.2. The discriminator at TP103.1 rises. Once armed, RN903.8 carries the pulse to **GP6 on host contact 8**.

For the independent L1 injection, remove power, disconnect the fitted CAL driver and close J101. Attach the external series capacitor to the D101.1 fillet at (60.6, −6.3) with a normal approach. Use J101.2 as its local return. For the first tagged exposure remove the station 1 PP sample, disconnect the injector and every probe, restore the normal bridges and close the opaque cassette. Record the common open exposure with an independent track tag. [Width calibration](#time-over-threshold-bench-sweep) · [Qualification sequence](Qualification.md#charge-and-timing)

U1 through U4 are FDS100s on the daughterboard. L1 through L4 are FDS1010s on the motherboard. Station 1 is PP, 2 Spectrum HDPE, 3 neat HDPE and 4 empty. All coordinates are host **(X, Y) in mm** as seen from above the windows, MicroLab nose at the top, +X away from the nose and +Y right. From the back, mirror the view and retain the station IDs. F is the top, B the factory underside. Use the named board because both boards reuse component references. [Registered station view](Interfaces.md) · Native coordinate transform

## Physical landing for an independent injector

Use the B side solder fillet of the occupied plated hole at D.1 for the removable injector capacitor lead. Only the series capacitor lead contacts the anode. Sense its drive on the source plate and take analog waveforms at the amplifier outputs. The A and K columns carry the channel’s ANODE and CATHODE nets, for example /U1_ANODE and /U1_CATHODE. Every return below is /GND. On an upper channel it is the case lead solder fillet. For a lower channel, use the listed ground land on the same board. K is fed from 8.94 V through 4.7 kΩ and A sits near 1.64 V, giving about 7.3 V nominal reverse bias. Both windows face +Z.

| Channel | Anode A, B fillet | Biased cathode K, B fillet | Local injector return, B |
| --- | --- | --- | --- |
| U1 | D101.1 (67.45, −8.8) | D101.3 (72.55, −8.8) | D101.2 (70, −11.35) |
| U2 | D201.1 (67.45, 8.8) | D201.3 (72.55, 8.8) | D201.2 (70, 6.25) |
| U3 | D301.1 (94.55, −8.8) | D301.3 (89.45, −8.8) | D301.2 (92, −6.25) |
| U4 | D401.1 (94.55, 8.8) | D401.3 (89.45, 8.8) | D401.2 (92, 11.35) |
| L1 | D101.1 (60.6, −6.3) | D101.2 (60.6, −11.3) | J101.2 (56.105, −6.6) |
| L2 | D201.1 (60.6, 11.3) | D201.2 (60.6, 6.3) | C501.2 (58.205, 9.32) |
| L3 | D301.1 (101.4, −11.3) | D301.2 (101.4, −6.3) | J301.2 (105.02, −13.285) |
| L4 | D401.1 (101.4, 6.3) | D401.2 (101.4, 11.3) | C301.2 (102.67, −1.5) |

Both families use 1.30 mm lands and 0.70 mm finished holes. The upper pad order is 1 A, 2 CASE, 3 K. A to CASE is 3.61 mm center to center, A to K is 5.10 mm. The lower red lead is 1 A, with 2 K at 5.00 mm pitch. Verify the intact part’s case continuity and diode polarity with a suitable current limited meter before trimming or fitting. The mounted can covers its top land pattern. [Full scale lead gauge](Detector%20land%20gauge.pdf) · Upper package drawing · Lower package drawing

## Fitted calibration on the open board

Drive J.1 with the selected bridge open. J.2 is /GND. C.1 is the source side of the fitted nominal 1 pF capacitor and shares the channel CAL net with J.1. The table gives the exposed outer end of C.1 for the voltage sense tip. C.2 joins the anode outside the sample field. The eight C.2 to D.1 routes span 13.59 to 41.63 mm of planar copper. U2 has 1.84 mm from J201.1 to C203.1. Measure the loaded drive at C.1 against the listed local return. Any 50 Ω termination belongs on the calibrated source side.

| Channel | Drive J.1, B | Source return J.2, B | Loaded step C.1, B | Sense GND, B |
| --- | --- | --- | --- | --- |
| U1 | J101.1 (51.585, −11.695) | J101.2 (51.585, −10.555) | C103.1 (53.02, −11.125) | J101.2 (51.585, −10.555) |
| U2 | J201.1 (55.685, −14.475) | J201.2 (56.825, −14.475) | C203.1 (56.09, −12.875) | C501.2 (56.64, −11.425) |
| U3 | J301.1 (96.415, 17.495) | J301.2 (97.555, 17.495) | C303.1 (102.385, 12.93) | C504.2 (104.01, 13.075) |
| U4 | J401.1 (91.545, 17.445) | J401.2 (92.685, 17.445) | C403.1 (99.315, 15.28) | J301.2 (97.555, 17.495) |
| L1 | J101.1 (54.965, −6.6) | J101.2 (56.105, −6.6) | C103.1 (53.335, −4.47) | J101.2 (56.105, −6.6) |
| L2 | J201.1 (54.49, 11.755) | J201.2 (54.49, 12.895) | C203.1 (50.22, 10.725) | C502.2 (49.13, 8.6) |
| L3 | J301.1 (103.88, −13.285) | J301.2 (105.02, −13.285) | C303.1 (103.58, −9.485) | J301.2 (105.02, −13.285) |
| L4 | J401.1 (107.43, −11.215) | J401.2 (108.57, −11.215) | C403.1 (107.73, −9.415) | J401.2 (108.57, −11.215) |

## Buffered waveform and raw discriminator

All four entries in each row are on B. The CSA and SHAPE lands connect directly to the closed loop op amp outputs. The primary analog observation is SHAPE relative to the nearby GND contact shown. RAW is the local TLV3202 output before motherboard gating. The net suffixes are CSA, SHAPE and RAW, for example /L3_SHAPE. All TP lands measure 0.65 × 0.65 mm. Use a high impedance probe with a short ground connection. Record its input capacitance in pF. The readback lists separate nearby ground contacts for the optional CSA and RAW observations. All probe contacts and net names

| Channel | CSA falls | SHAPE rises | Shaper GND contact | RAW rises |
| --- | --- | --- | --- | --- |
| U1 | TP101.1 (53.595, −4.325) | TP102.1 (53.725, 5) | C502.2 (59.925, 12.395) | TP103.1 (83.415, −12.6) |
| U2 | TP201.1 (55.065, −9.675) | TP202.1 (54.475, 12.2) | C701.2 (53.67, 15.345) | TP203.1 (82.565, −4.6) |
| U3 | TP301.1 (94.455, 17.375) | TP302.1 (100.925, −7.7) | C505.2 (100.68, −3.55) | TP303.1 (78.585, 12.6) |
| U4 | TP401.1 (100.785, 11.925) | TP402.1 (95.475, −17.5) | C301.2 (101.32, −16.7) | TP403.1 (78.835, 4.6) |
| L1 | TP101.1 (59.205, −0.025) | TP102.1 (46.375, 0.25) | C502.2 (49.13, 8.6) | TP103.1 (81.825, −12.8) |
| L2 | TP201.1 (59.935, 8.525) | TP202.1 (51.725, 6.45) | C502.2 (49.13, 8.6) | TP203.1 (79.175, −4.8) |
| L3 | TP301.1 (102.025, −8.955) | TP302.1 (116.125, −6.45) | C504.2 (113.77, −9.355) | TP303.1 (80.175, 12.8) |
| L4 | TP401.1 (111.375, −11.085) | TP402.1 (115.075, −2.25) | C505.2 (117.88, 3.7) | TP403.1 (82.825, 4.8) |

**Drive polarity.** The reverse biased diode collects holes at A. Conventional photocurrent flows from K to A inside the diode and delivers positive charge into the CSA input. A rising voltage on the source plate of either injector likewise delivers positive charge, approximately Q = Ceff × ΔVdrive while A stays near VMID. The OPA2365 inverts that charge, the AC coupled OPA2320 inverts the CSA excursion, and the TLV3202 compares SHAPE on its + input with VTH on its − input. On each board stations 1 and 2 use U501/U502/U503, and stations 3 and 4 use U504/U505/U506. The three stage outputs are pin 1 for odd stations and pin 7 for even stations. Nominal VTH exceeds VMID by 18.87 mV upper and 15.65 mV lower at 3.3 V. TP501.1 (VMID) and TP502.1 (VTH) are accessible on B. Their XY are in the readback. [Charge amplifier](https://www.ti.com/lit/ds/symlink/opa2365.pdf) · [Shaper](https://www.ti.com/lit/ds/symlink/opa2320.pdf) · [Comparator](https://www.ti.com/lit/ds/symlink/tlv3202.pdf)

## Host observation and digital input

J601 is the matching 1:1 row on both boards. The daughterboard row is plated through. The motherboard wire row is F only. The alternate observation on motherboard B is the exposed pad end after the 33 Ω series resistor. Each J701 entry gives the actual motherboard tail face and pad center. Adjacent odd and even contacts can share an XY on opposite faces. J701.18 F (2.6, 0) is host GND. Position 17 is keyed and absent.

| Channel | Upper loom point on both boards | Motherboard output after 33 Ω, B | J701 tail, face and XY | Host input |
| --- | --- | --- | --- | --- |
| U1 | J601.2 (55.2, −6.75) | RN901.8 (10.6, 16.1) | J701.4 F (2.6, 14) | GP2 |
| U2 | J601.3 (55.2, −5.25) | RN901.7 (9.8, 16.1) | J701.3 B (2.6, 14) | GP3 |
| U3 | J601.5 (55.2, −2.25) | RN901.6 (9, 16.1) | J701.6 F (2.6, 12) | GP4 |
| U4 | J601.6 (55.2, −0.75) | RN901.5 (8.2, 16.1) | J701.5 B (2.6, 12) | GP5 |
| L1 | Local on motherboard | RN903.8 (9.3, 6.9) | J701.8 F (2.6, 10) | GP6 |
| L2 | Local on motherboard | RN903.7 (8.5, 6.9) | J701.7 B (2.6, 10) | GP7 |
| L3 | Local on motherboard | RN903.6 (7.7, 6.9) | J701.10 F (2.6, 8) | GP8 |
| L4 | Local on motherboard | RN903.5 (6.9, 6.9) | J701.9 B (2.6, 8) | GP9 |

U903 passes rising RAW edges without inversion when both active low enables are asserted. Follow the acknowledge and settling sequence, check GP13 high at J701.13 B (2.6, 4) and keep GP12 low at J701.14 F (2.6, 4) during valid capture. A RAW edge can be present while host outputs are disabled. Once seated in MicroLab, use an approved breakout or host records. The tails and board undersides have no assured probe access there. [Arm and readiness sequence](Interfaces.md#timing-at-the-host) · [Host buffer truth table](https://www.ti.com/lit/ds/symlink/sn74lvc541a.pdf)

## Four distinct tests

1. **Fitted CAL.** With power removed, open only the selected bridge for the source and keep the others at their quiet returns. Cover the detectors for powered analog work. With effective capacitance of 1 pF, a source plate step of +40.8 mV delivers about +40.8 fC. The +0.50 mV setting delivers about +0.50 fC. Measure acceptance at both levels. Verify both polarities and time the return edge separately. Undershoot or overload recovery can make a later crossing. Record loaded amplitude, effective capacitance, source and probe settings, and waveforms. Repeat counts and pulse widths after removing the observation probes.
2. **Physical landing.** With power removed, disconnect the CAL driver and restore its bridge to GND. Use an independent, calibrated series capacitor between the external source and the indicated D.1 solder fillet, with a short return from the same table. Support the fixture independently of the diode leads. Sense voltage on the external source plate of that capacitor. Compare acceptance with the fitted injection and quantify added capacitance and pickup. Remove the fixture for quiet and sealed runs.
3. **Digital input only.** Disconnect the detector card. Drive the MicroLab GP2 through GP9 inputs through a provider approved mating fixture at 0 and 3.3 V against contact 18. Use known widths, spacings, simultaneous masks and asynchronous phases through host writes at the 1 MHz trial rate. With the card installed, RAW and the armed GP lines have active drivers and serve as observation points. A host only run measures capture and recording. [Acquisition contract](../Firmware/Acquisition.md)
4. **Independent particle tag.** Restore normal CAL bridges, remove all injector and probe leads and close the cassette. Use a separately triggered, time referenced external tag that selects tracks through the intended active area. During common valid exposure, count eligible tags and their matching V7 edges, retain misses, and estimate accidentals with a time shift. Only this measurement includes collection in the silicon. [Qualification](Qualification.md#charge-and-timing)

## Physical access and check status

Do the upper hookup before seating the wired daughterboard on the carrier. Its B points become internal. Above the thickest coupon the nominal gap to bare upper laminate is 1.51 mm. The lower B points face outward from the cassette and can be reached on an insulating cradle with underside clearance, out of the host. Fit or remove tools and move boards only with power removed. Keep temporary leads out of the shell seam and coupon fields. The 0.24 mm gap between CAL bridge pads and the 0.65 mm pitch of the shaper and comparator packages call for magnification and a restrained fine tip. Use the TP lands for waveform measurements. Check for loading or chatter with the actual probe and return. [Assembly and access](Interfaces.md#fasteners-and-installation)

The native pad nets and copper and mask faces agree with the schematic. A normal 0.15 mm diameter tip over its final 3 mm cleared the registered solids at 89 open board service contacts. Solder fillets, probe bodies, simultaneous probe placement and operator access need physical checks. All 12 upper and eight lower detector joints have a nominal normal iron approach. At upper J601 use a normal approach with the board unfastened. A 30° inclination toward +X hits U501 at pins 1 to 3 and U502 at pins 11 and 12. Pulse polarity, charge, gain, capture margin and tagged efficiency remain bench measurements. Native hookup readback · Mechanical iron approaches

## Time over threshold bench sweep

Measure how long the armed host pulse stays high for a known injected charge. Start with L1, then repeat on L2 through L4 and U1 through U4. Give each diode its own calibration. Primary singles and coincidences continue to use rising edges.

### Expected isolated pulse

The calculation delivers positive charge uniformly over 0.20 µs with both stages linear. It assumes zero offset and zero hysteresis, so RAW asserts and releases at the same modeled level. At 3.300 V that level is 18.87 mV above VMID upper and 15.65 mV lower. Each width is the first uninterrupted interval above the ladder center at the indicated multiple of center charge. Integration used 5 ns steps. Halving the step changed the listed widths by at most 0.003 µs. The actual rising charge, falling level and Q50 come from the individual channel sweep. Native schematic integration · Separate assertion and release · Width and clock phases

| Diode and model temperature | Total input pF / dark nA | Center, fC | RMS noise, fC | Width at 1.01×, µs | At 1.2×, µs | At 2×, µs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FDS100, 25 °C | 63 / 20 | 2.690 | 0.273 | 1.295 | 5.475 | 10.210 |
| FDS100, 55 °C | 102 / 160 | 2.677 | 0.611 | 1.295 | 5.460 | 10.175 |
| FDS1010, 25 °C | 387 / 600 | 20.405 | 1.569 | 1.545 | 6.525 | 12.265 |
| FDS1010, 55 °C | 868 / 4800 | 20.352 | 3.962 | 1.540 | 6.515 | 12.240 |

At 1.01× the ideal peak clears trip by only 0.19 mV upper or 0.16 mV lower. Modeled shaped noise is 1.91/1.20 mV RMS at room and 4.31/3.05 mV warm. Near trip, measure the resulting scatter, misses and extra crossings. At 1 MHz, a clean room L pulse of 12.265 µs can occupy 12 or 13 ticks depending on phase, crossing the stored boundary between 9–12 and 13–16 ticks. Source shape matters too. Spreading the same room L charge of 40.81 fC over 50 µs gives a modeled 7.57 mV peak and no ideal crossing. Charge response and uncertainty · [Stored width classes](../Firmware/pulse_width.py)

Record edges after the source reset as well. The negative reset of a sufficiently large positive calibration step can generate a delayed positive RAW edge through the shaper’s rebound. With isolated 0.20 µs inputs, the warm linear model reaches the rising level at about 2.96 times the upper rising charge magnitude or 3.39 times the lower. Slow returns and clipping change the response. Signed pulse and recovery calculation

### Capture each injection

1. **Set the source.** Cover the detector. Run the fitted CAL and independent landing injector separately, using the contacts above. Determine each effective capacitance at the working temperature with its fixture attached. For the modeled shape use a 0.20 µs linear voltage ramp on the source plate followed by a held level. Measure the actual loaded step, rise time and return. A rising step delivers positive charge, approximately Q = Ceff × ΔV. At exactly 1 pF, +2.72 mV upper and +20.61 mV lower are the modeled room 1.01× points. Keep calibration uncertainty separate from repeat scatter. If the charge uncertainty spans adjacent settings, report that bracket. Keep voltage probes off the summing node.
2. **Measure the installed trip.** At stabilized room temperature and the approved warm setpoint, record all three temperatures, drift, the local rail, cathode voltage, VMID, VTH and quiet CSA/SHAPE levels, including during writes. TP501 (VMID) and TP502 (VTH) are passive ladder taps. Use high impedance sensing. Estimate reverse bias as cathode minus VMID, including CSA input offset and probe uncertainty. Deskew the scope channels. Measure SHAPE relative to its own quiet level at RAW assertion and release, accounting for probe delay and comparator propagation at the measured slew. Record both input levels, their midpoint and their full difference for each lane. Repeat at several slopes to bound delay bias. Fit the charge giving 50% matched RAW responses (Q50) with blank and delayed controls. Measure host acceptance separately.
3. **Run the ladder.** Include blanks, both polarities, +0.5 fC and 0.8, 0.95, 1.01, 1.05, 1.2, 1.5, 2 and 3 times that channel’s measured Q50. Add intermediate levels near band boundaries. Begin with isolated pulses about 1 ms apart and confirm baseline recovery. Place the source reset outside the match window. Repeat at fixed charge with slower source edges, during host writes and with adjacent channels switching. Randomize the order of fixed charge blocks. For a host histogram comparison, bracket each charge and condition with complete cumulative snapshots. The source and bench edge records preserve individual trials. Repeat the room point after the warm cycle.
4. **Establish independent width and phase.** Trigger the scope on the source monitor and independently count every injected pulse. Save SHAPE, both RAW edges and both armed GP edges, using repeated acquisitions with the same source reference if needed. Measure high time at half the observed logic swing, the low gap, leading delay and scope timing uncertainty. Compare host tick width with scoped GP high time. Walk source phase across the full 1 µs tick. A starting design is 320 eligible trials per charge and condition across 16 phase bins. Verify occupancy with a synchronized bench timing witness. Without a phase witness, report an asynchronous average. Repeat a block after removing waveform probes to check loading.
5. **Retain failures.** For every source mark record charge, injector, channel, temperature, bias, write condition, valid interval and matching edges. Keep misses, single complete pulses, multiples and unresolved falls at a gap, fault or restart distinct. Flag clipping and overlapping inputs separately. Log invalid exposure and its cause. An eligible trial with an unresolved width stays in the denominator. Compare source, RAW and GP to locate losses. For isolated complete pulses report the 5th, 50th and 95th percentiles, width scatter and sampled minus scoped width. Give missed and multiple fractions with binomial intervals over all eligible marks. Interleave dark runs of known valid duration. Bench scorer and event format

### Clipping, recovery and charge bands

**The fitted boards have no measured saturation charge or recovery time.** A trial 1.2 V of shaped swing divided by room gain gives about 171 fC upper and 1,565 fC lower. These are linear extrapolations. Within the approved source range, increase charge from the linear region and observe CSA and SHAPE for rail approach, a flat top or gain compression beyond measurement uncertainty. Report the last linear and first compressed charges, or a lower bound if the sweep ends first. After each positive or negative overload, send separately marked witnesses near trip and at 2× Q50. Sweep delays such as 2, 5, 10, 20, 50, 100, 200 and 500 µs, extending until baseline, width and witness acceptance agree with isolated controls within the stated uncertainty. A merged double pulse can share the width of a larger isolated pulse. Headroom assumption · [Comparator trip and hysteresis](https://www.ti.com/lit/ds/symlink/tlv3202.pdf)

Select candidate charge bands on training blocks using boundaries the stored tick classes can represent. Freeze charge ranges, match window, width rules and eligible conditions before a separately acquired repeat with a fresh source calibration. Test both band edges on held out room and warm runs for each claimed diode, injector and write condition. Report a confusion matrix with missed, multiple, clipped, censored and ambiguous outcomes retained in the eligible denominator. The proposed gate is a lower 95% binomial confidence limit of at least 90% correctly assigned in **each** band. Quote the supported charge interval and source uncertainty. Where the gate fails, report high time in ticks. Particle interpretation still requires independent tagged tracks with all electrical probes removed. [Shared qualification criterion](Qualification.md#time-over-threshold-bench-sweep)
