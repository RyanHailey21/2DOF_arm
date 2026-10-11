"""Validate and package reviewed receiver/fixture files without changing design state."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_FILES = (
    'ReceiverOpticsBench.FCStd', 'ReceiverOpticsBench.step',
    'ReceiverPopulatedAssembly.FCStd', 'populated-assembly.png', 'preview.png',
    'ASSEMBLY.txt', 'verification.json', 'pcba_clearance.json', 'bom.json',
    'measurement_template.csv', 'LensCushion.dxf', 'PURCHASING.txt',
    'Hardware-BOM.csv', 'Hardware-Purchasing.csv', 'PCBParts-stock-check.json',
)
PCB_FILES = (
    'BUILD_README.txt', 'BOM-assembly.csv', 'BOM-purchasing.csv', 'CPL-SMD.csv',
    'Through-hole-assembly.csv', 'Receiver-R1-Gerbers.zip', 'ReceiverPCBA.step',
    'REVIEW_NOTES.txt', 'SOURCING_AUDIT.txt',
)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate(fixture: Path, package: Path) -> None:
    """Check saved evidence and cross-file identities, never infer a live CAD pass."""
    for folder, names in ((fixture, FIXTURE_FILES), (package, PCB_FILES)):
        for name in names:
            require((folder / name).is_file(), f'Missing required file: {folder / name}')
    report = json.loads((fixture / 'verification.json').read_text())
    require(not report['invalid'] and not report['collisions'], 'Fixture geometry failed')
    require(bool(report['contacts']), 'Missing fixture contact evidence')
    require(all(c['distance_mm'] <= 1e-5 for c in report['contacts']), 'Fixture contact failed')
    extremes = report.get('detector_height_extremes', [])
    require(len(extremes) == 2, 'Missing detector-height extreme evidence')
    require(all(not r['invalid'] and not r['collisions'] and not r['contact_failures']
                for r in extremes), 'Detector-height extreme failed')
    meshes = report['print_meshes']
    require(len(meshes) == 9 and all(m['watertight'] for m in meshes), 'Invalid print mesh report')
    expected = {m['file'] for m in meshes}
    require(expected == {p.name for p in (fixture / 'stl').glob('*.stl')}, 'STL set differs from report')
    clearance = json.loads((fixture / 'pcba_clearance.json').read_text())
    require(len(clearance) == 3 and all(not r['collisions'] for r in clearance), 'PCBA clearance failed')
    shapes = json.loads((fixture / 'bom.json').read_text())
    names = {r['name'] for r in shapes}
    require(len(shapes) == report['feature_count'] == 80, 'R2 feature count differs')
    require({'LensCushion1', 'LensCushion2', 'LensCushion3'} <= names
            and 'LensGasket' not in names, 'Wrong lens retention revision')
    bom = read_csv(package / 'BOM-assembly.csv')
    buying = read_csv(package / 'BOM-purchasing.csv')
    require(len(bom) == len(buying) == 16, 'PCB BOM row count differs')
    references = [ref for row in bom for ref in row['Designator'].split(',')]
    require(len(references) == len(set(references)) == 330, 'PCB designators missing or duplicated')
    require(all(int(r['Quantity']) == len(r['Designator'].split(',')) for r in bom), 'PCB quantities differ')
    fields = ('Designator', 'Quantity', 'LCSC Part #', 'Manufacturer Part', 'Footprint', 'Comment')
    identity = lambda rows: sorted(tuple(r[k] for k in fields) for r in rows)
    require(identity(bom) == identity(buying), 'Purchasing BOM changed the native population')
    hardware = read_csv(fixture / 'Hardware-BOM.csv')
    require(len(hardware) == 15 and all(r['Product / file link'] for r in hardware), 'Hardware links missing')
    for row in hardware:
        link = row['Product / file link']
        if not link.startswith('https://'):
            require((fixture / link).is_file(), f'Broken hardware build link: {link}')


def file_manifest(folder: Path) -> dict:
    return {
        p.relative_to(folder).as_posix(): {
            'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
        }
        for p in sorted(folder.rglob('*'))
        if p.is_file() and p.name != 'SHA256-manifest.json'
    }


def verify_archive(path: Path) -> None:
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, f'ZIP checksum failure: {path}')
        manifest = json.loads(archive.read('SHA256-manifest.json'))
        require(set(archive.namelist()) == set(manifest) | {'SHA256-manifest.json'}, 'ZIP file set differs')
        for name, record in manifest.items():
            data = archive.read(name)
            require(len(data) == record['bytes'] and hashlib.sha256(data).hexdigest() == record['sha256'],
                    f'ZIP manifest mismatch: {name}')


def write_archive(folder: Path, destination: Path) -> None:
    manifest = file_manifest(folder)
    (folder / 'SHA256-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    # Replace the deliverable only after the completed temporary ZIP passes checks.
    handle, temporary = tempfile.mkstemp(suffix='.zip', dir=destination.parent)
    import os
    os.close(handle)
    temporary = Path(temporary)
    try:
        with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED) as archive:
            for p in sorted(folder.rglob('*')):
                if p.is_file():
                    archive.write(p, p.relative_to(folder))
        verify_archive(temporary)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def package_files(root: Path, sensor_root: Path, check_only: bool = False) -> None:
    fixture = root / 'output/optics_bench'
    package = sensor_root / 'fabrication/receiver-optics-R2'
    validate(fixture, package)
    if check_only:
        print('Saved R2 geometry evidence, print files, hardware links and PCB BOM identities checked.')
        return
    destination = package / 'OpticalFixture'
    destination.mkdir(exist_ok=True)
    for name in FIXTURE_FILES:
        shutil.copy2(fixture / name, destination / name)
    shutil.copytree(fixture / 'stl', destination / 'stl', dirs_exist_ok=True)
    shutil.copy2(root / 'optics_bench.py', destination / 'optics_bench.py')
    shutil.copy2(root / 'tools/OpenReceiver.FCMacro', destination / 'OpenReceiver.FCMacro')
    # Preserve the reviewed BOM; change only the portable PCBA reference.
    path = destination / 'Hardware-BOM.csv'
    path.write_text(path.read_text(encoding='utf-8-sig').replace('"BOM-purchasing.csv"', '"../BOM-purchasing.csv"'), encoding='utf-8-sig')
    path = destination / 'ASSEMBLY.txt'
    path.write_text(path.read_text().replace('../../OpenOpticsBench.FCMacro',
                    'OpenReceiver.FCMacro (choose the adjacent ReceiverOpticsBench.FCStd)')
                    .replace('../../optics_bench.py', 'optics_bench.py'), encoding='utf-8')
    for name in ('Hardware-Purchasing.csv', 'PURCHASING.txt', 'PCBParts-stock-check.json'):
        shutil.copy2(fixture / name, package / name)
    shutil.copy2(fixture / 'pcba_clearance.json', package / 'pcba-fixture-clearance.json')
    shutil.copy2(root / 'tools/package_receiver.py', package / 'package_receiver.py.txt')
    write_archive(package, package.parent / 'Receiver-Optics-R2-FirstArticle.zip')
    # The standalone print ZIP must resolve its PCB buying reference too.
    with tempfile.TemporaryDirectory(prefix='receiver-print-') as temporary:
        stage = Path(temporary)
        shutil.copytree(destination, stage / 'OpticalFixture')
        shutil.copy2(package / 'BOM-purchasing.csv', stage / 'BOM-purchasing.csv')
        write_archive(stage, fixture / 'OpticsBench_PrintPack.zip')
    print('Updated combined R2 package and standalone print ZIP; both manifests verified.')


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sensor-root', type=Path, default=Path.home() / 'Desktop/neuromorphic_IR_sensor')
    parser.add_argument('--check', action='store_true', help='Read-only validation of saved inputs')
    args = parser.parse_args(argv)
    package_files(ROOT, args.sensor_root.resolve(), args.check)


if __name__ == '__main__':
    main()
