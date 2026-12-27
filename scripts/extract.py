"""Regenerate the anonymous workload from the pinned UCI archive."""

import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def build(path):
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "6294e29a311647306bfdfc85783f7df66517c197b9cd49aa5ee36ba9c525d1d6"
    ):
        raise ValueError("unexpected input archive")
    groups = defaultdict(list)
    bad = set()
    with zipfile.ZipFile(path) as z, z.open("incident_event_log.csv") as member:
        for row in csv.DictReader(io.TextIOWrapper(member, encoding="latin1")):
            key = row["number"]
            group = row["assignment_group"]
            if group in ("", "?"):
                bad.add(key)
            try:
                t = datetime.strptime(row["sys_updated_at"], "%d/%m/%Y %H:%M")
            except ValueError:
                bad.add(key)
                continue
            groups[key].append((t, group))
    pool = [
        k for k, g in groups.items() if k not in bad and len({s for _, s in g}) >= 2
    ]
    pool.sort(key=lambda k: hashlib.sha256(("2026122704:" + k).encode()).digest())
    graphs = []
    for key in pool[:2000]:
        events = sorted(groups[key], key=lambda e: e[0])
        start, last = events[0]
        depth = 1
        jobs = []
        for time, group in events[1:]:
            depth += int(group != last)
            last = group
            jobs.append([int((time - start).total_seconds() // 60), depth])
        graphs.append(jobs)
    if len(graphs) != 2000:
        raise ValueError(len(pool))
    return {"eligible": len(pool), "graphs": graphs}


if __name__ == "__main__":
    data = build(Path(sys.argv[1]))
    Path("data/graphs.json").write_bytes(
        json.dumps(data, separators=(",", ":")).encode() + b"\n"
    )
    print(data["eligible"], len(data["graphs"]))
