import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location('package_receiver', Path(__file__).resolve().parents[1] / 'tools/package_receiver.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class PackageTests(unittest.TestCase):
    def test_missing_inputs_fail_without_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(ValueError, 'Missing required file'):
                package.package_files(root, root / 'sensor', True)
            self.assertEqual(list(root.iterdir()), [])

    def test_roundtrip_and_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'source'
            source.mkdir()
            (source / 'part.txt').write_text('reviewed dimensions')
            target = root / 'package.zip'
            package.write_archive(source, target)
            package.verify_archive(target)
            with zipfile.ZipFile(target) as archive:
                manifest = archive.read('SHA256-manifest.json')
            with zipfile.ZipFile(target, 'w') as archive:
                archive.writestr('SHA256-manifest.json', manifest)
                archive.writestr('part.txt', 'changed dimensions')
            with self.assertRaisesRegex(ValueError, 'manifest mismatch'):
                package.verify_archive(target)

    def test_unlisted_archive_entry_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'package.zip'
            with zipfile.ZipFile(target, 'w') as archive:
                archive.writestr('SHA256-manifest.json', json.dumps({}))
                archive.writestr('obsolete-gasket.stl', b'old geometry')
            with self.assertRaisesRegex(ValueError, 'file set differs'):
                package.verify_archive(target)


if __name__ == '__main__':
    unittest.main()
