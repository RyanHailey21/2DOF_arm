# 2-DOF arm and receiver optical fixture

Start with **[the build guide](docs/BUILD_GUIDE.md)** for what to print, buy,
assemble and test. It also lists the remaining PCB sourcing work.

The current first-article package covers **receiver PCB R1 and separate optical
fixture R2**. Mechanical parts have purchase or make routes. PCB substitutions,
physical electrical/optical tests and moving-arm integration remain unfinished.

| Need | File |
| --- | --- |
| Build order and readiness | [Build guide](docs/BUILD_GUIDE.md) |
| Detailed fixture assembly and print settings | [Assembly instructions](output/optics_bench/ASSEMBLY.txt) |
| Hardware quantities, products and printable files | [Hardware BOM](output/optics_bench/Hardware-BOM.csv) |
| Pack quantities and supplier alternatives | [Hardware purchasing](output/optics_bench/Hardware-Purchasing.csv) |
| PCB products and candidate replacements | [PCB purchasing BOM](output/optics_bench/BOM-purchasing.csv) |
| Implemented arm geometry and fabrication limits | [CAD notes](CAD_NOTES.md) |
| Commands and source ownership | [Development guide](docs/DEVELOPMENT.md) |
| Agent rules and user preferences | [AGENTS.md](AGENTS.md) |

Amazon is preferred for ordinary hardware. Buy one shared fastener kit, not one
per fastener row. The selected lens is now the affordable Eisco Amazon option. See the build
guide before printing its final clamp; CAD still uses the prior lens reference.

## CAD and source

`output/2DOF_Belt_Arm.FCStd` and `output/optics_bench/ReceiverOpticsBench.FCStd`
are the current native models. The corresponding STEP files are assemblies for
CAD exchange; slice individual files in the appropriate `stl/` directory.
Use `BuildArm.FCMacro` or `OpenOpticsBench.FCMacro` to attach parameter proxies
when reopening saved models. See the development guide before rebuilding.

Arm geometry lives in `parts/`, `cad_config.py` and `arm_model.py`; build/export
entry points remain at their original paths. `optics_bench.py` owns fixture
geometry. The separate EasyEDA project lives at
`C:/Users/ryanh/Desktop/neuromorphic_IR_sensor` and has its own `AGENTS.md`.

## Package maintenance

```powershell
python tools/package_receiver.py --check
python tools/package_receiver.py
python -m unittest discover -s tests -v
```

Packaging preserves reviewed BOM selections and design status. It checks saved
evidence, not live CAD/DRC. Current archives remain at their established paths.
Historical specifications, one-off scripts and superseded models are indexed in
[archive/2026-10-10-cleanup/manifest.json](archive/2026-10-10-cleanup/manifest.json).
