"""Compare trusted structured source records to annotated HTML output."""
from collections import Counter
from html.parser import HTMLParser
from decimal import Decimal, InvalidOperation
import re
import unicodedata

TYPES = {"heading", "text", "math", "chart"}
def norm(value):
    return " ".join(unicodedata.normalize("NFC", value).split())

class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.errors = []
        self.stack = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        void = tag in {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
        hidden = tag in {"script","style","template"} or "hidden" in a or a.get("aria-hidden") == "true"
        if hidden:
            self.hidden += 1
        block = None
        if "data-ap-id" in a:
            if self.hidden or any(x[1] is not None for x in self.stack):
                self.errors.append({"code":"invalid_annotation","id":a["data-ap-id"]})
            block = {"id":a["data-ap-id"],"tag":tag,"attrs":a,"text":[],"rows":[],"headers":[],"caption":[]}
            self.blocks.append(block)
        active = block or next((x[1] for x in reversed(self.stack) if x[1] is not None),None)
        if active and not self.hidden:
            if tag == "tr":
                active["rows"].append([])
            if tag in {"td","th"}:
                if not active["rows"]:
                    self.errors.append({"code":"invalid_table","id":active["id"]})
                else:
                    active["rows"][-1].append({"tag":tag,"scope":a.get("scope"),"text":[]})
        if void:
            if block:
                self.errors.append({"code":"invalid_annotation","id":block["id"]})
            self.hidden -= int(hidden)
        else:
            self.stack.append((tag,block,hidden))

    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0] == tag:
                for _,_,hidden in self.stack[i:]:
                    self.hidden -= int(hidden)
                del self.stack[i:]
                return

    def handle_data(self,data):
        if self.hidden: return
        active = next((x[1] for x in reversed(self.stack) if x[1] is not None),None)
        if active is None: return
        active["text"].append(data)
        tags = [x[0] for x in self.stack]
        if "caption" in tags:
            active["caption"].append(data)
        if ("td" in tags or "th" in tags) and active["rows"] and active["rows"][-1]:
            active["rows"][-1][-1]["text"].append(data)

def validate_source(source):
    if not isinstance(source,dict) or type(source.get("schema_version")) is not int or source.get("schema_version") != 1:
        raise ValueError("expected source schema_version 1")
    if source.get("source_status") == "draft":
        raise ValueError("Draft extraction must be independently reviewed before verification; set source_status to reviewed only after correcting it.")
    blocks = source.get("blocks")
    if not isinstance(blocks,list) or not blocks:
        raise ValueError("source blocks must be a non-empty list")
    seen = set()
    for b in blocks:
        if not isinstance(b,dict) or not isinstance(b.get("id"),str) or not b["id"] or b["id"] in seen:
            raise ValueError("source IDs must be unique non-empty strings")
        seen.add(b["id"])
        if b.get("kind") not in TYPES:
            raise ValueError("unsupported source block kind")
        if b["kind"] in {"heading","text","math"} and (not isinstance(b.get("text"),str) or not norm(b["text"])):
            raise ValueError("text must be a non-empty string")
        if b["kind"] == "heading" and (type(b.get("level")) is not int or b.get("level") not in range(1,7)):
            raise ValueError("heading level must be 1-6")
        if b["kind"] == "chart":
            if not all(isinstance(b.get(k),str) and norm(b[k]) for k in ("caption","label_header","value_header")):
                raise ValueError("chart caption/headers required")
            if not isinstance(b.get("rows"),list) or not b["rows"]:
                raise ValueError("chart rows required")
            labels = set()
            for row in b["rows"]:
                if not isinstance(row,list) or len(row)!=2 or not all(isinstance(x,str) and norm(x) for x in row) or norm(row[0]) in labels:
                    raise ValueError("chart rows must have unique labels and decimal strings")
                labels.add(norm(row[0]))
                if not number(row[1]).is_finite(): raise ValueError("non-finite chart value")
    return blocks

def number(s):
    if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?",s.strip()):
        raise ValueError("not a decimal")
    try: return Decimal(s.strip())
    except InvalidOperation as exc: raise ValueError("not a decimal") from exc

def verify(source, html):
    expected = validate_source(source)
    p = DocumentParser()
    p.feed(html)
    p.close()
    issues = list(p.errors)
    def issue(code,id,detail):
        issues.append({"code":code,"id":id,"detail":detail})
    counts = Counter(b["id"] for b in p.blocks)
    ids = [b["id"] for b in expected]
    for id,count in counts.items():
        if count > 1: issue("duplicate_block",id,"Multiple annotated blocks")
        if id not in ids: issue("unexpected_block",id,"No matching source block")
    for id in ids:
        if not counts[id]: issue("missing_block",id,"Source block absent")
    actual_order = [b["id"] for b in p.blocks if b["id"] in ids]
    if actual_order != [id for id in ids if counts[id]]:
        issue("reading_order",None,"Annotated DOM order differs from source")
    by_id = {b["id"]:b for b in p.blocks}
    checked = 0
    for b in expected:
        id,kind = b["id"],b["kind"]
        if counts[id]!=1: continue
        a = by_id[id]
        visible = norm("".join(a["text"]))
        checked += 1
        if kind == "heading":
            if a["tag"] != "h"+str(b["level"]): issue("heading_semantics",id,"Expected native heading level")
        if kind == "text" and a["tag"] != "p": issue("text_semantics",id,"Expected paragraph")
        if kind in {"heading","text","math"}:
            if visible != norm(b["text"]): issue("content_changed",id,"Visible text differs from trusted source")
        if kind == "math":
            if a["attrs"].get("role") != "math" or norm(a["attrs"].get("aria-label") or "") != norm(b["text"]):
                issue("math_accessibility",id,"Expected role=math and exact source verbalization")
        if kind == "chart":
            if a["tag"] != "table" or norm("".join(a["caption"])) != norm(b["caption"]):
                issue("chart_semantics",id,"Expected native table with source caption")
            rows = a["rows"]
            headers = [(c["tag"],c["scope"],norm("".join(c["text"]))) for c in rows[0]] if rows else []
            if headers != [("th","col",norm(b["label_header"])),("th","col",norm(b["value_header"]))]:
                issue("chart_headers",id,"Expected scoped source column headers")
            actual = rows[1:]
            if len(actual)!=len(b["rows"]):
                issue("chart_row_count",id,"Row count differs")
            for idx,(r,e) in enumerate(zip(actual,b["rows"])):
                if len(r)!=2 or r[0]["tag"]!="th" or r[0]["scope"]!="row" or r[1]["tag"]!="td":
                    issue("chart_cell_structure",id,f"Row {idx+1} lacks scoped row header or data cell")
                    continue
                label,value = (norm("".join(c["text"])) for c in r)
                try: equal = number(value)==number(e[1])
                except ValueError: equal = False
                if label != norm(e[0]) or not equal:
                    issue("chart_data_changed",id,f"Row {idx+1} differs from source")
    return {"schema_version":1,"passed":not issues,"expected_blocks":len(expected),"checked_blocks":checked,
            "issues":issues,"manual_review_required":True,
            "scope":"Annotated DOM only; not accessibility certification or visual/source extraction verification."}
