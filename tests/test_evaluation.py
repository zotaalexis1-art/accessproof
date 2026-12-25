import json,tempfile,unittest
from pathlib import Path
from accessproof.evaluation import score

class EvaluationTests(unittest.TestCase):
    def test_smoke(self):
        r=score(Path(__file__).resolve().parent.parent/"examples/evaluation.json")
        self.assertEqual(r["metrics"]["true_positive"],1)
        self.assertEqual(r["metrics"]["true_negative"],1)
        self.assertEqual(r["metrics"]["precision"],1)
        self.assertEqual(len(r["results"][0]["source_sha256"]),64)
    def test_paths_and_labels(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.json"
            row={"id":"a","category":"clean","expected_pass":"true","source":"../source.json","output":"out.html","license":"MIT","provenance":"test","label_method":"test"}
            for expected in ("true",True):
                row["expected_pass"]=expected
                p.write_text(json.dumps({"schema_version":1,"cases":[row]}))
                with self.assertRaises(ValueError): score(p)
