# Project rules and preferences

Read `README.md`, `docs/BUILD_GUIDE.md` and `docs/DEVELOPMENT.md` first. Use
`CAD_NOTES.md` for the implemented arm, not the archived original specification.

## User preferences

- Prefer Amazon US for ordinary hardware and workshop supplies. The user has
  Prime; verify eligibility/delivery in their account rather than assuming it.
- Use specialist vendors when Amazon does not clearly specify a suitable part.
  Simple standard screws, printed spacers and hand-cut foam should not become
  artificial blockers. State dimensions and practical acceptance checks.
- Link purchased products to the BOM. Distinguish installed quantity from pack
  quantity, and identify shared kits so one kit is not ordered once per row.
- Finish authorized reversible work without repeatedly asking permission.
  Do not order parts, submit fabrication orders or contact suppliers without
  explicit authorization. Disclose affiliate links returned by connectors.
- The sensor should guide the arm toward an emitter at an arm-scale distance.
  The controller is a Tang Nano 20K. Do not invent an accuracy requirement.

## Scope and evidence

- Current first-article scope is receiver PCB R1 plus separate optical fixture
  R2. This is not a released moving-arm payload or a fully validated robot.
- Mechanical print/build files exist. PCB sourcing still has shortages and
  unapproved alternatives. Read the current purchasing BOM and build guide.
- Separate catalog existence, stock at check time, verified compatibility,
  fabrication-file readiness and physical validation. Never promote one into
  another. Record stock source/date; JLCPCB and LCSC inventory can differ.
- Use PCBParts `jlc_search` for candidates, `jlc_stock_check` for live JLCPCB
  inventory, EasyEDA search for native library parts, and manufacturer drawings
  for electrical/package compatibility. Empty search results are not proof of
  obsolescence. Marketplace name similarity does not approve a substitution.

## Editing and verification

- Use FreeCAD MCP for CAD/document edits. Preserve open documents and parameter
  edits. GUI/document writes belong on FreeCAD's GUI thread, not background code.
- Keep geometry source and exports consistent. Model real fastening stacks and
  deliberate gaps; check solids, contacts, collisions and closed print meshes.
  CAD checks do not establish foam force, printer fits, strength or optical response.
- For the sibling `Desktop/neuromorphic_IR_sensor` project, read its own
  `AGENTS.md`. Use EasyEDA MCP; never edit `.eprj2` directly. Circuit/native/BOM
  substitutions require a coherent update and the existing verification workflow.
- A timed-out mutation has an unknown outcome. Audit/resume it before replaying.
  A transport disconnect is not automatically rate limiting. Pace Amazon calls
  sequentially and report real connection failures without speculative diagnosis.
- Do not rebuild native CAD or reroute boards for documentation-only work.
- Keep native model entry points at their existing paths; saved FreeCAD proxies
  depend on Python module names. Preserve existing unrelated work and historical
  manufacturing evidence. Archive superseded artifacts with hashes, not deletion.
- Use `tools/package_receiver.py` to validate/package reviewed files. It must
  not rewrite purchasing selections, design requirements or release status.
- Run `python -m unittest discover -s tests -v` after packaging-tool changes.
  Geometry changes additionally require FreeCAD checks; PCB changes require the
  sensor repository's checks. No commit/push is implied by cleanup work.

## Affordability

- Optimize for an affordable working prototype: prefer suitable low-cost parts,
  existing supplies, shared hardware kits and inexpensive printed adaptations.
  Compare total delivered/pack cost, not only unit price. Premium brands/coatings
  are not mandatory without a demonstrated requirement. Preserve functional fit.
- The user selected Eisco PH0532CCV (Amazon B0FKHMTNPM), 50 mm diameter / 50 mm
  nominal focal length, for the optical prototype. Its thickness and IR response
  still need measurement. Existing R2 CAD depicts the previous Edmund reference;
  do not claim the Eisco fit is validated or guess replacement lens geometry.
