# What accuracy and communication cost does federated training achieve across public vaccine cohorts?

Eight study clients contributed 91 held-out people. At 60 rounds, the unweighted mean client MAE was 1.021 log2 units for FedAvg, 0.889 for local ridge and 0.761 for pooled ridge. Weight traffic was 499,200 bytes, plus 5,181,888 bytes of feature setup.

![What accuracy and communication cost does federated training achieve across public vaccine cohorts?](results/utility_vs_communication.png)

## Study design

Use the same IS2 entry criteria as the generalization study. Keep clients with at least 12 people and reserve 25% per study with seed 42. Estimate training feature counts, sums and squared sums locally. Aggregate moments, broadcast the selected feature indices and parameters, and compare linear models with the same representation. Average three-step local updates by participant count for 60 full-participation rounds.

Weight traffic counts float64 downlink and uplink. Setup counts three 64-bit feature summaries and the selected feature payload. Transport headers and retries are excluded. All clients are simulated in one process. No privacy guarantee or cross-site deployment was tested.

## Reproduce

Use Python 3.12 from this directory in a fresh virtual environment. The analysis downloads the cited public inputs on its first run. Set `BSC_CACHE` to reuse an existing private cache. The offline tests run with the core dependencies.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -v
python verify.py
python analysis.py
python sensitivity.py
```

The checksum command verifies the committed release. Reruns can change benchmark timings, compressed file timestamps and rendered graphics.

## Data and results

- [Primary results](results/client_metrics.csv)
- [All output tables and figures](results/)
- [Input provenance and checksums](data/sources.json)
- [Protocol](docs/protocol.md)
- [Original data or method](https://doi.org/10.6084/m9.figshare.17096978)

The MIT license covers repository code. Original datasets, model weights and structural coordinates retain the terms of their providers. Only aggregate results are redistributed here.


A second experiment reserves the largest site as an external client. It crosses equal or participant weighting with 1, 3 and 6 local steps. The [client sensitivity table](results/client_sensitivity.csv) includes site denominators and total simulated bytes.
