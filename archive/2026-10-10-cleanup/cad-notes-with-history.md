# FreeCAD model and printing notes

Open `output/2DOF_Belt_Arm.FCStd` in FreeCAD 1.1. The finished assembly is also left open in the GUI. Run `BuildArm.FCMacro` before editing parameters in a new FreeCAD session; it loads the local Python geometry modules and reattaches parametric features. It preserves the existing model and its parameter edits. Without the macro, saved shapes can still be viewed and exported.

`output/stl/` contains individual, bed-oriented printable solids, with a mesh manifest. Four shoulder coupling spacers are exported separately. These files preserve the nominal pulley tooth geometry and still require the fit-coupon check described below. `output/2DOF_Belt_Arm.step` is the complete posed assembly for CAD interchange. The STL files need regeneration after changing dimensions; `export_arm.export_print_parts(doc, project_folder)` regenerates them in FreeCAD.

Use `export_arm.export_step(doc, project_folder)` for STEP export. It explicitly applies each rigid group's global placement before exporting; exporting the child features directly lost those assembly placements. The delivered STEP is reimported to verify its solids and assembled positions. The encoder close-up isolates the encoder hardware and base support for visibility; the saved FCStd retains the full assembly.

Select **Design parameters / pose (degrees)** to change ShoulderAngle or ElbowAngle. Geometry rebuilds on recompute. Pose values are degrees measured from +X toward +Z; elbow angle is relative to the upper arm. The native Assembly contains one grounded component and two revolute joints with populated circular-edge references. Use the parameter angles to pose this model; the belt reduction is geometric and is not a motor/differential simulation.

## Installed assembly hardware (current revision)

The encoder boards are now mechanically attached in CAD. Each board contacts four integral stand-offs on its tray and is held by four M3 x 10 socket screws, washers and nuts. Two M3 x 14 screws clamp the tray to the fixed bracket through modeled 2 mm spacers at the default sensor gap. Spacer thickness follows the encoder gap parameter. The bracket roots have modeled 0.5 mm shims and M3 x 14 fasteners. The remaining 2 mm **magnet-to-chip air gap is intentional**, not a missing spacer. The magnet cup seats against the sleeve end, a radial grub screw retains its keyed stem, and the magnet has a modeled adhesive bond line.

All hardware is individual geometry in its owning rigid group. The original grounded base and two native revolute joints remain; hardware moves with its parent, while encoder boards stay on the appropriate fixed side of each joint. The assembly is posed through the angle parameters. It is not a contact-dynamics or screw-thread simulation.

Other completed mechanical connections:

