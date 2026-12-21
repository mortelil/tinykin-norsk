"""The public build must reject stale or altered translation payloads."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('tinykin_package', PROJECT/'installer/package.py')
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)

class PrebuiltTests(unittest.TestCase):
    def test_checked_release_payload(self):
        folder, known = pkg.checked_plugin()
        self.assertEqual(known['steam_build'], '10185644')
        self.assertEqual(len((folder/'nb.tsv').read_text(encoding='utf-8').splitlines()), 3455)

    def test_stale_source_text_and_binary_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ('nb', 'mod', 'installer/prebuilt'):
                shutil.copytree(PROJECT/folder, root/folder)
            for name in ('prebuilt.lock.json', 'game-build.json'):
                shutil.copyfile(PROJECT/'installer'/name, root/'installer'/name)
            with patch.object(pkg, 'ROOT', root/'installer'), patch.object(pkg, 'PROJECT', root):
                for rel in ('mod/Norsk.cs', 'nb/a.json', 'installer/prebuilt/TinykinNorsk.dll'):
                    path = root/rel
                    original = path.read_bytes()
                    if rel.endswith('.json'):
                        data = json.loads(original)
                        data[next(iter(data))] += ' endret'
                        path.write_text(json.dumps(data), encoding='utf-8')
                    else:
                        path.write_bytes(original+b'changed')
                    with self.subTest(rel=rel), self.assertRaises(ValueError):
                        pkg.checked_plugin()
                    path.write_bytes(original)
