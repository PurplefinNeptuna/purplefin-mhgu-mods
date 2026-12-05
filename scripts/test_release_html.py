#!/usr/bin/env python3
"""GameBanana page sections: `"collapsible": true` puts each `## ` section of the guide in a <details> block."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_html  # noqa: E402

PROFILE = {'ai_code': {'used': False}, 'ai_assets': [], 'credits': []}
GUIDE = (b'# Fixture\n\nWhat it does.\n\n## Install\n\n1. Copy it.\n\n## Usage\n\n### Settings\n\nSet it.\n\n'
         b'```ini\n## not a heading\nkey=1\n```\n')


class Collapsible(unittest.TestCase):
    def test_plain_guide_is_unchanged_without_the_flag(self):
        html = release_html.gamebanana_readme_html(GUIDE, PROFILE).decode()
        self.assertNotIn('<details>', html)
        self.assertEqual(html, release_html.readme_html(GUIDE).decode())

    def test_each_section_collapses_and_the_introduction_stays_shown(self):
        html = release_html.gamebanana_readme_html(GUIDE, {**PROFILE, 'collapsible': True}).decode()
        self.assertTrue(html.startswith('<h2>Fixture</h2>\n<p>What it does.</p>\n<details open>\n'), html)
        self.assertEqual(html.count('<details open>'), 2)
        self.assertEqual(html.count('</details>'), 2)
        install = '<summary><strong>Install</strong></summary>\n<ol>\n<li><p>Copy it.</p></li>\n</ol>\n</details>'
        self.assertIn(install, html)
        self.assertIn('<summary><strong>Usage</strong></summary>\n<h3>Settings</h3>', html)
        # A `## ` line inside a code block stays code.
        self.assertIn('## not a heading\nkey&#61;1</code></pre>\n</details>', html)

    def test_compact_spacing_applies_inside_sections(self):
        html = release_html.gamebanana_readme_html(GUIDE, {**PROFILE, 'collapsible': True, 'compact_html': True})
        self.assertIn('Set it.\n<pre>', html.decode())
        self.assertNotIn('<p>', html.decode())

    def test_compact_flattens_sublists_and_skips_the_break_before_a_block(self):
        guide = b'Pick one:\n\n- A\n- B, in:\n  - X\n  - Y\n\nAfter.\n'
        html = release_html.gamebanana_readme_html(guide, {**PROFILE, 'compact_html': True}).decode()
        expected = 'Pick one:\n<ul>\n<li>A</li>\n<li>B, in:<br>X<br>Y<br><br></li>\n</ul>\nAfter.<br><br>\n'
        self.assertEqual(html, expected)


if __name__ == '__main__':
    unittest.main()
