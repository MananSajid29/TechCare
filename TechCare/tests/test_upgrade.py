import unittest
import _path
from pathlib import Path
from knowledge_base import RULES
from inference_engine import diagnose_all
from report import DETAIL_FIELDS

class UpgradeTests(unittest.TestCase):
    def test_os_filter(self):
        r = next(r for r in RULES if r['os'] == ['Linux'])
        self.assertTrue(diagnose_all(r['symptoms'], os='Linux'))
        self.assertFalse(diagnose_all(r['symptoms'], os='Windows 11'))
    def test_result_fields(self):
        r = RULES[-1]
        self.assertTrue(set(DETAIL_FIELDS) <= set(diagnose_all(r['symptoms'])[0]))
    def test_theme_source(self):
        s = (Path(__file__).resolve().parents[1] / 'ui_theme.py').read_text()
        self.assertIn('prefers-reduced-motion', s)
        for name in ('bg','glass','ink','border','accent','blob'):
            self.assertGreaterEqual(s.count('--'+name+':'), 2)
