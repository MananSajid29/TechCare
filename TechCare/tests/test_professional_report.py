import unittest
import _path
from test_report import entry
from professional_report import build_pdf_report, build_service_html, sections

class ProfessionalReportTests(unittest.TestCase):
    def test_pdf(self):
        self.assertTrue(build_pdf_report(entry(['mic'])).startswith(b'%PDF-'))
    def test_html_escape(self):
        self.assertIn('&lt;script&gt;', build_service_html(entry(['mic'], details='<script>')))
    def test_critical_defers_procedure(self):
        text = str(list(sections(entry(['mic'], flags=['rf_liquid']))))
        self.assertIn('Deferred until qualified service', text)
    def test_empty(self):
        self.assertIn('Undetermined', build_service_html(entry([])))

    def test_driver_links(self):
        e = entry(['driver_err','bsod'])
        e['os'] = 'Windows 11'
        html = build_service_html(e)
        self.assertIn('https://support.microsoft.com/windows', html)
        self.assertNotIn('Rule SOF-02', html)
        self.assertNotIn('Related rules:', html)
        self.assertIn('Recommended actions:', html)
        self.assertIn(b'/URI', build_pdf_report(e))

    def test_critical_no_driver_links(self):
        e = entry(['driver_err','bsod'], flags=['rf_liquid'])
        e['os'] = 'Windows 11'
        self.assertNotIn('https://support.microsoft.com/windows', build_service_html(e))
