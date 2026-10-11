# Start the receiver and optical-fixture build

The current package combines **receiver PCB R1 and separate optical fixture R2**.
You can print fit samples and obtain mechanical hardware now. Do not treat the
entire robot or the PCB substitution list as released for production.

## Selected affordable lens

Use [Eisco PH0532CCV on Amazon](https://www.amazon.com/dp/B0FKHMTNPM), selected
by the user on 2026-10-10. The last search listed $12.99; Prime and current
availability remain unverified. The connector labels this an affiliate link.
[The manufacturer](https://www.eiscolabs.com/products/ph0532ccv) confirms 50 mm
diameter, 50 mm focal length and plano-convex glass construction.

The existing R2 CAD represents the previous Edmund lens. **Measure the Eisco
lens before printing the final LensCarrier and LensRetainer.** Record actual
diameter, center/edge thickness and rim profile; then adjust the clamp and
recheck contacts. Shroud/spacer fit samples and the base can proceed now.
Near-IR response and focus spacing require a bench test with the actual emitter.
The old lens remains a fallback, not the selected purchase.

## What to build first

1. Open [the fixture assembly instructions](../output/optics_bench/ASSEMBLY.txt).
   Print the two shrouds and one spacer first, in the supplied STL orientations.
   Check sliding clearance and screw fits before printing the remaining pieces.
2. Use [the linked hardware BOM](../output/optics_bench/Hardware-BOM.csv) for
   installed quantities and [the purchasing list](../output/optics_bench/Hardware-Purchasing.csv)
   for pack quantities and alternate suppliers. Buy **one** KIT-01 fastener kit
   for all five associated rows and **one** ROD-01 pack. Amazon is preferred;
   Prime eligibility and delivery depend on the signed-in account.
3. Cut four 70 mm M3 rods and three 2 x 5 mm foam cushions. The foam comes from
   the specified 1/16-inch sheet. R2 uses three rectangular cushions, not the
   superseded narrow gasket ring. Follow the instructions for lens orientation,
   clean seats and gentle clamping; the retainer must seat without stressing glass.
4. Resolve the PCB shortages before an assembly order. Use the receiver
   package's `BOM-purchasing.csv` for links and `BOM-assembly.csv` for the current
   native population. A candidate link is not an approved substitution.
5. Populate and check the receiver, then assemble the optics around it. Follow
   the package's `BUILD_README.txt` for polarity, pin mapping, initial 3.3 V power
   checks and first-article acceptance. Record measurements using
   [measurement_template.csv](../output/optics_bench/measurement_template.csv).
6. Test response to the modulated emitter across the candidate 100-300 mm bench
   range. Establish steering direction, saturation/dead zones and a stopping rule
   before integrating it with the moving arm. That distance range is experimental.

## Remaining PCB sourcing work

The saved live JLCPCB check on 2026-10-10 showed these limitations; stock is not
reserved and must be refreshed for an order:

| Original part | Installed | Stock at check | Action |
| --- | ---: | ---: | --- |
| 10 nF C0G, C54119025 | 32 | 2 | Verify replacement and synchronize native/assembly BOM |
| 100 kohm, C3016388 | 48 | 4 | Verify replacement and synchronize native/assembly BOM |
| Diotec BAT54WS, C212745 | 16 | 0 | Secure exact part or qualify replacement |
| J1 2x16 header, C24328 | 1 | 0 | Secure exact part or qualify replacement |
| 10 Mohm, C3016110 | 16 | 16 | Allow for assembly losses; insufficient margin |
| 10 uF, C49326679 | 2 | 6 | Confirm assembler's required allowance |

The original 1 kohm resistor C21190 and J2 header C22368212 had ample JLCPCB
stock. Earlier LCSC-storefront shortage statements do not override that later
check. [Raw stock evidence](../output/optics_bench/PCBParts-stock-check.json)
identifies the exact source and response.

## Where the files live

| Files | Use |
| --- | --- |
| `output/optics_bench/stl/` | Nine print instances, five larger parts and four spacers |
| `output/optics_bench/ReceiverOpticsBench.FCStd` | Parameterized nominal fixture |
| `output/optics_bench/ReceiverPopulatedAssembly.FCStd` | Populated PCB/fixture visual review |
| `output/optics_bench/OpticsBench_PrintPack.zip` | Portable fixture files and linked PCB purchasing reference |
| Sensor repository `fabrication/receiver-optics-R2/` | Current combined working package |
| Sensor repository `fabrication/Receiver-Optics-R2-FirstArticle.zip` | Combined delivery archive |
| Sensor repository `fabrication/receiver-optics-R1/` | Historical package; do not mix its gasket/carrier with R2 |

The sensor repository is currently `C:/Users/ryanh/Desktop/neuromorphic_IR_sensor`.
The package's detailed assembly instructions own dimensions and sequence; this
guide owns navigation and the build order. Purchasing details live in the BOMs.

## The arm is a separate integration step

[CAD_NOTES.md](../CAD_NOTES.md) describes the arm and its printable parts. Its
custom pivot pins/bushings, measured encoder module fit, actual motor gear ratio,
payload and cable routing still need physical/manufacturing decisions. The
receiver fixture BOM does not procure all robot-arm hardware. The FPGA pin
assignment and finished moving-arm harness are also not released by this package.
