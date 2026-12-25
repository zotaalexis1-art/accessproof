"""Score an externally labeled corpus of stored document transformations."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from .core import verify

def _read(root, relative):
    if not isinstance(relative,str) or not relative:
        raise ValueError("Corpus paths must be nonempty relative strings")
    candidate=(root/relative).resolve()
    if not candidate.is_relative_to(root) or Path(relative).is_absolute():
        raise ValueError("Corpus path escapes manifest directory")
    blob=candidate.read_bytes()
    return blob.decode("utf-8"),hashlib.sha256(blob).hexdigest()

def score(manifest_path):
    path=Path(manifest_path).resolve()
    root=path.parent
    manifest=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(manifest,dict) or manifest.get("schema_version")!=1:
        raise ValueError("Expected corpus manifest schema_version 1")
    cases=manifest.get("cases")
    if not isinstance(cases,list) or not cases:
        raise ValueError("Corpus cases must be a nonempty list")
    ids=set(); groups={}; totals=Counter(); rows=[]
    for item in cases:
        if not isinstance(item,dict): raise ValueError("Invalid case object")
        id=item.get("id"); category=item.get("category")
        if not isinstance(id,str) or not id or id in ids:
            raise ValueError("Case IDs must be unique nonempty strings")
        ids.add(id)
        if not isinstance(category,str) or not category:
            raise ValueError("Case category is required")
        if type(item.get("expected_pass")) is not bool:
            raise ValueError("expected_pass must be a boolean independent reference label")
        for key in ("provenance","license","label_method"):
            if not isinstance(item.get(key),str) or not item[key].strip():
                raise ValueError(f"Case {id} requires {key}")
        s,shash=_read(root,item.get("source"))
        h,hhash=_read(root,item.get("output"))
        report=verify(json.loads(s),h)
        predicted=report["passed"]; expected=item["expected_pass"]
        outcome="true_negative" if expected and predicted else "false_positive" if expected else "false_negative" if predicted else "true_positive"
        totals[outcome]+=1
        groups.setdefault(category,Counter())[outcome]+=1
        rows.append({"id":id,"category":category,"source_sha256":shash,"output_sha256":hhash,
                     "expected_pass":expected,"observed_pass":predicted,"outcome":outcome,
                     "issue_codes":[x["code"] for x in report["issues"]]})
    keys=("true_positive","true_negative","false_positive","false_negative")
    def metrics(c):
        tp,tn,fp,fn=(c[k] for k in keys)
        return {**{k:c[k] for k in keys},"accuracy":(tp+tn)/(tp+tn+fp+fn),
                "precision":tp/(tp+fp) if tp+fp else None,"recall":tp/(tp+fn) if tp+fn else None}
    return {"schema_version":1,"dataset":manifest.get("dataset","unnamed"),"cases":len(rows),
            "label_scope":manifest.get("label_scope","unspecified"),
            "metrics":metrics(totals),"categories":{k:metrics(v) for k,v in groups.items()},"results":rows,
            "limitations":"Label provenance is declared by dataset authors, not authenticated by AccessProof. Metrics are only valid for the supplied corpus and label method. Positive means a fidelity violation."}
