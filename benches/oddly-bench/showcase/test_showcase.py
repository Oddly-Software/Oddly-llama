#!/usr/bin/env python3
"""Checks for the showcase page extraction and prompt manifest. Run: python3 -m unittest discover benches/oddly-bench"""
import json
import unittest
from pathlib import Path

from run_showcase import extract

HERE = Path(__file__).resolve().parent


class Extract(unittest.TestCase):
    def test_longest_html_block_wins(self):
        text = ('Here:\n```html\n<html><body>small</body></html>\n```\nand the page:\n'
                '```html\n<!DOCTYPE html>\n<html><body>the full page</body></html>\n```\nDone.')
        page, how = extract(text, 'html')
        self.assertEqual(how, 'html-block')
        self.assertIn('the full page', page)

    def test_snippet_without_html_tag_is_ignored(self):
        text = '```js\nconsole.log(1)\n```\n```html\n<!doctype html><html><body>x</body></html>\n```'
        page, how = extract(text, 'html')
        self.assertTrue(page.startswith('<!doctype html>'))

    def test_bare_html(self):
        page, how = extract('Sure.\n<!DOCTYPE html><html><body>y</body></html>\nEnjoy', 'html')
        self.assertEqual(how, 'html-bare')
        self.assertTrue(page.endswith('</html>'))

    def test_unclosed_fence_from_cut_off_answer(self):
        page, how = extract('```html\n<!DOCTYPE html>\n<html><body>cut', 'html')
        self.assertEqual(how, 'html-block')
        self.assertIn('cut', page)

    def test_no_page(self):
        self.assertEqual(extract('I cannot do that.', 'html'), (None, 'no-html'))

    def test_svg_is_wrapped(self):
        page, how = extract('```svg\n<svg viewBox="0 0 10 10"><circle r="1"/></svg>\n```', 'svg')
        self.assertEqual(how, 'svg-block')
        self.assertIn('<svg viewBox', page)
        self.assertTrue(page.startswith('<!DOCTYPE html>'))

    def test_svg_inside_xml_block(self):
        page, how = extract('```xml\n<?xml version="1.0"?>\n<svg><g/></svg>\n```', 'svg')
        self.assertEqual(how, 'svg-block')


class Manifest(unittest.TestCase):
    def test_every_prompt_has_a_file_and_suffix(self):
        m = json.loads((HERE / 'showcase.json').read_text())
        ids = [q['id'] for q in m['prompts']]
        self.assertEqual(len(ids), len(set(ids)))
        for q in m['prompts']:
            self.assertTrue((HERE / 'prompts' / f"{q['id']}.txt").is_file(), q['id'])
            self.assertIn(q['deliver'], m['suffix'])

    def test_models_have_paths(self):
        for key, model in json.loads((HERE.parent / 'models.json').read_text()).items():
            self.assertTrue(model['path'].endswith('.gguf'), key)
            for name, value in model.get('env', {}).items():
                self.assertTrue(name.startswith('GGML_') and isinstance(value, str), (key, name))


if __name__ == '__main__':
    unittest.main()
