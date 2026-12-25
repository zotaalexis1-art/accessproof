"""Deterministic synthetic documents with independently specified mutation labels."""
import copy
from html import escape

CATEGORIES = ("clean","changed_text","missing_block","duplicate_block","reading_order",
              "wrong_heading","changed_formula","missing_math_label","changed_chart_value",
              "missing_chart_header","wrong_chart_unit","hidden_block")

def source(i):
    return {"schema_version":1,"document_id":f"synthetic-{i:03}","blocks":[
        {"id":"title","kind":"heading","level":1,"text":f"Experiment {i}"},
        {"id":"summary","kind":"text","text":f"Trial {i} collected {i*7+11} samples at 20 °C."},
        {"id":"formula","kind":"math","text":f"y equals {i+2} x plus 3"},
        {"id":"chart","kind":"chart","caption":"Average displacement by trial","label_header":"Trial","value_header":"Displacement (mm)","rows":[["A",f"{i+1}.25"],["B",f"{i+2}.50"]]}]}

def render(doc):
    result=[]
    for b in doc["blocks"]:
        key=escape(b["id"],quote=True)
        attr=f'data-ap-id="{key}"'
        kind=b["kind"]
        if kind=="heading":
            tag=f'h{b["level"]}'; result.append(f'<{tag} {attr}>{escape(b["text"])}</{tag}>')
        elif kind=="text":
            result.append(f'<p {attr}>{escape(b["text"])}</p>')
        elif kind=="math":
            t=escape(b["text"],quote=True)
            result.append(f'<span {attr} role="math" aria-label="{t}">{t}</span>')
        elif kind=="chart":
            rows="".join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(value)}</td></tr>' for label,value in b["rows"])
            result.append(f'<table {attr}><caption>{escape(b["caption"])}</caption><thead><tr><th scope="col">{escape(b["label_header"])}</th><th scope="col">{escape(b["value_header"])}</th></tr></thead><tbody>{rows}</tbody></table>')
    return result

def html(blocks):
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Synthetic document</title></head><body><main>'+''.join(blocks)+'</main></body></html>'

def case(i, category):
    original=source(i)
    altered=copy.deepcopy(original)
    b=altered["blocks"]
    if category=="changed_text": b[1]["text"]=b[1]["text"].replace("20 °C","25 °C")
    elif category=="missing_block": b.pop(1)
    elif category=="duplicate_block": b.insert(2,copy.deepcopy(b[1]))
    elif category=="reading_order": b[1],b[2]=b[2],b[1]
    elif category=="wrong_heading": b[0]["level"]=2
    elif category=="changed_formula": b[2]["text"]=b[2]["text"].replace("plus 3","minus 3")
    elif category=="changed_chart_value": b[3]["rows"][0][1]=str(i+100)
    elif category=="wrong_chart_unit": b[3]["value_header"]="Displacement (cm)"
    parts=render(altered)
    if category=="missing_math_label": parts[2]=parts[2].replace("aria-label=","data-removed-label=")
    elif category=="missing_chart_header": parts[3]=parts[3].replace('scope="col"','scope="row"',1)
    elif category=="hidden_block": parts[1]=parts[1].replace("<p ","<p hidden ",1)
    return original,html(parts)

def corpus():
    for i in range(1,11):
        for category in CATEGORIES:
            yield i,category,*case(i,category)
