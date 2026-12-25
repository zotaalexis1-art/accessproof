"""Local-only interactive demo; uses the same verifier as the CLI."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .core import verify
from .fixtures import case, CATEGORIES

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AccessProof Lab</title><style>
:root{color-scheme:dark;font-family:system-ui,sans-serif;background:#0b1215;color:#e8f5f2}body{max-width:1100px;margin:auto;padding:28px}h1{font-size:clamp(2rem,5vw,4rem);margin:12px 0;color:#a0f4da}p{line-height:1.5;max-width:75ch}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}label{display:block;font-weight:700;margin-bottom:8px}textarea,pre,select{width:100%;box-sizing:border-box;background:#111f23;border:1px solid #355d59;color:#e8f5f2;border-radius:10px;padding:12px}textarea{height:330px;resize:vertical;font:13px/1.5 monospace}button,select{font:inherit}button{border:0;padding:13px 20px;border-radius:9px;background:#a0f4da;color:#08211b;font-weight:800;cursor:pointer}button:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #ffdf92}pre{white-space:pre-wrap;overflow-wrap:anywhere}header{margin-bottom:28px}.bar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:20px 0}.bar select{width:auto}small{color:#9bb9b6}.pass{color:#a0f4da}.fail{color:#ffab9f}a{color:#a0f4da}
</style></head><body><header><small>ACCESSPROOF / LOCAL VERIFICATION LAB</small><h1>Did the transformation preserve the facts?</h1><p>Compare a trusted source manifest against annotated accessible HTML. Try an intentional corruption or edit either input. Data stays on your computer.</p></header><div class="bar"><label for="example">Example</label><select id="example"></select><button id="verify">Verify document</button></div><div class="grid"><div><label for="source">Trusted source JSON</label><textarea id="source" spellcheck="false"></textarea></div><div><label for="output">Transformed HTML (not executed)</label><textarea id="output" spellcheck="false"></textarea></div></div><h2 id="status" role="status" aria-live="polite">Ready</h2><pre id="result">Choose an example and verify.</pre><p><small>Experimental verifier. A passing report is not accessibility certification; independent manual review is always required.</small></p><script>
const q=id=>document.getElementById(id);
async function load(){const r=await fetch('/examples');const data=await r.json();q('example').replaceChildren(...data.map(x=>{const o=document.createElement('option');o.value=x.category;o.textContent=x.category.replaceAll('_',' ');return o}));function select(){const x=data.find(x=>x.category===q('example').value);q('source').value=JSON.stringify(x.source,null,2);q('output').value=x.html;q('status').className='';q('status').textContent='Ready';q('result').textContent='Click Verify document.'}q('example').addEventListener('change',select);select()}
q('verify').addEventListener('click',async()=>{try{const r=await fetch('/verify',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({source:JSON.parse(q('source').value),html:q('output').value})});const data=await r.json();q('status').className=data.passed?'pass':'fail';q('status').textContent=data.passed?'Passed supported checks':data.error?'Input error':'Fidelity issues detected';q('result').textContent=JSON.stringify(data,null,2)}catch(e){q('status').textContent='Input error';q('result').textContent=String(e)}});
load().catch(e=>q('result').textContent=String(e));
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,payload,kind="application/json"):
        data=payload.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type",kind+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path=="/":
            self.reply(200,PAGE,"text/html")
        elif self.path=="/examples":
            self.reply(200,json.dumps([{"category":c,"source":case(1,c)[0],"html":case(1,c)[1]} for c in CATEGORIES]))
        else:
            self.reply(404,'{"error":"not found"}')
    def do_POST(self):
        if self.path!="/verify":
            self.reply(404,'{"error":"not found"}');return
        if self.headers.get("Content-Type","").split(";")[0]!="application/json":
            self.reply(415,'{"error":"JSON required"}');return
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=2_000_000:
                self.reply(413,'{"error":"input too large or empty"}');return
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict) or not isinstance(data.get("html"),str):
                raise ValueError("Expected source object and HTML string.")
            self.reply(200,json.dumps(verify(data.get("source"),data["html"])))
        except (ValueError,UnicodeError,TypeError) as exc:
            self.reply(400,json.dumps({"error":str(exc)}))

def serve(port=8765):
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    print(f"AccessProof local lab: http://127.0.0.1:{server.server_port}",flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
