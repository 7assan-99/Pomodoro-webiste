"""python3 -m unittest tools/test_check_site.py"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_site as c  # noqa: E402

PAGE = '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width"><title>T</title>{head}</head><body>{body}</body></html>'


class SiteCheck(unittest.TestCase):
    def setUp(self):
        self.docs = tempfile.mkdtemp()
        self.write('index.html', PAGE.format(head='<link rel="stylesheet" href="style.css">', body='<a href="privacy/">p</a><a href="support/">s</a>'))
        self.write('style.css', 'body{}')
        sections = ''.join(f'<h2>{topic}</h2>' for topic in c.PRIVACY_TOPICS)
        self.write('privacy/index.html', PAGE.format(head='', body=f'Last updated 28 November 2026 {c.CONTACT} <a href="../">home</a>{sections}'))
        self.write('support/index.html', PAGE.format(head='', body=f'<a href="mailto:{c.CONTACT}">mail</a>'))

    def tearDown(self):
        shutil.rmtree(self.docs)

    def write(self, rel, text):
        path = os.path.join(self.docs, *rel.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(text)

    def errors(self):
        return c.check(self.docs)

    def test_a_good_site_passes(self):
        self.assertEqual(self.errors(), [])

    def test_a_script_is_refused(self):
        self.write('index.html', PAGE.format(head='<script>1</script>', body=''))
        self.assertTrue(any('script' in e for e in self.errors()))

    def test_a_resource_from_another_site_is_refused(self):
        self.write('index.html', PAGE.format(head='<link rel="stylesheet" href="https://fonts.example/x.css">', body=''))
        self.assertTrue(any('another site' in e for e in self.errors()))

    def test_a_link_to_another_site_is_refused(self):
        self.write('support/index.html', PAGE.format(head='', body=f'{c.CONTACT} <a href="https://example.com">x</a>'))
        self.assertTrue(any('links to another site' in e for e in self.errors()))

    def test_a_broken_link_is_found(self):
        self.write('index.html', PAGE.format(head='', body='<a href="gone/">x</a>'))
        self.assertTrue(any('does not exist' in e for e in self.errors()))

    def test_the_privacy_page_needs_its_date_and_contact(self):
        self.write('privacy/index.html', PAGE.format(head='', body='nothing here'))
        errs = self.errors()
        self.assertTrue(any('Last updated' in e for e in errs))
        self.assertTrue(any('contact address' in e for e in errs))

    def test_a_privacy_policy_missing_a_core_section_is_refused(self):
        sections = ''.join(f'<h2>{topic}</h2>' for topic in c.PRIVACY_TOPICS if topic != 'Children')
        self.write('privacy/index.html', PAGE.format(head='', body=f'Last updated 28 November 2026 {c.CONTACT}{sections}'))
        self.assertEqual([e for e in self.errors() if 'missing' in e], ['privacy/index.html: the section "Children" is missing'])

    def test_both_app_store_pages_must_exist(self):
        os.remove(os.path.join(self.docs, 'support', 'index.html'))
        self.assertTrue(any('support' in e for e in self.errors()))

    def test_every_page_needs_lang_viewport_and_title(self):
        self.write('index.html', '<html><body></body></html>')
        errs = ' '.join(self.errors())
        self.assertIn('lang', errs)
        self.assertIn('viewport', errs)
        self.assertIn('<title>', errs)


if __name__ == '__main__':
    unittest.main()
