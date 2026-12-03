"""Run with python -m unittest discover -s tests -p calls_research_fi.py."""
import ast
import json
import unittest
from pathlib import Path


class ResearchFiCallTest(unittest.TestCase):
    def test_uses_the_first_nonblank_title_in_english_finnish_or_swedish(self):
        records = [
            {"id": 14483, "nameEn": "", "nameFi": "", "nameSv": "Kultur i vården"},
            {"id": 2, "nameEn": "  ", "nameFi": " Suomalainen nimi ", "nameSv": "Svenskt namn"},
            {"id": 3, "nameEn": " English title ", "nameFi": "Suomalainen nimi", "nameSv": "Svenskt namn"},
        ]
        response = {"hits": {"hits": [{"_source": record} for record in records]}}
        # Run the feed function without triggering the script's S3 publication.
        path = Path(__file__).resolve().parents[1] / "scripts/calls.py"
        module = ast.parse(path.read_text(encoding="utf-8"))
        function = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == "research_fi")
        env = {"get": lambda *_: json.dumps(response), "json": json}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), env)

        self.assertEqual([row[2] for row in env["research_fi"]()], [
            "Kultur i vården", "Suomalainen nimi", "English title",
        ])
