# How V7 detects a particle

V7 compares three plastic samples with an open reference over 30 days. Four stations run side by side. Each has a silicon detector above its sample seat and a second one below. A particle can produce charge in both detectors. The two boards turn that charge into separate digital pulses, and MicroLab looks for pairs of pulses from the same station. The comparison uses the pair rate during valid exposure, with a separate estimate of chance pairs.

```text
                                   ELECTRONICS                     MICROLAB
                      ┌────────────────────────────────────┐
 FDS100 upper sensor ─┤ charge amp → shaper → discriminator ├─ upper edge ─┐
                      └────────────────────────────────────┘              │
          Sample seat                                                    ├─ same station
          or empty seat                                                  │  timed pair
                      ┌────────────────────────────────────┐              │
 FDS1010 lower sensor─┤ charge amp → shaper → discriminator ├─ lower edge ─┘
                      └────────────────────────────────────┘
           One of four stations                            8 inputs → counts + exposure
```

The instrument records **whether each channel crossed its threshold and when**. The design has no waveform ADC, separate experiment processor, or local science storage. A pair is evidence of two nearby hits, with some background from chance overlap and electrical pickup. Pulse edges alone cannot identify the particle, reconstruct its incoming energy or travel direction, or measure dose. See the [editable system diagram](V7%20Overview.drawio).

## 1. Why the detectors and sample seats are stacked

Look down on the detector windows with the MicroLab connector at the top. Stations 1 and 2 are nearest the connector. On the underside, left and right appear mirrored while station numbers stay the same.

| Station | Sample | Nominal thickness | Upper channel / host contact | Lower channel / host contact |
| --- | --- | ---: | --- | --- |
| 1, upper left | PP (polypropylene) | 8.3785 mm | U1, GP2 / J701.4 | L1, GP6 / J701.8 |
| 2, upper right | Spectrum HDPE | 6.8551 mm | U2, GP3 / J701.3 | L2, GP7 / J701.7 |
| 3, lower left | Neat HDPE | 7.9375 mm | U3, GP4 / J701.6 | L3, GP8 / J701.10 |
| 4, lower right | Open reference | Empty seat | U4, GP5 / J701.5 | L4, GP9 / J701.9 |

The upper FDS100 is a small, lower capacitance diode in a metal can. Its active area is about 3.6 × 3.6 mm. The larger, ceramic FDS1010 below has a nominal 10 × 10 mm active area, so some oblique tracks through the small upper diode can still reach the lower one. Both window faces point up in the installed stack. Their names describe where they sit. Either travel direction can contribute to a pair. With the estimated active planes **14.10 mm apart**, moving the boards farther apart generally loses oblique tracks and reduces the paired rate. The spacing is a CAD estimate until the actual packages and printed stack are measured.

The samples are 15.50 mm square across the flats with 3.00 mm corner chamfers. Each targets 1.6759 g over 222.25 mm², about 0.7541 g/cm². Different thicknesses give the same nominal mass per projected area, so the comparison asks what changes with material formulation at a common mass per area. The open station retains its frame, spacing, roof, and light seal. Count loss can also come from scattering, oblique tracks that bypass a coupon edge, or the common material stack. For that reason, a rate change alone is not a direct measurement of absorption.

The **1.60 mm motherboard** seats in the MicroLab rails. The flat **1.00 mm daughterboard** spans all four stations. The black PETG lower frame holds the FDS1010s and coupons, the screwed cross carrier holds the daughterboard, and a separate opaque shell seals the stack. Loads go through the plastic mounts and screws, leaving the diode seals, ceramic packages, and soldered wires free of handling loads. Light matters because these are photodiodes: a light leak can raise the baseline or create pulses. The opaque roof, rim seal, and baffled wire passage work together to keep ambient light out. Measure the assembled fit and repeat the dark test after reopening the shell. [Cassette section drawing](Mechanical/Cassette%20assembly.pdf) · [Assembly view](Cool%20Images/V7%20Cassette%20shell%20lifted.png) · [Coupon specification](Build/Coupons.md)

## 2. How one diode produces a digital pulse

