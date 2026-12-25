import importlib.util,tempfile,unittest
from pathlib import Path
from accessproof.pdf_adapter import extract_pdf

def make_pdf(path):
    stream=b"BT /F1 12 Tf 72 720 Td (Trial temperature 20 C.) Tj ET"
    objects=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",b"<< /Length "+str(len(stream)).encode()+b" >>\nstream\n"+stream+b"\nendstream"]
    data=b"%PDF-1.4\n"; offsets=[0]
    for i,obj in enumerate(objects,1):
        offsets.append(len(data));data+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
    xref=len(data);data+=f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode()
    for off in offsets[1:]:data+=f"{off:010} 00000 n \n".encode()
    data+=f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode();path.write_bytes(data)

@unittest.skipUnless(importlib.util.find_spec("pypdf"),"optional pypdf not installed")
class PDFTests(unittest.TestCase):
    def test_real_pdf_text_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"sample.pdf";make_pdf(p)
            result=extract_pdf(p)
            self.assertEqual(result["source_status"],"draft")
            self.assertEqual(result["extraction"]["pages"],1)
            self.assertIn("Trial temperature 20 C.",result["blocks"][0]["text"])
