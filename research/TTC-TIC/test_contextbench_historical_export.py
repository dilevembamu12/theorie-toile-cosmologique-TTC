import tempfile,unittest,subprocess
from pathlib import Path
from contextbench_historical_export import export
class Historical(unittest.TestCase):
    def test_history_and_special_entries(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);r=p/"repo";r.mkdir()
            def g(*a):return subprocess.check_output(["git","-C",str(r),*a]).decode().strip()
            g("init","-q");g("config","user.name","Fixture");g("config","user.email","fixture@example.invalid")
            (r/"a.py").write_text("old\n");(r/"link").symlink_to("a.py")
            g("add",".");g("commit","-qm","old");sha=g("rev-parse","HEAD")
            (r/"a.py").write_text("future\n");(r/"future.py").write_text("new\n");g("add",".");g("commit","-qm","future")
            a=export(r,sha,p/"a");b=export(r,sha,p/"b")
            self.assertEqual(a,b);self.assertEqual((p/"a/a.py").read_text(),"old\n")
            self.assertFalse((p/"a/future.py").exists());self.assertFalse((p/"a/.git").exists());self.assertFalse((p/"a/link").exists())
            self.assertEqual(next(x for x in a["entries"] if x["path"]=="link")["status"],"excluded_special_entry")
    def test_invalid_commit(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):export(Path(d),"HEAD",Path(d)/"out")
