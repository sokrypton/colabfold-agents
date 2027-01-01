from importlib.util import find_spec
from pathlib import Path
import shutil
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1] / "benchmarks"


class DecemberReferenceTest(unittest.TestCase):
    @unittest.skipUnless(find_spec("numpy"), "the reference reproduction requires NumPy")
    def test_recreate_all_tables_from_inputs(self):
        source = ROOT / "ob0-dec24"
        with TemporaryDirectory() as tmp:
            fresh = Path(tmp) / source.name
            fresh.mkdir()
            for name in ("reproduce.py", "openbind0_dockq_by_target.csv", "openbind0_sequences.zip"):
                shutil.copyfile(source / name, fresh / name)
            for name in ("ob0-dockq-c338-c340.csv", "ob0-sparse-replay/sxm/scores.csv"):
                dest = Path(tmp) / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, dest)

            run([sys.executable, "-B", str(fresh / "reproduce.py")], check=True, cwd=tmp)
            for name in ("by-type.csv", "task-mix.csv", "summary.csv", "shared.csv"):
                with self.subTest(name=name):
                    self.assertEqual((fresh / name).read_bytes(), (source / name).read_bytes())
