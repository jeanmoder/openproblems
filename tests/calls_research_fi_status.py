"""Check Research.fi publication status without downloading or writing a snapshot."""
import ast
import json
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


class SnapshotClock:
    @staticmethod
    def now(tz):
        return datetime.fromisoformat('2026-11-25T22:30:00+00:00').astimezone(tz)


class ResearchFiStatusTest(unittest.TestCase):
    def test_status_uses_opening_date_in_finland(self):
        path = Path(__file__).resolve().parents[1] / 'scripts' / 'calls.py'
        tree = ast.parse(path.read_text(encoding='utf-8'))
        feed = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'research_fi')
        dates = {'future': '2026-12-18', 'today': '2026-11-26', 'past': '2026-11-25', 'unknown': None}
        hits = [{'_source': {'id': id_, 'nameEn': id_, 'callProgrammeOpenDate': opens,
                             'callProgrammeDueDate': '2027-01-15'}} for id_, opens in dates.items()]
        scope = {'datetime': SnapshotClock, 'ZoneInfo': ZoneInfo, 'json': json,
                 'get': lambda *_: json.dumps({'hits': {'hits': hits}})}
        exec(compile(ast.Module(body=[feed], type_ignores=[]), str(path), 'exec'), scope)

        statuses = {row[1]: row[7] for row in scope['research_fi']()}

        self.assertEqual(statuses, {'future': 'forthcoming', 'today': 'open', 'past': 'open', 'unknown': 'open'})


if __name__ == '__main__':
    unittest.main()
