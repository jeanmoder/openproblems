import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import networkx as nx


CHECKER = Path(__file__).resolve().parents[1] / 'results/math2/440396931110/verify.py'


class RSCatalogueTest(unittest.TestCase):
    def test_rejects_truncated_order_eight_catalogue(self):
        small_graphs = nx.graph_atlas_g()
        with tempfile.TemporaryDirectory() as directory:
            catalogue = Path(directory)
            for order in range(3, 8):
                with (catalogue / f'graph{order}.g6').open('wb') as output:
                    for graph in small_graphs:
                        if len(graph) == order:
                            output.write(nx.to_graph6_bytes(graph, header=False))
            (catalogue / 'graph8.g6').write_bytes(nx.to_graph6_bytes(nx.empty_graph(8), header=False))

            # Sampling limits the witness checks only. The catalogue scan still runs.
            run = subprocess.run([sys.executable, str(CHECKER), '--sample', '0'],
                                 env={**os.environ, 'G6DIR': directory}, capture_output=True, text=True)

        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 1, output)
        self.assertIn('n=8: expected 12346 catalogue graphs, scanned 1', output)
