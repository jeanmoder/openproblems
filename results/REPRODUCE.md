# Re-running a result

Every result folder has a `verify.py` that re-derives its headline claim and exits non-zero if it fails.

    uv venv results/.venv --python 3.12           # the pinned dependencies support Python 3.9–3.12
    uv pip install --python results/.venv/bin/python -r results/requirements.txt
    results/.venv/bin/python results/<group>/<problem id>/verify.py

Results about small graphs read Brendan McKay's catalogue of all graphs with up to 10 vertices (33 MB):

    mkdir -p results/.g6 && cd results/.g6
    for f in graph2.g6 graph3.g6 graph4.g6 graph5.g6 graph6.g6 graph7.g6 graph8.g6 graph9.g6 graph10.g6.gz; do
      curl -sLO https://users.cecs.anu.edu.au/~bdm/data/$f; done

Scripts find it there by default, or wherever `G6DIR` points. `sombor-energy` takes the folder as an argument:
`verify.py results/.g6`. Neither folder is part of the project; both are ignored by the server.

Some verifiers re-run a reduced range and read the long runs from saved output; each RESULT.md says which.
