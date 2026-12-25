import argparse
import json
import sys
from pathlib import Path
from .core import verify
from .fixtures import corpus, case

def benchmark():
    counts={}
    tp=tn=fp=fn=0
    for i,category,source,html in corpus():
        detected=not verify(source,html)["passed"]
        bad=category!="clean"
        tp+=int(detected and bad); tn+=int(not detected and not bad)
        fp+=int(detected and not bad); fn+=int(not detected and bad)
        counts.setdefault(category,{"cases":0,"correct":0})
        counts[category]["cases"]+=1
        counts[category]["correct"]+=int(detected==bad)
    return {"dataset":"synthetic-v1","cases":tp+tn+fp+fn,"true_positive":tp,"true_negative":tn,"false_positive":fp,"false_negative":fn,
            "accuracy":(tp+tn)/(tp+tn+fp+fn),"categories":counts,
            "limitations":"Synthetic known mutations generated in-project; no independent evaluation or real-world accuracy claim."}

def main():
    parser=argparse.ArgumentParser(prog="accessproof")
    sub=parser.add_subparsers(dest="command",required=True)
    v=sub.add_parser("verify"); v.add_argument("source",type=Path); v.add_argument("html",type=Path)
    b=sub.add_parser("benchmark"); b.add_argument("--output",type=Path)
    g=sub.add_parser("generate"); g.add_argument("directory",type=Path)
    pdf=sub.add_parser("extract-pdf"); pdf.add_argument("pdf",type=Path); pdf.add_argument("output",type=Path)
    demo=sub.add_parser("demo"); demo.add_argument("--port",type=int,default=8765)
    ev=sub.add_parser("evaluate"); ev.add_argument("manifest",type=Path); ev.add_argument("--output",type=Path)
    args=parser.parse_args()
    try:
        if args.command=="evaluate":
            from .evaluation import score
            output=json.dumps(score(args.manifest),indent=2)+"\n"
            if args.output: args.output.write_text(output,encoding="utf-8")
            print(output,end="")
            return 0
        if args.command=="extract-pdf":
            from .pdf_adapter import extract_pdf
            result=extract_pdf(args.pdf)
            args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
            print("Draft manifest saved. Independent review required before verification.")
            return 0
        if args.command=="demo":
            from .demo import serve
            serve(args.port)
            return 0
        if args.command=="verify":
            result=verify(json.loads(args.source.read_text(encoding="utf-8")),args.html.read_text(encoding="utf-8"))
            print(json.dumps(result,indent=2)); return 0 if result["passed"] else 1
        if args.command=="benchmark":
            result=benchmark()
            report=json.dumps(result,indent=2)+"\n"
            if args.output: args.output.write_text(report,encoding="utf-8")
            print(report,end=""); return int(bool(result["false_positive"] or result["false_negative"]))
        for i,category,source,html in corpus():
            dest=args.directory/f"{i:03}-{category}"; dest.mkdir(parents=True,exist_ok=True)
            (dest/"source.json").write_text(json.dumps(source,indent=2)+"\n",encoding="utf-8")
            (dest/"output.html").write_text(html,encoding="utf-8")
            (dest/"expected.json").write_text(json.dumps({"passed":category=="clean","category":category})+"\n",encoding="utf-8")
        print("Generated 120 synthetic document pairs.")
        return 0
    except (ValueError,OSError) as exc:
        print(f"Input error: {exc}",file=sys.stderr); return 2

if __name__=="__main__":
    sys.exit(main())
