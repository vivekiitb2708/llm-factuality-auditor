import unittest

from label_metrics import classification_report


class MetricsTests(unittest.TestCase):
    def test_missing_counts_as_error(self):
        report = classification_report({"a":"supported","b":"supported","c":"contradicted"},
                                       {"a":"supported","c":"supported"})
        self.assertAlmostEqual(report["accuracy"], 1/3)
        self.assertEqual(report["missing"], 1)
        self.assertEqual(report["confusion"]["supported"]["missing"], 1)
        self.assertEqual(report["per_label"]["supported"]["precision"], 0.5)
        self.assertEqual(report["per_label"]["supported"]["recall"], 0.5)
        self.assertEqual(report["per_label"]["contradicted"]["f1"], 0)
        self.assertEqual(report["macro_f1_reference_classes"], 0.25)

    def test_empty_and_absent_classes(self):
        report = classification_report({}, {})
        self.assertIsNone(report["accuracy"])
        self.assertIsNone(report["per_label"]["conflicting"]["f1"])

    def test_bad_labels_and_ids(self):
        for pred in ({"x":"supported"}, {"a":"unknown"}):
            with self.assertRaises(ValueError):
                classification_report({"a":"supported"}, pred)

    def test_perfect(self):
        labels = {"1":"supported","2":"contradicted","3":"conflicting","4":"insufficient"}
        self.assertEqual(classification_report(labels, labels)["macro_f1_reference_classes"], 1)
