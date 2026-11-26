# Execution record

Execution date: 2026-11-26. Analysis completed with public research inputs. The exact input bytes are recorded in [the data manifest](data/sources.json). The reproduction commands are in [README.md](README.md).

Eight study clients contributed 91 held-out people. At 60 rounds, the unweighted mean client MAE was 1.021 log2 units for FedAvg, 0.889 for local ridge and 0.761 for pooled ridge. Weight traffic was 499,200 bytes, plus 5,181,888 bytes of feature setup.

Weight traffic counts float64 downlink and uplink. Setup counts three 64-bit feature summaries and the selected feature payload. Transport headers and retries are excluded. All clients are simulated in one process. No privacy guarantee or cross-site deployment was tested.

[Repository and current commit history](https://github.com/rodrigo790/federated-vaccine-immunomics/commits/main) · [Continuous integration](https://github.com/rodrigo790/federated-vaccine-immunomics/actions)


A second experiment reserves the largest site as an external client. It crosses equal or participant weighting with 1, 3 and 6 local steps. The [client sensitivity table](results/client_sensitivity.csv) includes site denominators and total simulated bytes.
