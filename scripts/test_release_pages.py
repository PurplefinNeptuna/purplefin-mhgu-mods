#!/usr/bin/env python3
"""README.html, NOTICES.html and the GameBanana page a release ships, rendered and checked by the packager."""
import copy
from html import unescape
from html.parser import HTMLParser
import unittest

import mod_distribution as distribution
import test_mod_distribution as base


class HtmlTests(unittest.TestCase):
    setUp = base.DistributionTests.setUp
    write = base.DistributionTests.write
    save_spec = base.DistributionTests.save_spec
    package = base.DistributionTests.package
    rejected = base.DistributionTests.rejected

    def test_readme_html_preserves_guide_structure_and_escapes_markup(self):
        markdown = b'''# Fixture Mod

Shows **gold digits** and *markers* with `A > B`.

## Installation

1. Get [Forge](https://example.com/releases?a=1&b=2).
2. Copy `fixture-mod` into:
   - Eden: `~/.local/share/eden/load/`
   - Ryujinx: `mods/contents/`
3. Enable the mod.

## Settings

```ini
[Fixture]
enabled=1
literal=<script>&
```

| Setting | Value |
| --- | --- |
| `enabled` | `1` or `0` |

<script>alert('literal')</script>
[Unsafe](javascript:alert) [Local](README.md)
'''
        html = distribution.readme_html(markdown)
        self.assertIn(b'<h2>Installation</h2>', html)
        self.assertIn(b'<strong>gold digits</strong>', html)
        self.assertIn(b'<em>markers</em>', html)
        self.assertIn(b'<code>A &gt; B</code>', html)
        self.assertIn(b'href="https://example.com/releases?a=1&amp;b=2"', html)
        self.assertIn(b'<li><p>Copy <code>fixture-mod</code> into:</p>\n<ul>', html)
        self.assertIn(b'<li><p>Enable the mod.</p></li>\n</ol>', html)
        self.assertIn(b'<pre><code>[Fixture]\nenabled&#61;1\nliteral&#61;&lt;script&gt;&amp;</code></pre>', html)
        self.assertIn(b'<th>Setting</th><th>Value</th>', html)
        self.assertIn(b'<td><code>enabled</code></td><td><code>1</code> or <code>0</code></td>', html)
        self.assertNotIn(b'<script>', html)
        self.assertNotIn(b'href="javascript:', html)
        self.assertNotIn(b'href="README.md"', html)

    def test_html_code_assignments_keep_copyable_text_without_raw_style_assignment(self):
        markdown = b'Use `style=rise`.\n\n```ini\n[DamageNumbers]\nstyle = wilds\n```\n'
        for html in (distribution.readme_html(markdown),
                     distribution.gamebanana_readme_html(markdown, self.spec['gamebanana']),
                     distribution.notices_html([('NOTICE.md', b'Use `style=rise`.\n')])):
            with self.subTest(html=html):
                self.assertNotRegex(html, rb'(?i)\bstyle\s*=')
                self.assertIn(b'<code>style&#61;rise</code>', html)
                self.assertIn('<code>style=rise</code>', unescape(html.decode('ascii')))
                if b'<pre>' in html:
                    self.assertIn('[DamageNumbers]\nstyle = wilds', unescape(html.decode('ascii')))

    def test_html_keeps_unicode_literal_in_guides_credits_and_licenses(self):
        text = 'Copyright © Unicode, Inc. 花花花花花椰菜 <script> & "terms"'
        markdown = text.encode('utf-8')
        profile = copy.deepcopy(self.spec['gamebanana'])
        profile['credits'][0]['author'] = '花花花花花椰菜'
        for html in (distribution.readme_html(markdown),
                     distribution.gamebanana_readme_html(markdown, profile),
                     distribution.notices_html([('LICENSE', markdown)])):
            with self.subTest(html=html):
                rendered = html.decode('utf-8')
                self.assertIn('©', rendered)
                self.assertIn('花花花花花椰菜', rendered)
                self.assertNotRegex(html, rb'&#(?:[0-9]+|[xX][0-9a-fA-F]+);')
                self.assertNotIn(b'<script>', html)
                self.assertIn(b'&lt;script&gt; &amp; &quot;terms&quot;', html)
                self.assertIn(text, unescape(rendered))

    def test_html_apostrophes_stay_literal_without_unescaping_markup_or_attributes(self):
        markdown = b'''Fexty's guide: <script>alert('literal')</script>

[Author's page](https://example.com/author's?x="quoted"&y=1)

`don't <script>`
'''
        profile = copy.deepcopy(self.spec['gamebanana'])
        profile['ai_code']['scope'] = "Author's code."
        profile['credits'][0]['author'] = "Author's team"
        for html in (distribution.readme_html(markdown),
                     distribution.gamebanana_readme_html(markdown, profile),
                     distribution.notices_html([('NOTICE.md', markdown),
                                               ('LICENSE', b"Author's terms: <script>literal</script>")])):
            with self.subTest(html=html):
                self.assertNotIn(b'&#x27', html)
                self.assertNotIn(b'&amp;#x27', html)
                self.assertIn(b"Fexty's guide", html)
                self.assertIn(b"<code>don't &lt;script&gt;</code>", html)
                self.assertNotIn(b'<script>', html)
                self.assertIn(b'''href="https://example.com/author's?x=&quot;quoted&quot;&amp;y=1"''', html)

    def test_readme_html_tampering_is_rejected_and_refresh_preserves_zip(self):
        archive = self.package()
        old = archive.read_bytes()
        (archive.parent / 'README.html').write_bytes(b'<p>Incorrect instructions</p>')
        self.rejected(lambda: distribution.check(self.root))
        self.package(refresh_support=True)
        self.assertEqual(archive.read_bytes(), old)
        self.assertEqual((archive.parent / 'README.html').read_bytes(),
                         distribution.readme_html((archive.parent / 'README.md').read_bytes()))
        distribution.check(self.root)

    def test_gamebanana_description_discloses_software_and_keeps_guides_separate(self):
        archive = self.package()
        guide = (archive.parent / 'README.html').read_bytes()
        platform = (archive.parent / 'GAMEBANANA_README.html').read_bytes()
        self.assertTrue(platform.startswith(b'<h2><strong>AI-assisted code</strong></h2>'))
        self.assertIn(b'Fixture Coding Assistant</a>', platform)
        self.assertIn(b'href="https://example.com/assistant"', platform)
        self.assertIn(b'Assisted with fixture code.', platform)
        self.assertIn(b'Fixture library</a> by Fixture developers</li>', platform)
        self.assertNotIn(b'MIT-licensed code.', platform)
        self.assertIn(guide.strip(), platform)
        self.assertNotIn(b'AI-assisted', guide)
        (archive.parent / 'GAMEBANANA_README.html').write_bytes(b'<p>AI was used</p>')
        self.rejected(lambda: distribution.check(self.root))
        self.package(refresh_support=True)
        self.assertEqual((archive.parent / 'GAMEBANANA_README.html').read_bytes(), platform)

    def test_gamebanana_missing_or_vague_disclosures_are_rejected_before_packaging(self):
        good = copy.deepcopy(self.spec['gamebanana'])
        broken = [None, {'ai_code': {'used': True}, 'ai_assets': [], 'credits': []}]
        vague = copy.deepcopy(good)
        vague['ai_code']['software'][0]['name'] = 'AI'
        broken.append(vague)
        unknown_assets = copy.deepcopy(good)
        unknown_assets['ai_assets'] = [{'description': 'Texture', 'software': [], 'inputs': [], 'datasets': []}]
        broken.append(unknown_assets)
        for profile in broken:
            with self.subTest(profile=profile):
                self.spec['gamebanana'] = profile
                self.save_spec()
                self.rejected(self.package)
                self.assertFalse((self.root / 'build/sample-mod/releases/r1').exists())

    def test_gamebanana_compact_html_spaces_the_guide_with_line_breaks(self):
        profile = copy.deepcopy(self.spec['gamebanana'])
        markdown = b'# Fixture\n\nOne.\n\n1. First\n2. Copy:\n   - Nested\n3. Last\n\nTwo.\n'
        plain = distribution.gamebanana_readme_html(markdown, profile)
        self.assertIn(b'<p>One.</p>', plain)
        profile['compact_html'] = True
        html = distribution.gamebanana_readme_html(markdown, profile).decode()
        self.assertIn('</h2>\nOne.<br><br>\n<ol>\n<li>First</li>\n<li>Copy:<ul>\n'
                      '<li>Nested</li>\n</ul></li>\n<li>Last<br><br></li>\n</ol>\nTwo.<br><br>\n', html)
        if profile['ai_code']['used']:
            self.assertIn('<p>AI assistance from', html)

    def test_gamebanana_asset_credits_and_code_only_exceptions(self):
        profile = copy.deepcopy(self.spec['gamebanana'])
        profile['ai_code'] = {'used': False}
        html = distribution.gamebanana_readme_html(b'# Fixture\n', profile)
        self.assertNotIn(b'AI-assisted', html)
        self.assertNotIn(b'AI-generated', html)
        profile['ai_assets'] = [{'description': 'Generated fixture texture',
            'software': [{'name': 'Fixture generator', 'author': 'Tool maker', 'url': 'https://example.com/tool'}],
            'inputs': [{'name': 'Input art', 'author': 'Input artist', 'url': 'https://example.com/input'}],
            'datasets': [{'name': 'Training art', 'author': 'Dataset artist', 'url': 'https://example.com/data'}]}]
        html = distribution.gamebanana_readme_html(b'# Fixture\n', profile)
        self.assertTrue(html.startswith(b'<h2><strong>AI-generated assets</strong></h2>'))
        for text in (b'Input artist', b'Dataset artist', b'Tool maker'):
            self.assertIn(text, html)

    def test_html_fragment_preserves_license_text_and_escapes_markup(self):
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.tags = []
                self.text = []
                self.attrs = []

            def handle_starttag(self, tag, attrs):
                self.tags.append(tag)
                self.attrs.extend(attrs)

            def handle_data(self, data):
                self.text.append(data)

        terms = 'Copyright © Fixture\n\nPermission & "AS IS" terms. <script>literal</script>\n'
        html = distribution.notices_html([('LICENSE', terms.encode('utf-8'))])
        parser = Parser()
        parser.feed(html.decode('utf-8'))
        self.assertTrue(set(parser.tags) <= {'h2', 'h3', 'p', 'br'})
        self.assertFalse(parser.attrs)
        self.assertIn(' '.join(terms.split()), ' '.join(''.join(parser.text).split()))
        markdown = distribution.notices_html([('NOTICE.md',
            b'# Credits\n\n`src/test.S` [Upstream](https://example.com/license?a=1&b=2)\n\n'
            b'[Local notice](fonts/OFL.txt)\n')])
        self.assertIn(b'<h4>Credits</h4>', markdown)
        self.assertIn(b'<code>src/test.S</code>', markdown)
        self.assertIn(b'href="https://example.com/license?a=1&amp;b=2"', markdown)
        self.assertIn(b'Local notice (<code>fonts/OFL.txt</code>)', markdown)
        self.assertNotIn(b'href="fonts/OFL.txt"', markdown)


if __name__ == '__main__':
    unittest.main()
