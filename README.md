# Execution-time authorization in multi-agent systems

[Read the paper](paper/main.pdf) · [Protocol](research/protocol.md) · [Results](results/) · [Data](data/README.md) · [Reproduction](REPRODUCIBILITY.md)

![Branch A loses approval after an hour while branch B remains authorized beyond ticket expiry.](results/timeline.svg)

A dispatcher cancels one queued change but leaves a second one in place. Both tickets have the same age. What can the worker still write?

In **615 of 2,000 workflows**, a four-hour ticket allowed withdrawn work and later refused legitimate work. These are paired simulations using elapsed times and group changes from an anonymized IT incident log. They do not measure failures at the source company.

## Run the study

From the repository root with CPython 3.12, no packages or network required.

```sh
python scripts/reproduce_paper.py
python -m unittest discover -s tests
python verify_checksums.py
```

## Change the clock

The operator withdraws branch A after one hour. Branch B keeps permission. Each row uses a four-hour lifetime. Reissuance checks current approval.

|Issue a ticket|Withdrawn jobs allowed|Valid jobs refused|Graphs with both|
|---|---:|---:|---:|
|At batch start|1,173|9,695|615|
|At group transfer|585|6,555|376|
|At the preceding update|635|6,235|631|

The last two rows are [exploratory](research/deviations.md). The preceding-update rule refused fewer valid attempts than transfer-based renewal, yet both errors appeared together in more workflows.

## Follow the evidence

|Question|Evidence|
|---|---|
|Which decisions change with binding and freshness?|[Seven policy profiles](results/decisions.csv) and [scope probes](results/scope.csv)|
|What if approval ends earlier or later?|[Withdrawal and expiry grid](results/sensitivity.csv)|
|What happens on retry or loss of state?|[Bounded interleavings](scripts/model.py) and [counts](results/summary.json)|
|What did the actual signed engine do?|[Commit harness](scripts/measure.py), [raw observations](data/engine.csv) and [depth table](results/engine.csv)|
|Which parts came from real workflows?|[Source and transformation](data/README.md) and [limitations](paper/main.pdf)|
|How does this relate to earlier research?|[Literature matrix](research/literature.md)|

The signed benchmark uses [Agent Delegation Attestor](https://github.com/nullviper1/agent-delegation-attestor/tree/149a464320cdfe09d67f0cb52c21bc3f025a37c6) separately. Its 500 successful commits and 50 withdrawn controls exercise local storage. The larger replay compares policy models.

## Reuse

Adhitya (nullviper1) · Independent preprint · [Citation](CITATION.cff) · [Code license](LICENSE) · [Manuscript and figures](LICENSE-MANUSCRIPT.txt) · [Data terms](data/README.md)

For architectural review, red-team validation or production deployment, contact [SecureOps AI Studio](https://secureopsai.pages.dev/).
