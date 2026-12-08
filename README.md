# ISS26A V7

Four matched detector stations compare polypropylene, Spectrum HDPE, and neat HDPE with an open reference. Each station uses an FDS100 above the sample and an FDS1010 below it. The boards amplify, shape, and discriminate locally. MicroLab receives eight digital pulse lines and records singles, coincidences, live time, and three temperatures.

| Start here | Files |
| --- | --- |
| Detection workflow | [Follow a hit from the silicon to the science record](Detection%20workflow.md) |
| Circuit and layout | [Motherboard KiCad project](Motherboard/Motherboard.kicad_pro) · [Daughterboard KiCad project](Daughterboard/Daughterboard.kicad_pro) |
| Signal flow and design rationale | [Editable Draw.io overview](V7%20Overview.drawio) · [Design decision](Design%20Decision.pdf) |
| Board schematics | [Motherboard](Cool%20Images/Motherboard%20schematic.pdf) · [Daughterboard](Cool%20Images/Daughterboard%20schematic.pdf) |
| Assembly | [Motherboard](Cool%20Images/Motherboard%20assembly.pdf) · [Daughterboard](Cool%20Images/Daughterboard%20assembly.pdf) · [Cassette sections](Mechanical/Cassette%20assembly.pdf) · [Shell lifted](Cool%20Images/V7%20Cassette%20shell%20lifted.png) |
| Build and probe | [Interfaces and station map](Build/Interfaces.md) · [Harness](Build/Harness.md) · [Bench hookup](Build/Bench%20hookup.md) · [Qualification](Build/Qualification.md) |
| Fabrication review | [Gerbers, drill, BOM, placement, and print plates](Manufacturing/README.md) |
| Mechanical source | [Fusion assembly](Mechanical/Cassette.f3d) · [Print meshes](Mechanical/STL) |
| Acquisition | [Capture design and desktop qualification](Firmware/Acquisition.md) |

The native projects use KiCad 10 and the shared footprints and symbols in `KiCad/`. Run ERC on each schematic and DRC with schematic parity enabled on each board. Run `python3 -B Firmware/verify_contract.py` from the repository root for the desktop capture and record checks.

The checked PCB design uses two dual TLV3202 comparators per board. Fabrication files are for review. Hardware qualification still requires a physical rail and connector fit, detector sensitivity and dark counts at temperature, and pulse capture during real MicroLab writes.