1. **Collect charge in the silicon.** A charged particle depositing energy in silicon can create electron and hole pairs. Reverse bias helps collect some of that charge at the diode terminals. V7 feeds the cathodes from a nominal 8.94 V rail through separate 4.7 kΩ and 2.2 µF bias filters. With the anode near 1.64 V, nominal reverse bias is about 7.3 V. About 6,242 collected electrons make 1 fC. At full collection and 3.6 eV per pair, that would correspond to about 22.5 keV deposited in silicon. The device's real active depth and collection efficiency at this bias still need measurement.
2. **Turn charge into voltage.** An OPA2365 charge amplifier holds each anode near the board midpoint (VMID). A positive charge packet makes the amplifier output fall. For an ideal charge step the change is approximately `−Q / Cf`, where Cf is feedback capacitance. The parallel feedback resistor returns the output toward baseline and provides a path for steady detector leakage. Upper feedback is 2.2 pF and 3.30 MΩ. Lower feedback is 47 pF and 150 kΩ. The larger rear diode has substantially higher capacitance and presents a different leakage and stability problem, so it uses a different gain and feedback network. The two nominal feedback decay constants are about 7 µs.
3. **Shape the voltage pulse.** An AC coupled OPA2320 removes the first stage's steady level, inverts the pulse again and sets its time response. The selected excursion now rises. The upper input network uses 680 pF and 10 kΩ, with 1 MΩ in parallel with 12 pF in feedback. The lower uses 2.7 nF and 2.49 kΩ at the input, with 1 MΩ in parallel with 22 pF in feedback. These networks balance signal size, noise bandwidth, pulse duration and recovery. A slowly collected charge can make a smaller peak than the same charge delivered quickly.
4. **Qualify the excursion in hardware.** Two dual TLV3202 comparators per board give all four channels independent outputs. Each compares SHAPE against its local threshold reference (VTH). The output goes high when SHAPE crosses the rising trip and goes low as it falls through the release level. The comparator's offset and hysteresis affect those two levels. The common threshold ladder on each board uses R502, fitted at 115 Ω upper and 95.3 Ω lower. A change there moves the cut for all four channels on that board.

| Nominal circuit model at 25 °C | Upper FDS100 | Lower FDS1010 |
| --- | ---: | ---: |
| VTH above VMID at 3.30 V | 18.87 mV | 15.65 mV |
| Shaped peak per collected charge | 7.015 mV/fC | 0.767 mV/fC |
| Ideal charge at the threshold reference | 2.69 fC | 20.40 fC |
| Ideal pulse width at 1.01 times trip | 1.30 µs | 1.55 µs |
| Ideal pulse width at twice trip | 10.2 µs | 12.3 µs |

