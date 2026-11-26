"""Pooled-versus-federated utility under client and local-step heterogeneity."""

import time
import numpy as np
import pandas as pd
from cohort import cohort
from analysis import shared_features, aggregate
from inputs import OUT


def main():
    d, x, y = cohort()
    rng = np.random.default_rng(42)
    clients = []
    for study, g in d.groupby("study_accession", observed=True):
        if len(g) < 12:
            continue
        idx = rng.permutation(g.index)
        cut = int(0.75 * len(idx))
        clients.append((study, idx[:cut], idx[cut:]))
    rows = []
    largest = max(clients, key=lambda c: len(c[1]))[0]
    for scenario in ("participating", "largest site held out"):
        active = [c for c in clients if scenario == "participating" or c[0] != largest]
        z, setup = shared_features(x, active)
        z = np.column_stack([z, np.ones(len(z))])
        for steps in (1, 3, 6):
            for weighting in ("people", "equal"):
                w = np.zeros(z.shape[1])
                start = time.perf_counter()
                sizes = [len(a) if weighting == "people" else 1 for _, a, _ in active]
                for _ in range(60):
                    updates = []
                    for _, a, _ in active:
                        v = w.copy()
                        for _ in range(steps):
                            v -= 0.01 * (
                                z[a].T @ (z[a] @ v - y[a]) / len(a)
                                + 0.001 * np.r_[v[:-1], 0]
                            )
                        updates.append(v)
                    w = aggregate(updates, sizes)
                for study, a, b in clients:
                    if scenario != "participating" and study != largest:
                        continue
                    test = b if scenario == "participating" else np.r_[a, b]
                    rows.append(
                        [
                            scenario,
                            steps,
                            weighting,
                            study,
                            len(test),
                            np.mean(abs(z[test] @ w - y[test])),
                            time.perf_counter() - start,
                            setup + 2 * 60 * len(active) * w.nbytes,
                        ]
                    )
    pd.DataFrame(
        rows,
        columns=[
            "scenario",
            "local_steps",
            "weighting",
            "site",
            "test_people",
            "mae",
            "elapsed_s",
            "setup_and_updates_bytes",
        ],
    ).to_csv(OUT / "client_sensitivity.csv", index=False)


if __name__ == "__main__":
    main()
