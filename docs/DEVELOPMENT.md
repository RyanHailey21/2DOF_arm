# Development and package maintenance

## Source ownership

- `cad_config.py`, `arm_model.py`, `parts/`, `build_arm.py`, `export_arm.py` and
  `verification/` generate and check the arm. `BuildArm.FCMacro` reattaches saved
  parameter proxies. Keep these module names/paths stable.
- `optics_bench.py` generates the optical fixture. `OpenOpticsBench.FCMacro`
  opens its saved model and attaches its parameter proxy. Inspect existing open
  documents before rebuilding; a rebuild is not a documentation update.
- The current reviewed `output/optics_bench/Hardware-BOM.csv` and
  `Hardware-Purchasing.csv` own mechanical quantities and sourcing choices.
- The sibling sensor project owns circuit models, native EasyEDA data and PCB
  fabrication/assembly files. Read its `AGENTS.md` before changing those files.
- `archive/` retains superseded specifications, one-off scripts and CAD snapshots.
  Archived scripts are evidence, not active commands. Do not replay their old
  temporary export IDs, hardcoded stock values or release-status writes.

## Package commands

From this repository, with Python 3.10+:

```powershell
python tools/package_receiver.py --check
python tools/package_receiver.py
python -m unittest discover -s tests -v
```

The sensor location defaults to `~/Desktop/neuromorphic_IR_sensor`. Override it
with `--sensor-root PATH`. `--check` reads and validates existing files without
writing. Packaging copies the reviewed fixture into the existing R2 working
package, refreshes the portable hardware links, and writes hash-verified ZIPs.
It does not query stock, regenerate CAD, edit the PCB, approve substitutions,
or change `WORK_STATUS.json`/production requirements. A check verifies recorded
reports and package structure; it is not a fresh CAD or native DRC run.

`finalize_receiver_package.py` remains a compatibility entry point for the same
command. New automation should invoke `tools/package_receiver.py` directly.
The old capture and sourcing scripts are archived because they used temporary
session files or overwrote newer BOM selections.

## Verification appropriate to a change

- Documentation cleanup: verify links, package consistency and preservation of
  source/native artifacts. Do not reroute or regenerate geometry.
- Packaging changes: run the unit tests plus `--check`, then verify both ZIPs.
- Geometry changes: use FreeCAD MCP, regenerate affected STEP/STL exports, and
  check valid solids, contacts/intersections, mesh closure and populated-PCB fit.
- Electrical changes: use the sensor repository's canonical/native workflow,
  settled native DRC and pad/net/package checks. Purchasing candidates remain
  separate until incorporated into that reviewed population.

No generated archive is proof of bench performance. Update the build guide only
when new evidence changes readiness; do not silently remove physical acceptance.