- Shoulder pulley stand-offs now contact both the upper arm and pulley. Elbow pulley-to-hub spacers and the pulley-to-encoder-flange shims are modeled. M3 x 25 shoulder and M3 x 18 elbow coupling screws sit in recessed head pockets and engage modeled brass inserts. Both link hubs grow to 31 mm OD, leaving 2.4 mm of radial material outside the 6.2 mm head pockets.
- Both motor carriages have mounting screws, washers, nuts and 1 mm support spacers. The mounting rows were moved forward, and the saddle feet/shelves extended to clear the screw heads and provide nut access. Clamp nuts sit in bottom-loading saddle pockets. The motor flats contact the installed clamp envelope; print compensation must be determined with a fit sample.
- The removable motor carrier has its two through screws, nuts, washers and 0.5 mm docking shims. Local relief clears the washers next to its root fillets.
- Pivot pins have heads and retaining grooves. The 5 mm DIN 471 circlip envelope uses a 4.8 mm groove diameter, 0.7 mm groove width and 0.6 mm clip thickness; its detailed spring outline is simplified. Dimensions follow [Accu's 5 mm circlip specification](https://www.accu.co.uk/external-circlips/73265-HEC-5-A2). Pins are custom turned parts, not standard fully threaded M5 bolts.
- Six replaceable, nominal press-fit bushings are modeled: two fixed-support bushings (8 OD / 5.1 ID x 6), a shoulder hub bushing (8 OD / 5.1 ID x 12), an elbow hub bushing (8 OD / 5.1 ID x 8), and two outboard journal bushings (14 OD / 12.1 ID x 6), all in mm. These are custom bushing envelopes; choose bearing material and actual fit tolerances before manufacture. Outboard support holes are now 14 mm. Nominal contacting housing diameters do not model press-fit deformation.

`output/hardware_bom.json` lists the installed items and nominal envelopes. Metal hardware, bushings, adhesive and purchased thrust washers are excluded from printable STL exports. Custom printable encoder and carriage spacers are included. Screw threads and insert knurls are omitted; final tapped grub-screw holes are represented by their 3 mm major-diameter envelopes. Drill/tap preparation is a manufacturing operation, not an additional clearance allowance.

Assembly order: install bushings and sleeve inserts; load the motor-clamp captive nuts; assemble the recessed pulley coupling stacks and their spacers; install the pivot pins, thrust washers and retaining clips while the joints are accessible; fit the motor carriers and tensioning hardware; seat and retain the magnet cups; then install the shimmed encoder brackets, tray spacers and PCB fasteners. Adjust the belt tension and sensor alignment before tightening. Base-to-table bolts and tool fasteners depend on the user's mounting surface/tool and are outside this standalone arm assembly.

The following historical review sections describe earlier states where marked. The installed hardware above supersedes their omitted-fastener and plain-bore descriptions. Exact board dimensions, printer fits, bearing material, payload capacity, wiring and physical assembly trials remain to be validated.

## Dimensions and sources

- Upper arm: 100 mm shoulder-to-elbow. Forearm: 90 mm elbow-to-tool-face. Shoulder axis: 65 mm above base.
- Tool flange: 26 mm diameter, 18 mm PCD with four 3.4 mm M3 clearance holes, 6 mm center pilot hole.
- Motor dimensions follow **page 2 of GA12-N20_Motor_Datasheet.pdf**, overriding the README: 12 x 10 x 9 mm gearbox, 15 mm long flattened motor can, 3 mm D-shaft with 10 mm exposed length from the 0.7 mm boss. Rounded can represented by a clipped 12 mm cylinder. Terminals and internal gears are omitted. The saddle uses a clamp, avoiding dependence on inconsistent front-hole orientation across drawings.
- Pivot hardware: retained 5 mm headed pins, replaceable hub/support bushings, and outboard journal bushings as listed above. Rolling bearings and calibrated backlash are not modeled. `PivotBore` now controls the driven-pulley clearance bore; the bushing seats are explicit 8 and 14 mm geometry.
- Both drives retain 16T/48T, 3:1 GT2 reduction. Shoulder belt: 160 mm pitch length, centers 46.889 mm. Elbow belt: 228 mm pitch length, centers 81.362 mm. Slots allow +/-4 mm motion along X; elbow radial center-distance travel differs slightly because the belt is inclined.
- Pulley mounting PCD: 20 mm (design choice because README did not specify it). Four M3 pass holes couple each driven pulley to its link.
- Pulley tooth channel: 7 mm for a 6 mm belt, giving 0.5 mm axial clearance on each side. Flanged pulleys are 9 mm thick. Shaft collars have 2 mm clearance to the motor boss; exposed shaft engagement is partial across the tooth channel and full through the collar.

## Proximal elbow motor

The elbow motor was moved from approximately (52.6, -28) to (21.67, -22) mm in the upper-arm XZ frame. Its radial distance from the shoulder decreases from 59.59 to 30.88 mm. This reduces the **motor's** worst-case shoulder gravity moment by about 48%; it is not a 48% reduction of total arm torque. The longer belt trades some compliance for lower moving mass moment.

The separate proximal carrier bolts to the upper beam through two M3 holes. The removable saddle clamps the motor can outboard of the stationary shoulder tower. Tension slots and a removable cap permit installation without rebuilding the arm. The former distal hanging shelf is removed. The carrier and clamp are separate printable parts.

Putting both motors on the stationary base would remove all elbow-motor weight from the moving arm, but requires a coaxial shoulder transfer stage and coordinated drive kinematics. The current design keeps a straightforward independently driven elbow with fewer shafts and bearings.

## Joint feedback: AS5600 modules

Selected hardware: Teyleten Robot AS5600 five-pack, ASIN **B0FQNXHPCF**. The supplied image specifies a **23 x 23 mm** PCB. The model uses a **17 x 17 mm** square hole pattern and four 3.4 mm M3 clearance holes. [Zaitronics specifies 17 mm mounting-hole spacing for its 23 mm AS5600 module](https://zaitronics.com.au/collections/encoders/products/as5600-magnetic-angle-encoder); this is a reasonable provisional pattern, not confirmation of the Teyleten board. `EncoderHolePitch` is editable. Board thickness (1.6 mm), chip height (1.5 mm), chip centered on the board, and magnet dimensions remain assumptions.

Each board screws directly onto four short stand-offs on a simple printed plate. There are no board clamps. Two slotted M3 attachment points provide +/-2 mm X/Z centering. Set `ShoulderEncoderX/Z` or `ElbowEncoderX/Z` to represent the chosen alignment. Use washers or spacers between the plate and fixed bracket to set the axial position; `ShoulderEncoderGap` and `ElbowEncoderGap` model a 0.5-3 mm chip-to-magnet gap (2 mm default). Keep the chip facing the magnet, with screw heads clear of components and solder pads. Measure the actual hole diameter and use smaller screws with washers if needed.

The shoulder board is fixed to the base, and the elbow board is fixed to the upper arm. Each magnet rotates with the output link after the belt reduction. A hollow printed sleeve bolts to the driven pulley and passes around the 5 mm pivot pin, through a replaceable 12.1 mm ID journal bushing. Nominal radial running clearance is 0.05 mm; confirm the actual fit and free movement. Four M3 heat-set inserts in each sleeve flange have modeled installed envelopes of 4.3 mm OD x 3 mm; provisional raw inserts are 4.6 mm OD and need a fit coupon. A modeled radial M3 grub screw retains the seated keyed magnet insert. Bond the magnet into its pocket.

Magnet pockets default to **6 mm diameter x 2.5 mm thickness**, with 0.3 mm diametral clearance. Change `EncoderMagnetDiameter/Thickness` to suit your magnets. These defaults do not establish what the kit includes. The [ams OSRAM AS5600 datasheet](https://www.mouser.com/datasheet/3/5912/1/AS5600_DS000365_5_00.pdf) calls for a diametrically magnetized on-axis magnet. Tune the gap using magnetic-status/AGC readings, and center the rotational axis on the chip; the 6 mm reference magnet has a maximum 0.25 mm lateral displacement specification.

Print board plates with their flat rear face on the bed and stand-offs upward; sleeves flange-down; magnet inserts shank-down with a tapered cup transition. These orientations are included in the STL exports. Fixed brackets may need localized supports beneath their offset arms. Boards, magnets and purchased hardware are excluded from print exports. Mount screws, spacers, inserts and grub screws are now modeled.

Both AS5600 devices use I2C address **0x36**. Use separate I2C buses, an I2C multiplexer, or separate analog/PWM inputs. Check the breakout's supply and pull-up wiring before connecting it.

## FDM fabrication

- Start with PETG or PLA+ for a bench prototype. Use 0.2 mm layers, at least 4 perimeters, and extra solid material around pivot and motor-mount holes. Do not interpret the nominal solid-volume model as an infill or strength analysis.
- Print the upper arm on its broad side. The far clevis cheek and transverse brace need localized supports. Print the carrier separately on its docking plate with localized support beneath the shelf. Base prints foot-down; forearm prints on a broad side with support under the flange; pulleys print flat on a flange. Clamp caps and saddle floors print flat.
- Ream/drill M3 pass holes to fit your printer and hardware. Use two M3 through bolts with washers and locking nuts to attach the carrier, two M3 clamp screws per motor, and two M3 bolts per tension carriage. Exact screw lengths depend on the chosen washers/nuts; check the CAD stacks before ordering.
- Clamp screw holes have at least 2 mm of side-wall material. Carriage bolts use a separate row so their holes do not merge with the clamp screw holes. Use 0.5 mm shim washers at the carrier docking gap.
- The pulleys contain nominal rounded GT2 grooves, not a certified Gates tooth profile. Print a small fit coupon and verify meshing with the actual belt before printing the complete mechanism. Grub-screw holes show the installed M3 thread envelope; prepare appropriate tap-drill holes and tap them, or substitute purchased 16T pinions. Smooth belt envelopes omit belt teeth.
- Pins, screw heads, nuts, inserts and retaining clips are now modeled. Thread helices, insert knurls, motor wires and motor-control electronics are omitted. The four shoulder pulley stand-offs are separate solids within one feature.
- The left pivot washers are thin, 0.5 mm; purchased washers are preferable to printing these. Shaft retention and pulley coupling require real hardware during assembly.

## Verification and limits

### Historical: fillets and hardware follow-up (2026-10-10, before assembly hardware)

Structural blends are built into the source geometry: R2 mm at the two inner tower-to-foot roots and two motor-pedestal roots; R2 mm at both upper-arm hub/beam transitions and the upper-arm bridge step; R2 mm at both forearm hub/beam transitions; R1 mm at the motor-carrier arm/docking-plate roots. Edge selection uses geometric coordinates rather than unstable edge numbers and fails visibly if a parameter change invalidates the blend. Bearing bores, pulley teeth, belt guides, clamp pockets, bolt seats, and tool mating faces are unchanged. The improvement in stress distribution has not been quantified by FEA.

**Fasteners are required.** The following is a count of modeled mounting provisions, not an order-ready BOM; lengths, head styles, nut access and retention still need to be resolved in CAD with the selected hardware.

| Location | Provision |
| --- | --- |
| Pulley-to-link/sleeve couplings | 8 M3 screws, 8 sleeve-flange heat-set inserts |
| Two motor clamp caps | 4 M3 through screws with nuts |
| Two slotted motor carriages | 4 M3 screws with washers and nuts |
| Removable elbow motor carrier | 2 M3 through screws, nuts, and docking shims |
| Fixed encoder brackets | 4 M3 screws with appropriate retention |
| Slotted encoder trays | 4 M3 screws, washers, spacers as needed, and nuts |
| Encoder PCBs | 8 nominal M3 mounting points; confirm actual PCB hole size and retention |
| Pinion collars and magnet inserts | 4 M3 grub screws total; modeled pilots require tapping or revised inserts |
| Base attachment | 4 M5 clearance holes; fasteners depend on the mounting surface |
| Tool flange | 4 M3 clearance holes; tool-dependent fasteners |
| Shoulder and elbow pivots | 2 nominal 5 mm shafts, with defined axial retention and thrust washers/spacers |

**Bearings:** ball bearings are not mandatory for a light, low-speed demonstration. The existing printed bores and journals act as plain bearing surfaces. For repeated use, replaceable bushings or ball bearings deserve a separate hardware design pass. Prefer a controlled, unthreaded running surface on a shaft or shoulder bolt rather than threads rubbing inside the joint. Specify running clearances and axial restraint so tightening retention hardware does not squeeze the rotating link.

The current architecture includes both 5 mm pivot hardware and rotating 12 mm OD encoder sleeves inside 12.3 mm support bores. A bearing revision must resolve both interfaces and their load paths; putting a 5 mm bearing into a tower alone does not support the rotating encoder sleeve. Select the actual bearing/bushing, housing fit, shoulders, spacers and retention together, then revise the axial stacks and check hardware access/collisions. No bearing pockets or fully detailed screw heads/nuts were added in this fillet pass.

Manufacturer references for the next bearing design pass: [igus shaft selection guidance](https://blog.igus.eu/knowledge-base/what-shafts-should-i-use-for-iglidur-plain-bearings/) and [igus guidance on securing plain bearings](https://toolbox.igus.com/wp-content/uploads/2023/08/How-to-properly-secure-bearings.pdf). Shaft finish and housing retention are part of the selected bearing system, not universal printer tolerances.

### Historical: design review revision (2026-10-10, before assembly hardware)

The geometry generators and saved CAD were revised together through FreeCAD MCP:

- Both motor clamps now have 0.2 mm nominal vertical pocket clearance per side, instead of 0.5 mm. Taking up the resulting 0.4 mm clearance fits inside the 0.5 mm split gap, leaving 0.1 mm before the clamp faces meet. Previously the 1 mm total clearance exceeded the split gap, so closing the cap could not grip the nominal motor. These are assembly clearances, not a prediction of clamp force; print a clamp fit sample and measure the actual motor.
- Shoulder carriage slots are centered on the nominal motor mounting holes at X = -46.889 +/-12 mm. The former slot centers were offset by 1.889 mm, leaving only 2.111 mm of travel in one direction. The revised nominal position has +/-4 mm slot travel. This is geometric slot travel, not validation of all tensioned belt states.
- Four triangular ribs join the base towers to the foot. Positive-Y ribs stop at Z=24 mm to clear the moving motor carrier; negative-Y ribs reach Z=35 mm. These additions support the tower roots, but no stiffness or load-capacity increase has been quantified.
- A rounded, 5 mm high through-window in the forearm preserves 3.5 mm top and bottom rails, the pivot bolt circle, and the tool flange. Forearm solid volume falls from 13,398.43 to 11,481.35 mm3 (14.31%). This reduces material and moving mass for equal material/fill assumptions, while also reducing section stiffness, especially out of the arm plane. It is not a strength optimization proven by FEA.
- The reattachment macro preserves colors and display settings when replacing view proxies.

Remaining design priorities, in order:

1. Establish payload, speed, duty cycle, print material/orientation, and the actual motor gear ratio. Size the shoulder drive against the gravity moments of both links, payload, and the moving drive hardware; the supplied dimensional model alone cannot establish capacity.
2. Resolve physical shaft retention and bearing fits. Current plain printed bores/journals, simplified shanks, and omitted nuts/heads do not establish preload, wear, backlash, or tool access. A bearing/bushing revision should follow selection of actual hardware rather than guessed dimensions.
3. Validate clamp grip, belt meshing, pulley shaft engagement, tension travel, and encoder alignment on fit samples. Confirm the actual PCB hole pattern and magnet before printing all encoder parts.
4. Add wiring strain relief and a cable route after defining connectors and wire bend requirements. Check the table/workspace and cable envelope across the intended motion range.

The revised assembly is checked at the default pose and the same 35 sampled poses below. These checks cover modeled solids at nominal tension and encoder settings; they exclude omitted hardware, clamp deformation, cable motion, and continuous sweeps. The generated verification report includes before/after volumes.

`output/verification.json` records solid validity, pairwise intersection checks at the default pose, and 35 sampled poses: shoulder 0/11.25/22.5/35/45/67.5/90 degrees and elbow -90/-45/0/45/90 degrees. All reported intersections must be empty before delivery. Sampling is not proof of a continuous collision-free sweep or physical load capacity. Some poses can put the tool below the mounting plane outside the base footprint; consider the surrounding table/workspace before operating.

The README's 190 mm reach is the sum of link lengths; tool and motor offsets affect the full collision envelope. The model is a printable prototype requiring belt fit, fastener, retention, strength and motor-load checks on actual hardware before operation.
