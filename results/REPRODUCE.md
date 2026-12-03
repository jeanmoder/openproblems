# Re-running a result

Every result folder has a `verify.py` that re-derives its headline claim and exits non-zero if it fails.
From the repository root, set up the environment and run the checker in its result folder:

    uv venv results/.venv --python 3.9            # or any Python 3.9+
    uv pip install --python results/.venv/bin/python -r results/requirements.txt
    PYTHON="$PWD/results/.venv/bin/python"
    (cd 'results/<group>/<problem id>' && "$PYTHON" verify.py)

Results about small graphs read Brendan McKay's catalogue of all graphs with up to 10 vertices (33 MB):

    mkdir -p results/.g6
    (cd results/.g6 && for f in graph2.g6 graph3.g6 graph4.g6 graph5.g6 graph6.g6 graph7.g6 graph8.g6 graph9.g6 graph10.g6.gz; do
      curl -sLO https://users.cecs.anu.edu.au/~bdm/data/$f; done)

Scripts find it there by default. Set `G6DIR` to an absolute path to use a different directory.
Run the full Sombor check from the repository root:

    "$PYTHON" results/sombor-energy/437662700706/verify.py results/.g6

The virtual environment and catalogue folders are ignored by the server.

Some verifiers re-run a reduced range and read the long runs from saved output; each RESULT.md says which.
