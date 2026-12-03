"""Replay EU funding links without downloading or writing a snapshot."""
import ast
import io
import json
import unittest
import urllib.request
import uuid
from pathlib import Path
from unittest.mock import patch


class EUCallLinksTest(unittest.TestCase):
    def test_topic_data_url_uses_the_applicant_page(self):
        path = Path(__file__).resolve().parents[1] / 'scripts' / 'calls.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        feed = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'eu')
        scope = {'json': json, 'urllib': urllib, 'uuid': uuid, 'UA': {}}
        exec(compile(ast.Module(body=[feed], type_ignores=[]), str(path), 'exec'), scope)

        base = 'https://ec.europa.eu/info/funding-tenders/opportunities/'
        topic_path = base + 'portal/screen/opportunities/topic-details/'
        topic = 'HORIZON-MSCA-2024-SE-01-01'
        external = 'https://webgate.ec.europa.eu/prospect/external/publishedcalls.htm?callId=177107'
        source_urls = {
            topic: base + 'data/topicDetails/' + topic + '.json',
            'EuropeAid/177107/DD/ACT/LB': external,
            'CURRENT-TOPIC': topic_path + 'CURRENT-TOPIC',
            'NO-LINK': None,
        }
        results = [{'url': url, 'metadata': {'identifier': [ident], 'status': ['31094502']}}
                   for ident, url in source_urls.items()]
        response = io.BytesIO(json.dumps({'totalResults': len(results), 'results': results}).encode())
        with patch('urllib.request.urlopen', return_value=response):
            rows = scope['eu']()

        self.assertEqual({row[1]: row[-1] for row in rows}, {
            topic: topic_path + 'horizon-msca-2024-se-01-01',
            'EuropeAid/177107/DD/ACT/LB': external,
            'CURRENT-TOPIC': topic_path + 'CURRENT-TOPIC',
            'NO-LINK': topic_path + 'NO-LINK',
        })
