# 2-DOF Belt-Driven Robotic Arm (GA12-N20) — Project Specification & Guide

> **Prototype in active development.** The current FreeCAD assembly, STEP model, printable STL parts, and verification report are in [`output/`](output/). Read [`CAD_NOTES.md`](CAD_NOTES.md) for the implemented design, printing guidance, and remaining limitations. The motor drawing takes precedence over motor dimensions below: the modeled gearbox is 9 mm long. The revised elbow drive uses a shoulder-side removable motor carrier and a 228 mm belt. The sections below preserve the original specification and may differ from the current implementation.

![Current arm assembly](output/arm_preview.png)

The current assembly includes encoder mounting spacers and fasteners, recessed pulley coupling screws, captive motor-clamp nuts, replaceable bushings, and retained pivot pins. See the installed assembly section in [CAD_NOTES.md](CAD_NOTES.md), the [hardware list](output/hardware_bom.json), and the [encoder detail](output/encoder_assembly_detail.png). The magnet-to-chip air gap is intentional. Custom pins/bushings and printer fits still require manufacturing validation.

## 1. Project Goal & Overview
Design and model a fully 3D-printable, 2-Degree-of-Freedom (2-DOF) planar robotic arm (Shoulder + Elbow) driven by mini DC gearmotors and timing belts in **FreeCAD 1.1**.

* **Joint 1 (Shoulder)**: Rotates Link 1 (Upper Arm) relative to a stationary grounded Base Stand.
* **Joint 2 (Elbow)**: Rotates Link 2 (Forearm) relative to Link 1.
* **Drive Mechanism**: GA12-N20 geared mini DC motors driving GT2 (2T) timing belts for smooth, backlash-reduced motion.
* **Fabrication Method**: FDM 3D printing (PLA+ / PETG / ABS) with standard metric fasteners (M3, M4, M5).

---

## 2. Key Dimensional & Kinematic Specifications
* **Link 1 (Upper Arm Length)**: $L_1 = 100.0\text{ mm}$ (Shoulder pivot axis to Elbow pivot axis).
* **Link 2 (Forearm Length)**: $L_2 = 90.0\text{ mm}$ (Elbow pivot axis to Tool Flange face).
* **Total Reach**: $L_{\text{reach}} = 190.0\text{ mm}$ (planar reach envelope $> 1130\text{ cm}^2$).
* **Shoulder Axis Height**: $Z = 65.0\text{ mm}$ above base mounting plane.
* **Tool Flange**: $\varnothing 26.0\text{ mm}$ circular face with $4\times\text{M3}$ threaded/pass-through holes on an $18.0\text{ mm}$ Pitch Circle Diameter (PCD) and a $\varnothing 6.0\text{ mm}$ center pilot register.

---

