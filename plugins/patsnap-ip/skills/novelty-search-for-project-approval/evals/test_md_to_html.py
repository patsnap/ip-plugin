"""Offline regression checks for localized report conversion."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import re
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'md_to_html.py'
SPEC = importlib.util.spec_from_file_location('md_to_html', SCRIPT)
converter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(converter)


class LocalizedReportTests(unittest.TestCase):
    def test_english_ratings_are_recognized_without_inventing_missing_values(self):
        source = ('Innovation: Moderately strong\nMarket outlook: Fairly good\n'
                  'Infringement risk: Medium\nTechnical feasibility: Low')
        cards = converter.build_summary_cards(source, converter.LOCALES['en'])
        self.assertEqual(cards.count('class="summary-card '), 4)
        for rating in ('Moderately strong', 'Fairly good', 'Medium', 'Low'):
            self.assertIn(f'>{rating}<', cards)
        self.assertEqual(converter.build_summary_cards(source.replace('Low', 'Pending verification'), converter.LOCALES['en']), '')
        self.assertEqual(converter.build_summary_cards(''), '')

    def test_english_page_navigation_and_actual_source_links(self):
        source = ('# Cup Lid Project Review\n\n## 1 Technical scope\n'
                  'Original source wording: 温度超过60℃ [S1].\n\n'
                  '### 1.1 Evidence\n\n| Feature | Evidence |\n| --- | --- |\n'
                  '| Temperature | Measured threshold [S1] |\n\n'
                  '[S1] [Synthetic source](https://example.test/patent)\n')
        with tempfile.TemporaryDirectory() as directory:
            src, out = Path(directory) / 'report.md', Path(directory) / 'report.html'
            src.write_text(source, encoding='utf-8')
            with contextlib.redirect_stdout(io.StringIO()):
                converter.convert_md_to_html(str(src), str(out), '2026-11-07', language='en')
            page = out.read_text(encoding='utf-8')
        self.assertIn('<html lang="en">', page)
        self.assertIn('Report contents', page)
        self.assertIn('Original link', page)
        self.assertIn('Search date: 2026-11-07', page)
        self.assertIn('温度超过60℃', page)  # Intentional source-language preservation.
        self.assertIn('href="https://example.test/patent"', page)
        self.assertIn('id="ref-S1"', page)
        for target in re.findall(r'data-target="([^"]+)"', page):
            self.assertIn(f'id="{target}"', page)
        self.assertEqual(page.count('class="references-section"'), 1)
        self.assertIn('<td>Temperature</td>', page)
        self.assertNotIn('class="summary-cards"', page)

    def test_missing_source_url_stays_missing(self):
        page = converter.build_references_section([1, 100, 200], locale=converter.LOCALES['en'])
        for label in ('Patent search result', 'Non-patent literature search result', 'Project duplication search result'):
            self.assertIn(label, page)
        self.assertNotIn('href="http', page)


    def test_requested_locale_overrides_default_with_shared_structure(self):
        for language, labels in converter.LOCALES.items():
            with self.subTest(language=language), tempfile.TemporaryDirectory() as directory:
                src, out = Path(directory) / 'report.md', Path(directory) / 'report.html'
                ratings = '\n'.join(f'{values[0]}: {values[1]}' for values in labels['ratings'].values())
                src.write_text('# A < B\n\n## 9 Recommendation\n\n### 9.1 Summary\n\n' + ratings, encoding='utf-8')
                with contextlib.redirect_stdout(io.StringIO()):
                    converter.convert_md_to_html(str(src), str(out), '<date>', language)
                page = out.read_text(encoding='utf-8')
                self.assertIn(f'<html lang="{language}">', page)
                self.assertIn(labels['contents'], page)
                self.assertIn(labels['search_date'], page)
                self.assertIn('A &lt; B', page)
                self.assertIn('&lt;date&gt;', page)
                self.assertEqual(page.count('class="summary-card '), 4)
                self.assertNotIn('href="#references-section"', page)

    def test_other_language_requires_a_complete_translation(self):
        with tempfile.TemporaryDirectory() as directory:
            local = Path(directory) / 'locale.json'
            with self.assertRaisesRegex(ValueError, '--locale-file'):
                converter.resolve_locale('fr')
            local.write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'same keys'):
                converter.resolve_locale('fr', local)
            custom = {**converter.LOCALES['en'], 'contents': 'Sommaire'}
            local.write_text(json.dumps(custom), encoding='utf-8')
            self.assertEqual(converter.resolve_locale('fr', local), ('fr', custom))


if __name__ == '__main__':
    unittest.main()
