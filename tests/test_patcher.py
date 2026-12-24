import pathlib
import sys
import tempfile
import unittest
import zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from macho import safe_entries
from patch_muse import change, GATE_BEFORE, GATE_AFTER, META_BEFORE, META_AFTER

class PatcherTests(unittest.TestCase):
    def test_exact_instruction_guard(self):
        for before, after in ((GATE_BEFORE, GATE_AFTER), (META_BEFORE, META_AFTER)):
            b=bytearray(b'a'+before+b'z')
            self.assertEqual(change(b,1,before,after),b'a'+after+b'z')
            with self.assertRaises(ValueError): change(b,1,before,after)
    def test_reject_path_escape(self):
        with tempfile.TemporaryDirectory() as folder:
            path=pathlib.Path(folder)/'bad.zip'
            with zipfile.ZipFile(path,'w') as z: z.writestr('../escape',b'x')
            with zipfile.ZipFile(path) as z:
                with self.assertRaises(ValueError):safe_entries(z)

if __name__ == '__main__': unittest.main()
