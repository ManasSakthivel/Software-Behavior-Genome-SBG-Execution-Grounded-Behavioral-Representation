# P3.3d cluster-bootstrap simulation (EXPLORATORY)

Script experiments/readiness/p3_3d_bootstrap_sim.py; artifact artifacts/readiness/P3_3d_bootstrap_sim.json. 3000 simulations per cell, 2000 bootstrap resamples each (frozen cluster_bootstrap_ci), 95% percentile CI. MC SE in parentheses.

| design | scenario | true AUROC | P(CI excludes 0.5) | coverage of true AUROC | mean CI width |
|---|---|---:|---:|---:|---:|
| k19_V10_sizes | null | 0.500 | 0.075 (0.005) | 0.926 (0.005) | 0.078 |
| k19_V10_sizes | null_homog | 0.500 | 0.071 (0.005) | 0.929 (0.005) | 0.084 |
| k19_V10_sizes | A060 | 0.600 | 0.997 (0.001) | 0.924 (0.005) | 0.079 |
| k19_V10_sizes | A075 | 0.750 | 1.000 (0.000) | 0.920 (0.005) | 0.083 |
| k19_V10_sizes | A090 | 0.900 | 1.000 (0.000) | 0.922 (0.005) | 0.048 |
| k11_V9c_val_sizes | null | 0.500 | 0.093 (0.005) | 0.907 (0.005) | 0.092 |
| k11_V9c_val_sizes | null_homog | 0.500 | 0.097 (0.005) | 0.903 (0.005) | 0.099 |
| k11_V9c_val_sizes | A060 | 0.600 | 0.965 (0.003) | 0.913 (0.005) | 0.094 |
| k11_V9c_val_sizes | A075 | 0.750 | 1.000 (0.000) | 0.911 (0.005) | 0.101 |
| k11_V9c_val_sizes | A090 | 0.900 | 1.000 (0.000) | 0.900 (0.005) | 0.056 |