The last three rows describe the modeled circuit for a fast input charge pulse. The charge values are starting points for calibration. Noise, component spread, leakage, comparator offset, temperature and charge collection all affect what will count. Pulse width can be logged as a secondary observable after calibration. The rising edge remains the primary count, even if a falling edge goes missing. [Motherboard schematic](Cool%20Images/Motherboard%20schematic.pdf) · [Daughterboard schematic](Cool%20Images/Daughterboard%20schematic.pdf) · [Width qualification](Build/Qualification.md#time-over-threshold-bench-sweep)

### Why the layout matters electrically

The most sensitive part of each circuit is the short path from the diode anode to the first amplifier, along with the amplifier feedback loop. Stray capacitance loads that node, and small coupled currents can look like charge from a particle. The first stage stays near the diode on its own PCB. Keep returns close to their signals, route switching edges away from the input nodes, and use the same detector and feedback geometry within each family where the layout permits. Routing symmetry helps keep station sensitivity comparable. It still has to be measured.

The underside carries the factory SMT parts. Around each sample path, detector pads and necessary traces occupy the minimum practical area. Other parts and interconnects sit in the spaces between paths or toward the connector, away from the sealing land. The daughterboard's outlines mark the coupon perimeters from outside the active fields. Those decisions protect both the noise margin and the fairness of the material comparison. Extra copper, solder, board laminate or hardware intercepted by one path can change its response. [Motherboard assembly sheet](Cool%20Images/Motherboard%20assembly.pdf) · [Daughterboard assembly sheet](Cool%20Images/Daughterboard%20assembly.pdf)

## 3. How the pulses reach MicroLab

Of the eight detector signals, only the **upper four digital pulses** cross the J601 loom, on pads 2, 3, 5 and 6. Pads 1, 4 and 7 are returns. Pad 8 is regulated daughterboard 3.3 V, pad 9 is the filtered bias feed, and pad 10 is upper readiness. Pads 11 and 12 carry SDA and SCL for temperature. The lower pulses stay on the motherboard. Local cathode filters and separate regulated 3.3 V rails for the two boards limit disturbances from one group reaching the other. The TMP117 sensors measure near the connector, toward the far end of the motherboard, and near the upper detectors. The initial cadence is once per minute.

On the motherboard, U903 (SN74LVC541A) gates all eight signals and sends them through 33 Ω series resistors to the keyed J701 host plug. Pulldowns give the host a defined low while the outputs are masked. Contact 17 is physically omitted for the key. A readiness latch holds a fault until acknowledged, even if a rail quickly comes back. MicroLab starts with GP12 high, acknowledges once rails are ready, confirms readiness on GP13, then holds GP12 low to expose the pulse lines. Only a fresh quiet interval on the **exposed** inputs qualifies the start of capture. Rail dropout ends valid exposure until rearm.

For a concrete trace, **upper station 1** starts at daughterboard D101 pin 1. It passes through U501, U502, and U503, crosses J601 pad 2, then goes through motherboard U903 and RN901 to **J701 contact 4, GP2**. **Lower station 1** starts at motherboard D101 pin 1, passes through the local U501, U502, and U503, then through U903 and RN903 to **J701 contact 8, GP6**. On either board, observe the shaped signal at **TP102.1** with its nearby ground. Keep the scope probe off the anode. Board names matter because references repeat. [Wiring and readiness](Build/Interfaces.md) · [Loom and supply](Build/Harness.md) · [Bench probe map](Build/Bench%20hookup.md)

## 4. How a pair becomes a science record

The planned host capture samples GP2 through GP9 as **one eight bit mask** at 1 MHz. One sample is 1 µs, and simultaneous rises retain their individual channel bits at the same tick. A rise adds one single on that channel. A high level that lasts across several samples still counts once. A pulse or the low interval between pulses can be missed if it is too short for the sampling phase. This is particularly important near threshold.

The bench configuration counts a **prompt pair** when upper and lower rising ticks at the same station differ by no more than 50 ticks, inclusive. This is a 101 bin matching rule at the proposed rate. It also counts **delayed pairs** after shifting the lower times by 10 ms with the same window. Real prompt tracks should disappear at that shift, while independent chance overlaps remain. For independent rates of 2 upper and 3 lower singles per second, the expected accidentals are about `2 × 3 × 101 µs = 0.000606 pairs/s`, or about 52 pairs per day of full exposure. This is an illustration, not a V7 rate forecast. Test several shifts and use dark controls to detect pickup that can fire both inputs at once. A delayed window alone will not reveal such correlated false pairs.

Records preserve the run and configuration, the eight singles, four prompt and delayed pair totals, valid exposure, gaps, and temperatures. Timestamped details and width histograms can help diagnose the instrument. Live intervals are scored separately for the prompt and shifted windows. Capture gaps, restarts, readiness loss, and a stuck input can invalidate affected intervals. Keep the sample tick separate from wall time, and use complete checkpoints to recover cumulative totals. Optional detail can be dropped under load with a loss marker. A gap before capture cannot be repaired from counters, and write queue admission alone does not prove that a record survived. Verify the recovered MicroLab export against a known test stream. [Acquisition and record format](Firmware/Acquisition.md)

For the science comparison, subtract the delayed background scaled to the prompt exposure and compare the resulting rates with the open seat. Preserve counting uncertainty, temperature, arm state, coupon assignment, and each station's calibrated efficiency. A shared open reference also gives the three material comparisons shared uncertainty. Before flight, rotate samples and the empty frame through the stations to see whether a rate difference follows the coupon or the electronics. The current 30 day working model gives about **139, 134, 136 and 132 true pairs** for stations 1–4. A difference of **seven pairs** against roughly **18 pairs** of counting uncertainty is about **0.4 standard deviations** in that model. A run at that yield could report rates and uncertainty, with little ability to distinguish these materials. [Design decision](Design%20Decision.pdf) · [Ground controls](Build/Qualification.md#host-and-30-day-comparison)

## 5. How to verify the chain

| Test | What it establishes |
| --- | --- |
| **Unpowered fit and continuity** | Check the rail gauge and key, diode polarity, pad numbers, twelve wire positions, plane stack, and sealing surfaces before fitting or trimming the detectors. |
| **Dark, installed electronics** | Compare quiet idle with the other channels switching, I²C active, and MicroLab writing. Repeat warm and with an opaque control. Measure singles and prompt and delayed pairs to separate light leakage and correlated pickup from ordinary idle noise. |
| **Known charge at the analog input** | Use the fitted CAL capacitor, then an independently calibrated series capacitor at the diode landing. A measured 1 mV step through an effective 1 pF injects about 1 fC. Sense the drive side of the capacitor and the buffered shaper. Sweep both polarities, charge, temperature, sample phase and close pulse spacings. Check misses, double counts, time walk and overload recovery. |
| **Known digital edges at the host** | With the detector card disconnected and an approved fixture, drive known widths, simultaneous masks and out of window pulses. Exercise startup, rail faults, write stalls and buffer overflow. This isolates counting, pairing, live time and export from the analog front end. |
| **Independently tagged tracks** | Remove all probes and injectors and close the shell. An external tag supplies the crossing denominator so the team can measure how many real tracks each diode and pair detect. Rerun the material forecast with the measured efficiency, background and valid exposure before interpreting a coupon difference. |

Both PCB projects passed KiCad schematic parity, ERC and DRC. Desktop capture and record replay passed its included checks. The analog values, geometry and rates above are design estimates. The physical fit, light seal, tagged track response, and sustained capture and retrieval on MicroLab still need hardware results. Use the [bench hookup](Build/Bench%20hookup.md) and [qualification sequence](Build/Qualification.md) for the detailed setup and acceptance checks.
