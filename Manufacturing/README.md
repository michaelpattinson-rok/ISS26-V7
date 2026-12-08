# Manufacturing review files

Each board folder contains three upload files. Send the ZIP intact to PCB fabrication. Supply the two CSVs separately for assembly.

| Board | Fabrication | Assembly | Stock |
| --- | --- | --- | --- |
| Motherboard | [Gerbers and drills](Motherboard/Gerbers.zip) | [BOM](Motherboard/Factory%20BOM.csv) · [Placement](Motherboard/Placement.csv), 97 Bottom placements | 1.60 mm |
| Daughterboard | [Gerbers and drills](Daughterboard/Gerbers.zip) | [BOM](Daughterboard/Factory%20BOM.csv) · [Placement](Daughterboard/Placement.csv), 60 Bottom placements | 1.00 mm |

The placement CSVs use millimeters and the same origin as the Gerbers and drills. Match parts by exact manufacturer part number using the BOM. Review the supplier's part matching and Bottom orientation preview before approval, especially pin 1 and diode polarity. The detectors, host connector, and loom are hand fitted. [JLCPCB BOM format](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly) · [JLCPCB placement format](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly)

| Item | Files and checks |
| --- | --- |
| Host connectors | [DigiKey import](DigiKey%20order.csv), three Molex 0877583416 connectors including one spare. Confirm the keyed fit before removing contact 17. |
| Cassette | [Bambu H2D plate](Cassette%20H2D.3mf) and [STLs](../Mechanical/STL). Use black PETG and a 0.4 mm nozzle. The frame and carrier print on their bases. The shell prints roof down. |
| Fit gauge | [Rail gauge plate](Rail%20fit%20gauge.3mf). Print first and check the unpowered rail, key, and tail clearance. |
| Coupons | [Coupon meshes](Science%20coupons.3mf). Print each in its specified polymer. Measure finished dry mass and thickness. |

Check finished stock thickness and bow, solder access, and physical fit before authorizing fabrication. [Assembly sequence](../Build/Interfaces.md#fasteners-and-installation) · [Qualification](../Build/Qualification.md)
