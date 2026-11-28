#!/usr/bin/env python3
"""Checks the Flowlight website in docs/ before it is published.

    python3 tools/check_site.py

The privacy policy says the app has no trackers and loads nothing from anywhere
else, so the pages that say so must not either. This fails on any script, any
resource loaded from another site, any link to a page that does not exist, and
on a privacy page that has lost its contact address or its date.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
CONTACT = 'hassan1xx9@gmail.com'

# Sections a privacy policy needs for the App Store and for data protection law. If an
# edit drops one, the check fails instead of the page quietly losing it.
PRIVACY_TOPICS = [
    'Who I am',
    'Information that stays on your device',
    'Information I receive',
    'Who else handles information',
    'How long I keep information',
    'Your choices and rights',
    'Children',
    'Changes to this policy',
    'Contact',
]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.tags, self.title, self._in_title = [], [], '', False
        self.lang = self.viewport = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == 'html' and a.get('lang'):
            self.lang = True
        if tag == 'meta' and a.get('name') == 'viewport':
            self.viewport = True
        if tag == 'title':
            self._in_title = True
        for key in ('href', 'src'):
            if a.get(key):
                self.refs.append((tag, key, a[key]))

    def handle_endtag(self, tag):
        if tag == 'title':
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def pages():
    for base, _, files in os.walk(DOCS):
        for name in files:
            if name.endswith('.html'):
                yield os.path.join(base, name)


def check(docs=None):
    global DOCS
    if docs:
        DOCS = docs
    errors = []
    found = list(pages())
    if not found:
        return ['no pages found in docs/']
    for path in found:
        rel = os.path.relpath(path, DOCS)
        text = open(path, encoding='utf-8').read()
        p = Page()
        p.feed(text)
        if not p.lang:
            errors.append(f'{rel}: <html> needs a lang attribute')
        if not p.viewport:
            errors.append(f'{rel}: needs a viewport meta tag (it is read on phones)')
        if not p.title.strip():
            errors.append(f'{rel}: needs a <title>')
        if 'script' in p.tags:
            errors.append(f'{rel}: contains a <script>; these pages must run no code')
        for tag, key, ref in p.refs:
            if ref.startswith('mailto:') or ref.startswith('#'):
                continue
            if re.match(r'^(https?:)?//', ref):
                if tag == 'a':
                    errors.append(f'{rel}: links to another site ({ref}); keep these pages self-contained')
                else:
                    errors.append(f'{rel}: loads {ref} from another site ({tag} {key})')
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(path), ref.split('#')[0].split('?')[0]))
            if os.path.isdir(target):
                target = os.path.join(target, 'index.html')
            if not os.path.isfile(target):
                errors.append(f'{rel}: {key}="{ref}" points to something that does not exist')
        if CONTACT not in text and rel != 'index.html':
            errors.append(f'{rel}: the contact address {CONTACT} is missing')
    privacy = os.path.join(DOCS, 'privacy', 'index.html')
    if os.path.isfile(privacy):
        t = open(privacy, encoding='utf-8').read()
        if not re.search(r'Last updated \d{1,2} \w+ \d{4}', t):
            errors.append('privacy/index.html: needs a "Last updated <date>" line')
        headings = ' '.join(re.findall(r'<h[23][^>]*>(.*?)</h[23]>', t, flags=re.S))
        for topic in PRIVACY_TOPICS:
            if topic not in headings:
                errors.append(f'privacy/index.html: the section "{topic}" is missing')
    else:
        errors.append('docs/privacy/index.html is missing: the App Store requires a privacy policy page')
    if not os.path.isfile(os.path.join(DOCS, 'support', 'index.html')):
        errors.append('docs/support/index.html is missing: the App Store requires a support page')
    return errors


if __name__ == '__main__':
    problems = check()
    if problems:
        print(f'{len(problems)} problem(s):')
        for e in problems:
            print(f'  - {e}')
        sys.exit(1)
    print(f'{sum(1 for _ in pages())} pages checked: no scripts, nothing loaded from elsewhere, every link resolves.')
