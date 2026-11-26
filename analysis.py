"""Full-participation simulation with linear models on fixed IS2 features."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from cohort import cohort
from inputs import OUT


def aggregate(weights, sizes):
    return np.average(weights, axis=0, weights=sizes)


def shared_features(x, clients):
    # Each client sends count, sum and sum of squares for each candidate gene.
    stats = []
    for _, train, _ in clients:
        local = x[train]
        observed = np.isfinite(local)
        values = np.where(observed, local, 0.0)
        stats.append(np.stack([observed.sum(0), values.sum(0), (values**2).sum(0)]))
    count, total, squares = np.sum(stats, axis=0)
    size = sum(len(train) for _, train, _ in clients)
    valid = np.flatnonzero(count >= 0.95 * size)
    mean = total / np.maximum(count, 1)
    var = np.maximum(squares / np.maximum(count, 1) - mean**2, 0)
    selected = valid[np.argsort(var[valid])[-64:]]
    z = (x[:, selected] - mean[selected]) / np.sqrt(np.maximum(var[selected], 1e-8))
    payload = sum(a.nbytes for a in stats) + len(clients) * len(selected) * 24
    return np.nan_to_num(z, nan=0).clip(-8, 8), payload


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
    train = np.concatenate([a for _, a, b in clients])
    z, setup_bytes = shared_features(x, clients)
    z = np.column_stack([z, np.ones(len(z))])
    w = np.zeros(z.shape[1])
    rounds = []
    total_bytes = 0
    sizes = [len(a) for _, a, b in clients]
    for step in range(1, 61):
        updates = []
        for _, a, b in clients:
            local = w.copy()
            for _ in range(3):
                local -= 0.01 * (
                    z[a].T @ (z[a] @ local - y[a]) / len(a)
                    + 0.001 * np.r_[local[:-1], 0.0]
                )
            updates.append(local)
        w = aggregate(updates, sizes)
        total_bytes += 2 * len(clients) * w.nbytes
        rounds.append(
            [
                step,
                total_bytes,
                setup_bytes,
                np.mean([np.mean(abs(z[b] @ w - y[b])) for _, a, b in clients]),
            ]
        )
    central = Ridge(alpha=0.001 * len(train)).fit(z[train, :-1], y[train])
    rows = []
    for study, a, b in clients:
        local = Ridge(alpha=0.001 * len(a)).fit(z[a, :-1], y[a])
        for name, pred in [
            ("local ridge", local.predict(z[b, :-1])),
            ("pooled ridge", central.predict(z[b, :-1])),
            ("FedAvg", z[b] @ w),
        ]:
            rows.append([study, name, len(b), np.mean(abs(pred - y[b]))])
    pd.DataFrame(
        [(s, len(a), len(b)) for s, a, b in clients], columns=["study", "train", "test"]
    ).to_csv(OUT / "client_audit.csv", index=False)
    pd.DataFrame(
        rows, columns=["study", "method", "test_people", "MAE_log2_MFC"]
    ).to_csv(OUT / "client_metrics.csv", index=False)
    r = pd.DataFrame(
        rounds,
        columns=["round", "weight_payload_bytes", "setup_bytes", "macro_client_MAE"],
    )
    r.to_csv(OUT / "rounds.csv", index=False)
    plt.plot(r.weight_payload_bytes / 2**20, r.macro_client_MAE)
    plt.xlabel("Cumulative weight payload (MiB)")
    plt.ylabel("Unweighted mean client MAE (log2 MFC)")
    plt.tight_layout()
    plt.savefig(OUT / "utility_vs_communication.png", dpi=160)


if __name__ == "__main__":
    main()
