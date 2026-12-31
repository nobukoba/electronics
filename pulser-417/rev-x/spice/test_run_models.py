"""Network-free tests. Run python spice/test_run_models.py."""
from contextlib import redirect_stdout
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import run_models as run


class DownloadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.file = self.folder / 'dummy.cir'
        self.spec = (self.file.name, '', hashlib.sha256(b'test').hexdigest(), 'https://example.invalid/test.zip')

    def archive(self, data):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as z:
            z.writestr('extra.txt', b'ignored')
            z.writestr(self.file.name, data)
        return buf.getvalue()

    @patch('run_models.get')
    def test_download_once(self, get):
        get.return_value = self.archive(b'test')
        for offline in (False, False, True):
            run.obtain(self.folder, self.spec, offline)
        get.assert_called_once()
        self.assertEqual(list(self.folder.iterdir()), [self.file])
        self.assertEqual(self.file.read_bytes(), b'test')

    @patch('run_models.get')
    def test_bad_download(self, get):
        get.return_value = self.archive(b'changed')
        with self.assertRaises(ValueError):
            run.obtain(self.folder, self.spec, False)
        self.assertFalse(self.file.exists())

    @patch('run_models.get')
    def test_missing_offline_and_modified_cache(self, get):
        with self.assertRaises(ValueError):
            run.obtain(self.folder, self.spec, True)
        self.file.write_bytes(b'custom')
        with self.assertRaises(ValueError):
            run.obtain(self.folder, self.spec, False)
        self.assertEqual(self.file.read_bytes(), b'custom')
        get.assert_not_called()

    @patch('builtins.input', return_value='no')
    @patch('run_models.get')
    def test_decline(self, get, prompt):
        get.side_effect = [b"cautionFrame.jsp?DCid=21&lang=en name='agreement' value='56044' name='downloadBtn' name='consent'", b'test terms ' * 50]
        with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            run.toshiba(None)
        prompt.assert_called_once()
        self.assertEqual(get.call_count, 2)


if __name__ == '__main__':
    unittest.main()
