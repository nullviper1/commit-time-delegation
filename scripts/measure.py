"""Optional new local observations. Run with the pinned attestor on PYTHONPATH."""

import csv
import platform
import random
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import psutil
from attestor.contracts import (
    Actor,
    Commit,
    Inspect,
    Order,
    Prepare,
    Request,
    Resource,
    Withdraw,
)
from attestor.crypto import Key, digest, public
from attestor.engine import Engine, current
from attestor.sdk import Client, approve, delegate
from attestor.store import Store

proc = psutil.Process()


def observe(depth, withdraw):
    with TemporaryDirectory() as tmp:
        store = Store.create(Path(tmp))
        engine = Engine(store)

        def enroll(name, role):
            key = Key.generate()
            actor = Actor(tenant="lab", name=name)
            store.enroll(actor, role, public(key))
            return Client(
                engine,
                actor,
                key,
                pin=public(store.signer),
                destination=store.destination,
                generation=store.generation,
            )

        owner = enroll("owner", "owner")
        staff = [enroll("worker" + str(i), "agent") for i in range(depth)]
        admin = enroll("manager", "admin")
        audit = enroll("audit", "auditor")
        items = tuple(
            Resource(code="parcel" + str(i), revision=0) for i in range(depth)
        )
        for item in items:
            store.stock(owner.actor, item.code)
        links = [
            approve(
                owner.key,
                owner.actor,
                staff[0].actor.name,
                destination=store.destination,
                generation=store.generation,
                resources=items,
                actions=("reschedule",),
                now=current(),
            )
        ]
        for i in range(1, depth):
            links.append(
                delegate(
                    staff[i - 1].key,
                    links[-1],
                    staff[i].actor.name,
                    resources=items[:-i],
                    actions=("reschedule",),
                    now=current(),
                )
            )
        order = Order(
            reference="dispatch",
            destination=store.destination,
            resource=items[0],
            action="reschedule",
            window="pm",
        )
        job = Request(chain=tuple(links), order=order)
        call = staff[-1].call
        ticket = call(Prepare(request=job)).ticket
        if withdraw:
            admin.call(Withdraw(grant=digest(links[(depth - 1) // 2])))
        command = Commit(request=job, ticket=ticket)
        cpu = time.process_time_ns()
        start = time.perf_counter_ns()
        result = call(command)
        ns = time.perf_counter_ns() - start
        used = time.process_time_ns() - cpu
        rss = proc.memory_info().rss
        effect = audit.call(Inspect(reference="dispatch")).effect
        if (
            result.receipt.event.decision != ("withdrawn" if withdraw else "committed")
            or bool(effect) == withdraw
        ):
            raise RuntimeError("unexpected effect")
        return depth, int(withdraw), ns, used, rss


if __name__ == "__main__":
    print(
        platform.platform(), platform.python_version(), platform.processor(), flush=True
    )
    rng = random.Random(2026122704)  # nosec B311
    for d in range(1, 6):
        observe(d, False)
    with Path(sys.argv[1]).open("x", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(["depth", "withdrawn", "wall_ns", "cpu_ns", "rss_bytes"])
        for i in range(100):
            for d in rng.sample(range(1, 6), 5):
                w.writerow(observe(d, False))
                if i % 10 == 0:
                    w.writerow(observe(d, True))
            fp.flush()
