import unittest
from accessproof.core import verify, validate_source
from accessproof.fixtures import case, corpus
from accessproof.__main__ import benchmark

class AccessProofTests(unittest.TestCase):
    def test_corpus(self):
        for i,category,source,html in corpus():
            with self.subTest(i=i,category=category):
                result=verify(source,html)
                self.assertEqual(result["passed"],category=="clean")
                self.assertTrue(result["manual_review_required"])

    def test_specific_diagnostics(self):
        expected={"changed_text":"content_changed","missing_block":"missing_block","duplicate_block":"duplicate_block",
                  "reading_order":"reading_order","wrong_heading":"heading_semantics","changed_formula":"content_changed",
                  "missing_math_label":"math_accessibility","changed_chart_value":"chart_data_changed",
                  "missing_chart_header":"chart_headers","wrong_chart_unit":"chart_headers","hidden_block":"invalid_annotation"}
        for category,code in expected.items():
            with self.subTest(category=category):
                source,html=case(3,category)
                self.assertIn(code,[x["code"] for x in verify(source,html)["issues"]])

    def test_decimal_equivalence(self):
        source,html=case(3,"clean")
        self.assertTrue(verify(source,html.replace("4.25","4.2500"))["passed"])

    def test_unknown_annotation(self):
        source,html=case(3,"clean")
        self.assertFalse(verify(source,html.replace("</main>",'<p data-ap-id="unknown">Oops</p></main>'))["passed"])

    def test_invalid_source(self):
        for bad in [None,{},{"schema_version":1,"blocks":[]},{"schema_version":1,"blocks":[{"id":"x","kind":"math"}]}]:
            with self.assertRaises(ValueError): validate_source(bad)

    def test_clean_whitespace(self):
        source,html=case(3,"clean")
        self.assertTrue(verify(source,html.replace("Trial 3 collected","Trial 3\n collected"))["passed"])

    def test_nested_annotation(self):
        source,html=case(3,"clean")
        changed=html.replace("Experiment 3",'<span data-ap-id="nested">Experiment 3</span>')
        self.assertFalse(verify(source,changed)["passed"])

    def test_report(self):
        report=benchmark()
        self.assertEqual(report["cases"],120)
        self.assertEqual(report["true_positive"],110)
        self.assertEqual(report["true_negative"],10)

if __name__=="__main__": unittest.main()
