# Specimens and open reference

All three specimens have 15.50 mm flats and four 3.00 mm corner chamfer legs. Each has a target mass of 1.6759 g over a nominal 222.25 mm². This compares material formulations at equal mass per projected area, 0.754061 g/cm². The empty station retains the same package spacing, supports, air path, roof and seal. Identical thickness would answer a different question about a fixed packaging height.

| Station on marked face | Material | Thickness mm | Density implied by targets, g/cm³ |
| --- | --- | ---: | ---: |
| 1, upper left | PP | 8.3785 | 0.900 |
| 2, upper right | Spectrum HDPE blend | 6.8551 | 1.100 |
| 3, lower left | Neat HDPE | 7.9375 | 0.950 |
| 4, lower right | Air | Empty | |

The specimen mesh supplies three named solids, one each for stations 1, 2 and 3. Reading their 16 vertices and 28 triangles individually gives heights of 8.37847232, 6.85511350 and 7.93750000 mm. Summing the six coplanar triangular faces on the bottom of each gives 222.25 mm². The eight distinct outline corners give 3.00 mm legs at every chamfer. File build translations place the three solids on a print bed. Use the station register for their installed centers and heights. [Nominal V7 specimen solids](../Manufacturing/Science%20coupons.3mf) · independent mesh extraction

For the team’s existing inventory, H0 PP goes to station 1, H2 Spectrum to station 2 and H3 neat HDPE to station 3. The remaining H1 open position maps to station 4. Two separate tuning meshes marked “03 TARGET 1.6759 g” measure 8.32545 mm for PP and 7.08000 mm for the item labeled HDPE. Use the three station solids above to make the science specimens. The shared target mass alone cannot identify their geometry or the HDPE formulation.

Measure the free coupon. Record dry mass, two flat dimensions, four corner leg pairs, a nine point thickness map, flatness, material lot and orientation. Calculate each actual area as the full rectangle minus its four triangular cutouts. Weigh each coupon three times on a checked balance and record calibration, resolution and repeatability. A 1 mg increment is 0.060% of the target mass. For independent uncertainties, the relative uncertainty in mass per area is √[(uₘ/m)² + (uₐ/A)²]. A bulk density value cannot establish the stopping power of a formulated filament or the uniformity of printed material along a particular ray. [Nominal station map](Station%20map.json) · polymer range sensitivity

Retain the 1.6759 g nominal set. In the fitted cassette the 1.45 and 1.67 g study cases differ by about one modeled pair per seat or less at the same 14.10 mm active spacing estimate. A 3.00 g PP specimen would require 20.72 mm spacing and roughly halve the paired yield. Weighing the issued solids preserves the equal areal mass question without increasing that spacing. Record any measured mismatch and its uncertainty and repeat the material calculation with the measured profiles before assigning an observed difference to formulation. Mass comparison and fitted station results

Install all three in the common midplane seats, check clearances with the actual cans and board, and verify the empty station remains dark after service. In a ground calibration, rotate the specimens and empty position through all four stations. Keep the diode IDs and electronics channels fixed. Record the specimen assignment and good time in each period. The usable telescope output is counts and timing.
