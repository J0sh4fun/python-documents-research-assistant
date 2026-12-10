import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from rag_project.python_docs import snapshot


GENERIC_ARCHIVE = "https://docs.python.org/3.14/archives/python-3.14-docs-html.zip"
RELEASE_ARCHIVE = "https://www.python.org/ftp/python/doc/3.14.11/python-3.14.11-docs-html.zip"
TEMPLATE = Path(__file__).parent / "fixtures/python_docs/module.html"


class SnapshotTest(unittest.TestCase):
    def test_incorrect_module_preserves_previous_snapshot(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            listing = root / "download.html"
            listing.write_text(template.replace("</body>",
                '<a href="archives/python-3.14-docs-html.zip">ZIP</a></body>'), encoding="utf-8")
            package = root / "source.zip"

            def download(url, timeout):
                return {snapshot.DOWNLOAD: listing, GENERIC_ARCHIVE: package}[url].open("rb")

            with patch.object(snapshot, "urlopen", download):
                for valid in (True, False):
                    with ZipFile(package, "w") as bundle:
                        for module in snapshot.MODULES:
                            label = "os" if module == "csv" and not valid else module
                            bundle.writestr(f"library/{module}.html", template.replace("MODULE", label))
                    if valid:
                        manifest = snapshot.collect(root / "snapshots")
                        original = manifest.read_bytes()
                    else:
                        with self.assertRaisesRegex(ValueError, "csv"):
                            snapshot.collect(root / "snapshots")
                self.assertEqual(list((root / "snapshots").iterdir()), [manifest.parent])
                self.assertEqual(manifest.read_bytes(), original)
                for module, path in json.loads(original)["modules"].items():
                    self.assertEqual((manifest.parent / path).read_text(encoding="utf-8"),
                                     template.replace("MODULE", module))

    def test_version_mismatch_falls_back_to_verified_release_archive(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        listing = template.replace("3.14.10", "3.14.11").replace(
            "</body>", f'<a href="{GENERIC_ARCHIVE}">ZIP</a></body>',
        ).encode()

        def zip_bytes(version, *, wrong_module=False):
            data = BytesIO()
            with ZipFile(data, "w") as bundle:
                for module in snapshot.MODULES:
                    label = "os" if wrong_module and module == "csv" else module
                    page = template.replace("3.14.10", version).replace("MODULE", label)
                    bundle.writestr(f"library/{module}.html", page)
            return data.getvalue()

        stale = zip_bytes("3.14.10")
        for wrong_module in (False, True):
            with self.subTest(wrong_release_module=wrong_module), TemporaryDirectory() as tmp:
                root = Path(tmp)
                release = zip_bytes("3.14.11", wrong_module=wrong_module)
                responses = {snapshot.DOWNLOAD: listing, GENERIC_ARCHIVE: stale, RELEASE_ARCHIVE: release}
                with patch.object(snapshot, "urlopen", side_effect=lambda url, timeout: BytesIO(responses[url])) as fetch:
                    if wrong_module:
                        with self.assertRaisesRegex(ValueError, "csv"):
                            snapshot.collect(root)
                        self.assertEqual(list(root.iterdir()), [])
                    else:
                        manifest = snapshot.collect(root)
                        metadata = json.loads(manifest.read_text(encoding="utf-8"))
                        self.assertEqual((metadata["python_version"], metadata["source_url"]),
                                         ("3.14.11", RELEASE_ARCHIVE))
                        self.assertEqual((manifest.parent / metadata["archive"]).read_bytes(), release)
                self.assertEqual([call.args[0] for call in fetch.call_args_list],
                                 [snapshot.DOWNLOAD, GENERIC_ARCHIVE, RELEASE_ARCHIVE])
