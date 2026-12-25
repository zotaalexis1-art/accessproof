import json,threading,unittest,urllib.request
from http.server import ThreadingHTTPServer
from accessproof.demo import Handler
from accessproof.fixtures import case
from accessproof.core import verify

class DemoTests(unittest.TestCase):
    def test_draft_rejected(self):
        source,html=case(1,"clean")
        source["source_status"]="draft"
        with self.assertRaises(ValueError): verify(source,html)
    def test_demo_api(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        url=f"http://127.0.0.1:{server.server_port}"
        try:
            self.assertIn(b"AccessProof Lab",urllib.request.urlopen(url).read())
            self.assertEqual(len(json.load(urllib.request.urlopen(url+"/examples"))),12)
            for cat in ("clean","changed_chart_value"):
                s,h=case(1,cat)
                req=urllib.request.Request(url+"/verify",data=json.dumps({"source":s,"html":h}).encode(),headers={"Content-Type":"application/json"})
                self.assertEqual(json.load(urllib.request.urlopen(req))["passed"],cat=="clean")
        finally:
            server.shutdown();server.server_close();t.join()
