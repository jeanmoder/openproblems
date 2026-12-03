"""Run with python -m unittest discover -s tests -p calls_nih.py."""
import ast
import json
import time
import unittest
import urllib.parse
from pathlib import Path


class NihCallTest(unittest.TestCase):
    def test_links_opportunities_without_guide_pages_to_grants_gov(self):
        records = [
            {"docnum": "PAR-28-063", "title": "Specialist award", "filename": None, "ggid": "362277"},
            {"docnum": "PAR-24-296", "title": "Leader award", "filename": "PAR-24-296.html", "ggid": "356723"},
            {"docnum": "PA-24-201", "title": "Legacy award", "filename": "PA-24-201.html"},
        ]
        hits = {"total": len(records), "hits": [{"_source": record} for record in records]}
        response = {"data": {"hits": hits}}
        # Run the feed function without triggering the script's S3 publication.
        path = Path(__file__).resolve().parents[1] / "scripts/calls.py"
        module = ast.parse(path.read_text(encoding="utf-8"))
        function = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == "nih_guide")
        env = {"get": lambda _: json.dumps(response), "json": json, "time": time, "urllib": urllib}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), env)

        self.assertEqual([row[-1] for row in env["nih_guide"]()], [
            "https://www.grants.gov/search-results-detail/362277",
            "https://grants.nih.gov/grants/guide/pa-files/PAR-24-296.html",
            "https://grants.nih.gov/grants/guide/pa-files/PA-24-201.html",
        ])
