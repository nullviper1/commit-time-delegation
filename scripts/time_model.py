import csv
import random
import sys
import time

import psutil
from model import POLICIES, allow

proc = psutil.Process()
rng = random.Random(2026122704)  # nosec B311
with open(sys.argv[1], "x", newline="") as fp:
    writer = csv.writer(fp, lineterminator="\n")
    writer.writerow(("policy", "depth", "wall_ns", "cpu_ns", "rss_bytes"))
    for i in range(101):
        for policy in rng.sample(POLICIES, len(POLICIES)):
            depth = i % 5 + 1
            path = tuple(range(depth))
            retired = set()
            cpu = time.process_time_ns()
            start = time.perf_counter_ns()
            for _ in range(1000):
                allow(policy, path, retired, 10)
            wall = time.perf_counter_ns() - start
            cpu = time.process_time_ns() - cpu
            if i:
                writer.writerow((policy, depth, wall, cpu, proc.memory_info().rss))
