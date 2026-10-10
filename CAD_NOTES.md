# FreeCAD model and printing notes

Open `output/2DOF_Belt_Arm.FCStd` in FreeCAD 1.1. The finished assembly is also left open in the GUI. Run `BuildArm.FCMacro` before editing parameters in a new FreeCAD session; it loads the local Python geometry modules and reattaches parametric features. It preserves the existing model and its parameter edits. Without the macro, saved shapes can still be viewed and exported.

`output/stl/` contains individual, bed-oriented printable solids, with a mesh manifest. Four shoulder coupling spacers are exported separately. These files preserve the nominal pulley tooth geometry and still require the fit-coupon check described below. `output/2DOF_Belt_Arm.step` is the complete posed assembly for CAD interchange. The STL files need regeneration after changing dimensions; `export_arm.export_print_parts(doc, project_folder)` regenerates them in FreeCAD.

Select **Design parameters / pose (degrees)** to change ShoulderAngle or ElbowAngle. Geometry rebuilds on recompute. Pose values are degrees measured from +X toward +Z; elbow angle is relative to the upper arm. The native Assembly contains one grounded component and two revolute joints with populated circular-edge references. Use the parameter angles to pose this model; the belt reduction is geometric and is not a motor/differential simulation.

## Dimensions and sources

- Upper arm: 100 mm shoulder-to-elbow. Forearm: 90 mm elbow-to-tool-face. Shoulder axis: 65 mm above base.
- Tool flange: 26 mm diameter, 18 mm PCD with four 3.4 mm M3 clearance holes, 6 mm center pilot hole.
- Motor dimensions follow **page 2 of GA12-N20_Motor_Datasheet.pdf**, overriding the README: 12 x 10 x 9 mm gearbox, 15 mm long flattened motor can, 3 mm D-shaft with 10 mm exposed length from the 0.7 mm boss. Rounded can represented by a clipped 12 mm cylinder. Terminals and internal gears are omitted. The saddle uses a clamp, avoiding dependence on inconsistent front-hole orientation across drawings.
- Pivot hardware: nominal M5 shafts, 5.5 mm clearance bores. This is a simple low-speed plain-bore prototype; rolling bearings and calibrated backlash are not modeled.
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

The shoulder board is fixed to the base, and the elbow board is fixed to the upper arm. Each magnet rotates with the output link after the belt reduction. A hollow printed sleeve bolts to the driven pulley and passes around the fixed M5 shaft, through a 12.3 mm outboard journal bore. Its removable keyed insert holds the magnet. The journal has 0.15 mm nominal radial clearance; ream and check free movement after printing. Four M3 heat-set inserts in each sleeve flange use provisional 4.3 mm pilots for 4.6 mm OD x 3 mm inserts; verify against your actual inserts with a fit coupon. A radial M3 grub screw retains the keyed magnet insert. Bond the magnet into its pocket.

Magnet pockets default to **6 mm diameter x 2.5 mm thickness**, with 0.3 mm diametral clearance. Change `EncoderMagnetDiameter/Thickness` to suit your magnets. These defaults do not establish what the kit includes. The [ams OSRAM AS5600 datasheet](https://www.mouser.com/datasheet/3/5912/1/AS5600_DS000365_5_00.pdf) calls for a diametrically magnetized on-axis magnet. Tune the gap using magnetic-status/AGC readings, and center the rotational axis on the chip; the 6 mm reference magnet has a maximum 0.25 mm lateral displacement specification.

Print board plates with their flat rear face on the bed and stand-offs upward; sleeves flange-down; magnet inserts shank-down with a tapered cup transition. These orientations are included in the STL exports. Fixed brackets may need localized supports beneath their offset arms. Boards and magnets are reference geometry, excluded from print exports. Mount screws, spacers, heat-set inserts and grub screws are required hardware and are not fully modeled.

Both AS5600 devices use I2C address **0x36**. Use separate I2C buses, an I2C multiplexer, or separate analog/PWM inputs. Check the breakout's supply and pull-up wiring before connecting it.

## FDM fabrication

- Start with PETG or PLA+ for a bench prototype. Use 0.2 mm layers, at least 4 perimeters, and extra solid material around pivot and motor-mount holes. Do not interpret the nominal solid-volume model as an infill or strength analysis.
- Print the upper arm on its broad side. The far clevis cheek and transverse brace need localized supports. Print the carrier separately on its docking plate with localized support beneath the shelf. Base prints foot-down; forearm prints on a broad side with support under the flange; pulleys print flat on a flange. Clamp caps and saddle floors print flat.
- Ream/drill M3 pass holes to fit your printer and hardware. Use two M3 through bolts with washers and locking nuts to attach the carrier, two M3 clamp screws per motor, and two M3 bolts per tension carriage. Exact screw lengths depend on the chosen washers/nuts; check the CAD stacks before ordering.
- Clamp screw holes have at least 2 mm of side-wall material. Carriage bolts use a separate row so their holes do not merge with the clamp screw holes. Use 0.5 mm shim washers at the carrier docking gap.
- The pulleys contain nominal rounded GT2 grooves, not a certified Gates tooth profile. Print a small fit coupon and verify meshing with the actual belt before printing the complete mechanism. M3 grub-screw pilot holes are 2.5 mm; tap them or substitute purchased 16T pinions. Smooth belt envelopes omit belt teeth.
- M5 shafts and M3 pulley fasteners are simplified cylinders; heads, threads, retention nuts, motor wires, and motor-control electronics are not modeled. The four shoulder pulley stand-offs are separate solids within one feature.
- The left pivot washers are thin, 0.5 mm; purchased washers are preferable to printing these. Shaft retention and pulley coupling require real hardware during assembly.

## Verification and limits

`output/verification.json` records solid validity, pairwise intersection checks at the default pose, and 35 sampled poses: shoulder 0/11.25/22.5/35/45/67.5/90 degrees and elbow -90/-45/0/45/90 degrees. All reported intersections must be empty before delivery. Sampling is not proof of a continuous collision-free sweep or physical load capacity. Some poses can put the tool below the mounting plane outside the base footprint; consider the surrounding table/workspace before operating.

The README's 190 mm reach is the sum of link lengths; tool and motor offsets affect the full collision envelope. The model is a printable prototype requiring belt fit, fastener, retention, strength and motor-load checks on actual hardware before operation.
