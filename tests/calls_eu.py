"""Run with uv run --with duckdb --with certifi python -m unittest discover -s tests -p calls_eu.py."""
import io
import json
import unittest
from unittest.mock import patch

from scripts.calls import eu


class EUCallStatusTest(unittest.TestCase):
    def test_uses_submission_status_from_the_commission(self):
        result = [
            {"metadata": {"identifier": [ident], "status": [code]}}
            for ident, code in [
                ("forthcoming-topic", "31094501"),
                ("open-topic", "31094502"),
                ("closed-topic", "31094503"),
            ]
        ]
        response = io.BytesIO(json.dumps({"totalResults": len(result), "results": result}).encode())
        with patch("scripts.calls.urllib.request.urlopen", return_value=response):
            rows = eu()
        self.assertEqual(
            {row[1]: row[7] for row in rows},
            {"forthcoming-topic": "forthcoming", "open-topic": "open"},
        )
