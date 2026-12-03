"""Check Zenodo proposal summaries without downloading or writing a snapshot."""
import ast
import html
import json
import re
import unittest
import urllib.parse
from pathlib import Path


class ZenodoProposalsTest(unittest.TestCase):
    def test_summary_decodes_entities_before_truncation(self):
        path = Path(__file__).resolve().parents[1] / 'scripts' / 'more_grants.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        importer = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'zenodo')
        descriptions = ['<p>R&eacute;sum&eacute;: p &lt; 5 &#x2192; A &amp; B</p>',
                        '<p>' + 'a' * 697 + '&eacute;xy</p>', None]
        hits = [{'metadata': {'description': description}, 'links': {}} for description in descriptions]
        scope = {'html': html, 'json': json, 're': re, 'urllib': urllib,
                 'get': lambda _: json.dumps({'hits': {'hits': hits}})}
        exec(compile(ast.Module(body=[importer], type_ignores=[]), str(path), 'exec'), scope)

        summaries = [row[4] for row in scope['zenodo']()]

        self.assertEqual(summaries, [' Résumé: p < 5 → A & B ', ' ' + 'a' * 697 + 'éx', ''])


if __name__ == '__main__':
    unittest.main()