## 3. Actuator & Transmission Specifications
### GA12-N20 Mini Geared DC Motors
* **Datasheet PDF**: Refer to [`GA12-N20_Motor_Datasheet.pdf`](file:///c:/Users/ryanh/2DOF_arm/GA12-N20_Motor_Datasheet.pdf) in this directory for complete torque curves and manufacturer drawings.
* **Gearbox Dimensions**: $12.0\text{ mm}$ Wide $\times 10.0\text{ mm}$ High $\times 15.0\text{ mm}$ Long.
* **Output Shaft**: $\varnothing 3.0\text{ mm}$ D-shaft, $10.0\text{ mm}$ length ($0.5\text{ mm}$ flat depth $\implies 2.5\text{ mm}$ across flat).
* **Motor Can**: Cylindrical $12.0\text{ mm}$ diameter $\times 15.0\text{ mm}$ length.
* **Face Mounting**: $2\times\text{M1.6}$ threaded holes spaced $9.0\text{ mm}$ apart (or clamp saddle mount over the $12\times 10\text{ mm}$ body).
* **Shoulder Motor (Motor 1)**: Grounded on Base Stand with slotted belt tensioning.
* **Elbow Motor (Motor 2)**: Mounted on Link 1 (Upper Arm) with slotted belt tensioning.

### 2T / GT2 Timing Belt Drives
* **Belt Pitch**: $2.0\text{ mm}$ (GT2), nominal width $6.0\text{ mm}$.
* **Motor Pinions**: $16\text{ teeth}$ ($D_{\text{pitch}} \approx 10.19\text{ mm}$), $\varnothing 3.0\text{ mm}$ D-bore with M3 set-screw collar.
* **Joint Driven Pulleys**: $48\text{ teeth}$ ($D_{\text{pitch}} \approx 30.56\text{ mm}$), $\varnothing 5.0\text{ mm}$ pivot bore with $4\times\text{M3}$ bolt circle.
* **Reduction Ratio**: $48 / 16 = 3.0 : 1$ per joint.
* **Center Distances**:
  * Shoulder drive: $C_{\text{shoulder}} \approx 45.0\text{ mm}$ (approx. GT2-158 or GT2-160 belt).
  * Elbow drive: $C_{\text{elbow}} \approx 55.0\text{ mm}$ (approx. GT2-176 or GT2-180 belt).
  * Provide $\pm 3.5\text{ mm}$ to $5.0\text{ mm}$ slotted adjustment for belt tensioning.

---

## 4. Architectural Rules & Lessons Learned (Avoid Previous Mistakes)

1. **Zero Interference Rule**:
   * No unintended static or dynamic boolean intersections are allowed. Clamped interfaces must contact their washers/spacers; rotating interfaces require deliberate running clearance and endplay. Do not leave arbitrary gaps in a fastened stack. Threads and press-fit deformation are omitted from the installed nominal hardware envelopes.
   * Pulleys and belts MUST be coplanar: The center plane of the motor pinion teeth must match the driven pulley teeth ($0.00\text{ mm}$ offset).
   * Motor Pinion Hub Collars: The set-screw collar on a 16T pinion sits adjacent to the gearbox face. Leave a minimum $1.5\text{ mm} - 2.0\text{ mm}$ air gap between the collar and the motor gearbox face. Do not push the pinion into the motor body!
2. **Double-Shear Joint Pulleys & Axial Stacks**:
   * **Shoulder Joint**: Twin upright towers on the Base Stand (e.g. inside span $40.0\text{ mm}$). Stack between towers must strictly sum to the span (e.g. Left Spacer + Upper Arm Hub + Clearance Ring + 48T Pulley + Right Spacer).
   * **Elbow Joint**: Clevis fork on the Upper Arm (e.g. inside span $24.0\text{ mm}$). When cutting the clevis slot, ensure the beam throat is fully cleared so the forearm can rotate through its range without collision.
3. **FreeCAD 1.1 Assembly Guidelines**:
   * If creating a native FreeCAD 1.1 Assembly (`Assembly::AssemblyObject` with `Assembly::JointGroup`):
     * Grounded joint: `JointObject.GroundedJoint(j_ground, base_obj)`.
     * Revolute joints (`JointObject.Joint(j, 1)`): **CRITICAL**: Do NOT leave `Reference1` and `Reference2` empty/None! FreeCAD's internal `migrationScript4` will crash with `'NoneType' object is not subscriptable`.
     * References must be passed as `PropertyXLinkSub` tuples with circular edge sub-elements: `(part_obj, ['EdgeN', 'EdgeN'])`.
4. **Modular Code Organization**:
   * Avoid giant monolithic scripts. Keep parts isolated in dedicated modules:
     * `cad_config.py` (dimensional constants and axial intervals).
     * `parts/` (base stand, upper arm, forearm, pulleys, motor/clamp).
     * `verification/` (pre-checks for spatial budgets, post-checks for boolean intersections).

---

## 5. FreeCAD MCP Environment Setup
* **FreeCAD GUI RPC Server**: Runs on `http://127.0.0.1:9875`.
* **Headless Binary**: `C:\Users\ryanh\AppData\Local\Programs\FreeCAD 1.1\bin\freecadcmd.exe`.
* **Windows IPv6 Loopback Trap**: On Windows 11, `localhost` resolves to `[::1]` (IPv6). The FreeCAD server only binds to IPv4 (`127.0.0.1`). MCP clients must specify `--host 127.0.0.1`.
* **Verified Client Configs**:
  * **Claude Desktop**: `C:\Users\ryanh\AppData\Roaming\Claude\claude_desktop_config.json`
  * **Claude Code**: `C:\Users\ryanh\.claude.json`
  * **OpenAI Codex**: `C:\Users\ryanh\.codex\config.toml`
  * All configurations are now configured with `["freecad-mcp", "--host", "127.0.0.1", "--freecadcmd", "..."]`.
