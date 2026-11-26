# Analysis protocol

## Question

What accuracy and communication cost does federated training achieve across public vaccine cohorts?

## Population, analysis and validation

Use the same IS2 entry criteria as the generalization study. Keep clients with at least 12 people and reserve 25% per study with seed 42. Estimate training feature counts, sums and squared sums locally. Aggregate moments, broadcast the selected feature indices and parameters, and compare linear models with the same representation. Average three-step local updates by participant count for 60 full-participation rounds.

## Interpretation and scope

Weight traffic counts float64 downlink and uplink. Setup counts three 64-bit feature summaries and the selected feature payload. Transport headers and retries are excluded. All clients are simulated in one process. No privacy guarantee or cross-site deployment was tested.

## Primary output

[client_metrics.csv](../results/client_metrics.csv)

## Source

[Study or method](https://doi.org/10.6084/m9.figshare.17096978)


A second experiment reserves the largest site as an external client. It crosses equal or participant weighting with 1, 3 and 6 local steps. The [client sensitivity table](../results/client_sensitivity.csv) includes site denominators and total simulated bytes.
