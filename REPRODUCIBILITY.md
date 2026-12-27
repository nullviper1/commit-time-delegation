# Reproduction

Use CPython 3.12 from this directory. The standard library suffices for analysis and tests. The observed interpreter was CPython 3.12.16 on Windows 11, AMD64 family 23 model 96. The original protocol is commit 6ad19650a76d6cee65c24ea2597ef79d8e13835d.

```sh
python scripts/reproduce_paper.py
python -m unittest discover -s tests
python verify_checksums.py
```

The first command rebuilds six tables, summary metrics, LaTeX inputs and the branching SVG from anonymous graph data and immutable timing observations. The embedded LaTeX drawing reproduces with the manuscript. For the PDF use Tectonic with IEEEtran, TikZ and Times New Roman installed, from the root with `tectonic paper/main.tex`. Font versions, PDF metadata and compilation environments can change PDF bytes. Check the release manifest before recompiling.

## Additional verification

- [Rebuild the anonymous inputs](data/README.md). The SHA-256 of graphs.json is 9653524dbcc40ee1f698674d36afa06c436bcca1eb775d12160bcb362733b593.
- Tests independently calculate error counts with SQLite interval predicates, reconstruct issuance times, check timing ranks, retry behavior and the bounded schedule count.
- [Registration](research/protocol.md) and [analysis changes](research/deviations.md). The deterministic sampling generator is used only for resampling and order. Ephemeral credentials use the engine's own key generator.

## New measurements

Optional, separate from replay. In a clean virtual environment install the pinned [engine](https://github.com/nullviper1/agent-delegation-attestor/tree/149a464320cdfe09d67f0cb52c21bc3f025a37c6) and psutil 7.2.2. The engine repository includes a hashed dependency lock. Its attestor directory can alternatively be imported via PYTHONPATH with the pinned dependencies installed. These commands refuse to replace existing files.

```sh
python -m pip install psutil==7.2.2 "git+https://github.com/nullviper1/agent-delegation-attestor.git@149a464320cdfe09d67f0cb52c21bc3f025a37c6"
python scripts/measure.py new-engine.csv
python scripts/time_model.py new-model.csv
```

The measurement loop creates test-only identities and local temporary stores. No external services, language models or paid requests participate. A successful return from the harness requires reconciliation for every commit. Timings vary. To analyze a new run use a separate checkout and substitute the two files under data before replaying. This will intentionally diverge from the published hashes.

The local benchmark and replay have different units. The replay uses fictional permissions with observed timing shapes. The engine performs SDK calls against its own local transaction store. No production API benchmark or independent human peer review is claimed.
