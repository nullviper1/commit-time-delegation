import csv
import json
import unittest
from pathlib import Path


class Overlap(unittest.TestCase):
    def test_graph_counts(self):
        graphs = json.loads(Path("data/graphs.json").read_bytes())["graphs"]
        with open("results/renewal.csv") as f:
            for row in csv.DictReader(f):
                clock = row["clock"]
                counts = [0] * 5
                for g in graphs:
                    times = [0] + [t for t, d in g]
                    depths = [1] + [d for t, d in g]
                    starts = {d: times[depths.index(d)] for d in set(depths)}
                    issue = {
                        "Batch": [0] * len(g),
                        "Transfer": [starts[d] for t, d in g],
                        "Update": times[:-1],
                    }[clock]
                    stale = sum(
                        start < 60 and t >= 60 and t - start < 240
                        for start, t in zip(issue, times[1:])
                    )
                    held = sum(t - start >= 240 for start, t in zip(issue, times[1:]))
                    for i, v in enumerate(
                        [stale, held, bool(stale and held), bool(stale), bool(held)]
                    ):
                        counts[i] += v
                self.assertEqual(counts, list(map(int, list(row.values())[1:])))
                if clock == "Batch":
                    self.assertEqual(
                        counts[2],
                        json.loads(Path("results/summary.json").read_bytes())["both"],
                    )
